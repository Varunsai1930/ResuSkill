"""A fictional application, isolated from the user's real data."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import sys
import tempfile
from pathlib import Path

from . import __version__, jobs, package, profile, render
from .util import ResuError, now_iso

DEMO_MARKER = ".resuskill-demo.json"
SALARY_QUESTION = "q2"


def _cli(folder: Path, shell: str, *args: str) -> str:
    """A copy-pasteable command for this demo's isolated data directory."""
    script = Path(__file__).resolve().parents[1] / "resuskill.py"
    if shell == "powershell":
        def quote(value: str) -> str:
            return "'" + value.replace("'", "''") + "'"

        # Keep the calling session's real profile selected even if Python fails.
        command = " ".join([quote(sys.executable), quote(str(script)),
                            *(arg if arg.replace("-", "").isalnum() else quote(arg) for arg in args)])
        return ("& { $previous = $env:RESUSKILL_HOME; try { $env:RESUSKILL_HOME = "
                + quote(str(folder)) + "; & " + command + " } finally { $env:RESUSKILL_HOME = $previous } }")
    prefix = f"RESUSKILL_HOME={shlex.quote(str(folder))}"
    return " ".join([prefix, shlex.quote(sys.executable), shlex.quote(str(script)),
                     *(shlex.quote(value) for value in args)])


def _write_marker(folder: Path) -> None:
    marker = {"kind": "resuskill-demo", "version": __version__, "created_at": now_iso()}
    (folder / DEMO_MARKER).write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")


def clean(path: str) -> dict:
    """Remove a demo data directory. Refuses anything without the demo marker."""
    folder = Path(path).expanduser()
    if folder.is_symlink() or not folder.is_dir():
        raise ResuError("Refusing to remove this path: it is not a ResuSkill demo data directory. Nothing was removed.")
    try:
        marker = json.loads((folder / DEMO_MARKER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ResuError("Refusing to remove this directory: the ResuSkill demo marker is missing or invalid. "
                        "Nothing was removed.") from None
    if not isinstance(marker, dict) or marker.get("kind") != "resuskill-demo":
        raise ResuError("Refusing to remove this directory: the ResuSkill demo marker is invalid. "
                        "Nothing was removed.")
    try:
        shutil.rmtree(folder)
    except OSError as exc:
        raise ResuError(f"Could not remove the demo directory: {exc}") from exc
    return {"removed": str(folder)}


def create(output: str | None = None, shell: str | None = None) -> dict:
    shell = shell or ("powershell" if os.name == "nt" else "bash")
    if output:
        folder = Path(output).expanduser().resolve()
        try:
            folder.mkdir(parents=True, exist_ok=False)
        except FileExistsError as exc:
            raise ResuError("Demo output already exists. Choose a new directory; existing data was not changed.") from exc
    else:
        folder = Path(tempfile.mkdtemp(prefix="resuskill-demo-")).resolve()
    _write_marker(folder)
    previous = os.environ.get("RESUSKILL_HOME")
    os.environ["RESUSKILL_HOME"] = str(folder)
    try:
        profile.save({
            "contact": {"name": "Alex Example", "email": "alex@example.com"},
            "summary": "Developer who builds Python tools.",
            "projects": [{"name": "Task Helper", "technologies": ["Python"],
                          "bullets": ["Built a Python tool that exports task lists to CSV"]}],
            "skills": ["Python"], "skills_absent": ["Rust"],
        })
        job = jobs.add("Fictional Demo Co", "Python Developer", "Python required. Rust preferred.")
        job_id = job["id"]
        jobs.set_requirements(job_id, [
            {"text": "Python", "excerpt": "Python required.", "importance": "required",
             "criterion": {"type": "skill", "skills": ["Python"]}},
            {"text": "Rust", "excerpt": "Rust preferred.", "importance": "preferred",
             "criterion": {"type": "skill", "skills": ["Rust"]}},
        ])
        package.propose_resume(job_id, {"projects": [{"entry": "proj-1", "bullets": [
            {"text": "Built a Python tool that exports task lists to CSV", "sources": ["proj-1-b1"]}]}]})
        package.accept_resume(job_id)
        package.add_question(job_id, "Why are you interested in this role?", True, 100, "words", None)
        package.propose_answers(job_id, [{"question_id": "q1", "text": "I build Python tools and would like to apply that experience here.",
                                          "sources": ["summary"]}])
        package.accept_answers(job_id, [])
        package.add_question(job_id, "What is your desired salary?", False, None, "chars", None)
        outputs = render.render(job_id)
        blockers, warnings = package.check(job_id)
        commands = {
            "answer": _cli(folder, shell, "answers", "set", job_id, SALARY_QUESTION, "--text", "<your fictional answer>"),
            "skip": _cli(folder, shell, "answers", "set", job_id, SALARY_QUESTION, "--skip"),
            "check": _cli(folder, shell, "package", "check", job_id),
            "refresh": _cli(folder, shell, "render", job_id),
            "approve": _cli(folder, shell, "package", "approve", job_id),
            "export": _cli(folder, shell, "render", job_id, "--pdf"),
            "clean": _cli(folder, shell, "demo", "--clean", str(folder)),
        }
        steps = [
            f"Open the private review page: {outputs['review']}",
            f"Open the resume preview: {outputs['resume']}",
            "Choose one option. To skip the optional salary question, run\n     " + commands["skip"]
            + "\n     Or replace the placeholder with a fictional answer and run\n     " + commands["answer"],
            "Check for remaining blockers.\n     " + commands["check"],
            "Refresh the files, then reopen review.html and check your answer.\n     " + commands["refresh"],
            "Approve only after review. This does not submit an application.\n     " + commands["approve"],
            "Export the resume PDF. If printing fails, open resume.html and print manually.\n     " + commands["export"],
            "Optional cleanup removes this demo and its exports.\n     " + commands["clean"],
        ]
        return {"data_dir": str(folder), "job_id": job_id, **outputs, "blockers": blockers,
                "warnings": warnings, "shell": shell, "commands": commands, "steps": steps,
                "next": "Fictional draft only. Run the commands in your selected shell. "
                        "Review before approval and choose either skip or a fictional answer."}
    finally:
        if previous is None:
            os.environ.pop("RESUSKILL_HOME", None)
        else:
            os.environ["RESUSKILL_HOME"] = previous
