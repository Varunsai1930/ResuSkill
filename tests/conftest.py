"""Pytest fixtures for optional pytest runs; CI uses `unittest discover`.

The fixtures mirror tests/helpers.py so new tests can avoid duplicating profile and
job setup. They do not replace the existing unittest classes.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(ROOT / "skills" / "resuskill" / "scripts"))


@pytest.fixture
def isolated_home(tmp_path, monkeypatch):
    """Point RESUSKILL_HOME at a fresh temporary directory."""
    monkeypatch.setenv("RESUSKILL_HOME", str(tmp_path))
    return tmp_path


@pytest.fixture
def seeded_home(isolated_home):
    """Isolated home with the fixture profile, job and requirements saved."""
    from helpers import fixture
    from resuskill_core import jobs, profile

    profile.save(fixture("profile.json"))
    job = jobs.add("Demo Corp", "Backend Engineering Intern", fixture("job.txt"), "Austin, TX")
    jobs.set_requirements(job["id"], fixture("requirements.json"))
    return isolated_home


@pytest.fixture
def run_cli():
    """Run the real CLI entry point and return the completed process."""
    def run(*args, data=None, env=None):
        merged = {**os.environ, **(env or {})}
        return subprocess.run(
            [sys.executable, str(ROOT / "skills/resuskill/scripts/resuskill.py"), *args],
            input=data, text=True, encoding="utf-8", capture_output=True, env=merged,
        )
    return run
