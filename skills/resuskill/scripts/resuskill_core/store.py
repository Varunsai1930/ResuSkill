"""Filesystem storage. All data lives under RESUSKILL_HOME (default ~/.resuskill)."""

from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

from .util import ResuError


_UNSET = object()


def data_version() -> int:
    path = data_root() / 'format.json'
    marker = read_json(path, _UNSET)
    if marker is _UNSET and not path.is_symlink():
        return 1
    if not isinstance(marker, dict) or type(marker.get('version')) is not int or marker['version'] != 2:
        raise ResuError('Unsupported data-directory format; restore a compatible backup.')
    return marker['version']


def check_version(data, name: str, version=_UNSET) -> None:
    expected = data_version()

    if not isinstance(data, dict):
        raise ResuError(f"Stored {name} must be a JSON object; restore a valid backup")
    value = data.get("schema_version", expected) if version is _UNSET else version
    if type(value) is not int or value != expected:
        raise ResuError(f"Unsupported {name} schema version {value!r}. Update ResuSkill or restore a compatible backup; data was not changed.")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ResuError(f"Duplicate JSON key {key!r}; keep exactly one value")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ResuError(f"Invalid JSON number {value}; use a finite number or null")


def data_root() -> Path:
    """Resolve storage without creating anything, including for doctor."""
    root = os.environ.get("RESUSKILL_HOME")
    return Path(root).expanduser() if root else Path.home() / ".resuskill"


def home() -> Path:
    path = data_root()
    path.mkdir(parents=True, exist_ok=True)
    return path


def profile_path() -> Path:
    return home() / "profile.json"


def history_dir() -> Path:
    path = home() / "history"
    path.mkdir(exist_ok=True)
    return path


def jobs_dir() -> Path:
    path = home() / "jobs"
    path.mkdir(exist_ok=True)
    return path


def job_dir(job_id: str) -> Path:
    if not job_id or "/" in job_id or "\\" in job_id or job_id.startswith("."):
        raise ResuError(f"Invalid job id: {job_id!r}")
    path = jobs_dir() / job_id
    if not path.is_dir():
        raise ResuError(f"No job with id {job_id!r}. Run `jobs` to list saved jobs.")
    return path


def bank_path() -> Path:
    return home() / "answer_bank.json"


def read_json(path: Path, default=None):
    try:
        with path.open(encoding="utf-8") as fh:
            return json.load(fh, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    except FileNotFoundError:
        return default
    except (OSError, UnicodeDecodeError) as exc:
        raise ResuError(f"Stored file cannot be read: {path} ({exc})") from exc
    except (ValueError, RecursionError) as exc:
        raise ResuError(f"Stored file is not valid JSON: {path} ({exc})") from exc


def write_json(path: Path, data) -> None:
    """Atomic write so an interrupted command never leaves a half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False, allow_nan=False)
            fh.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _read_stdin() -> str:
    """Stdin as UTF-8 regardless of locale (Windows pipes default to a legacy code page)."""
    import sys

    buffer = getattr(sys.stdin, "buffer", None)
    if buffer is None:
        return sys.stdin.read()
    try:
        return buffer.read().decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ResuError(f"Input on stdin is not UTF-8 text: {exc}") from exc


def load_input(path_arg: str):
    """Load agent-supplied JSON from a file path, or from stdin when the path is '-'."""
    try:
        if path_arg == "-":
            return json.loads(_read_stdin(), object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
        with open(Path(path_arg).expanduser(), encoding="utf-8-sig") as fh:
            return json.load(fh, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    except FileNotFoundError as exc:
        raise ResuError(f"Input file not found: {path_arg}") from exc
    except json.JSONDecodeError as exc:
        raise ResuError(f"Input is not valid JSON: {exc}") from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise ResuError(f"Input file cannot be read: {path_arg} ({exc})") from exc


def load_text(path_arg: str) -> str:
    if path_arg == "-":
        return _read_stdin()
    try:
        return Path(path_arg).expanduser().read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise ResuError(f"Input file not found: {path_arg}") from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise ResuError(f"Input file cannot be read: {path_arg} ({exc})") from exc


@contextmanager
def command_lock():
    """Serialize CLI data operations; unexplained locks are never reclaimed."""
    lock = home() / '.command-lock'
    try:
        lock.mkdir()
    except FileExistsError:
        raise ResuError('Another ResuSkill command holds the data lock. If a process crashed, verify it has stopped before manually removing .command-lock. Nothing was changed.') from None
    try:
        (lock / 'owner.txt').write_text(f'pid={os.getpid()}\n', encoding='utf-8')
        data_version()
        yield
    finally:
        (lock / 'owner.txt').unlink(missing_ok=True)
        lock.rmdir()
