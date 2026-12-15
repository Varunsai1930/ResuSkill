"""Local, redacted diagnostics for bug reports. Nothing is sent anywhere."""

from __future__ import annotations

import json
import os
import platform
import traceback
from contextlib import suppress
from pathlib import Path

from . import __version__, doctor, store
from .util import ResuError, now_iso

ERROR_LOG_ENV = "RESUSKILL_ERROR_LOG"
DEBUG_ENV = "RESUSKILL_DEBUG"


def _check_destination(target: Path) -> None:
    """A new file can still block later use of the profile, lock or job store."""
    path = target.resolve()
    root = store.data_root().resolve()
    if not path.is_relative_to(root):
        return
    parts = path.relative_to(root).parts
    if not parts or parts[0].casefold() in {
        "profile.json", "format.json", "answer_bank.json", "project_evidence.json", "stories.json",
        "jobs", "history", "imports", ".command-lock",
    }:
        raise ResuError("Diagnostics cannot use a ResuSkill data path. Choose a separate file.")


def _data_summary(root: Path) -> dict:
    """Shape of the data directory; never reads profile, job, answer or resume content."""
    summary: dict[str, object] = {"exists": root.is_dir(), "profile_present": (root / "profile.json").is_file(),
                                  "job_directories": 0, "format_version": None}
    if root.is_dir():
        try:
            summary["format_version"] = store.data_version()
        except ResuError:
            summary["format_version"] = "unreadable"
    try:
        summary["job_directories"] = sum(1 for path in (root / "jobs").iterdir() if path.is_dir())
    except OSError:
        pass
    return summary


def record(command: str | None, exc: BaseException, exit_code: int = 1) -> None:
    """Best-effort structured error log; only when RESUSKILL_ERROR_LOG names a file."""
    path = os.environ.get(ERROR_LOG_ENV)
    if not path:
        return
    entry = {"at": now_iso(), "version": __version__, "command": command,
             "error": {"type": type(exc).__name__, "message": str(exc)}, "exit_code": exit_code}
    if os.environ.get(DEBUG_ENV):
        entry["traceback"] = "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__))[-8000:]
    try:
        target = Path(path).expanduser()
        _check_destination(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except (OSError, RuntimeError, ValueError, ResuError):
        pass


def bundle(destination: str, pdf_smoke: bool = False) -> dict:
    """Write and return a redacted diagnostics bundle for a bug report."""
    checks = doctor.check(pdf_smoke)
    # Build the shareable report from a fixed set of fields. Doctor details
    # contain local paths and the opt-in error log may contain arbitrary input.
    data = {
        "bundle_version": 1,
        "generated_at": now_iso(),
        "resuskill_version": __version__,
        "python": {"version": platform.python_version(), "implementation": platform.python_implementation()},
        "platform": platform.system(),
        "ready": checks["ready"],
        "checks": [{"name": c["name"], "status": c["status"]} for c in checks["checks"]],
        "data_summary": _data_summary(store.data_root()),
        "privacy": "Paths, check details and error logs are omitted. Review before sharing.",
    }
    target = Path(destination).expanduser()
    try:
        # On Windows, exclusive creation can still follow a dangling symlink.
        if target.is_symlink():
            raise ResuError("Diagnostics destination is a symbolic link. Choose a new file.")
        _check_destination(target)
        log = os.environ.get(ERROR_LOG_ENV)
        if log and target.resolve() == Path(log).expanduser().resolve():
            raise ResuError("Choose a diagnostics file separate from RESUSKILL_ERROR_LOG.")
        stream = target.open("x", encoding="utf-8")
        try:
            with stream:
                json.dump(data, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
        except BaseException:
            with suppress(OSError):
                target.unlink()
            raise
    except FileExistsError:
        raise ResuError("Diagnostics destination already exists. Choose a new file.") from None
    except OSError as exc:
        raise ResuError(f"Could not write the diagnostics bundle: {exc}") from exc
    return {**data, "bundle": str(target)}
