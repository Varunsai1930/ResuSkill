"""Smoke tests for the optional pytest fixtures; unittest discovery ignores these."""

import json


def test_seeded_home_provides_profile_and_job(seeded_home, run_cli):
    result = run_cli("status", "--json")
    assert result.returncode == 0, result.stderr
    status = json.loads(result.stdout)
    assert status["jobs"] == 1
    assert status["data_dir"] == str(seeded_home)


def test_isolated_home_has_no_saved_profile(isolated_home, run_cli):
    result = run_cli("profile", "show", "--json")
    assert result.returncode == 1
    assert "No profile" in result.stderr
    assert not (isolated_home / "profile.json").exists()
