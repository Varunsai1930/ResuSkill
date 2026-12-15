import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from helpers import IsolatedHome, fixture
from resuskill_core import cli, diagnostics, doctor, profile, render, store
from resuskill_core.util import ResuError


class DoctorTests(IsolatedHome):
    def test_fresh_setup_does_not_create_storage(self):
        root = Path(self._tmp) / "new" / "data"
        with mock.patch.dict(os.environ, {"RESUSKILL_HOME": str(root)}), mock.patch.object(render, "find_browser", return_value=None):
            result = doctor.check()
        self.assertTrue(result["ready"])
        self.assertFalse(root.exists())
        self.assertEqual(next(c for c in result["checks"] if c["name"] == "profile")["status"], "warning")

    def test_corrupt_profile_is_reported_without_disclosing_or_changing_it(self):
        path = Path(self._tmp) / "profile.json"
        content = '{"secret": "private-email",'
        path.write_text(content)
        result = doctor.check()
        self.assertFalse(result["ready"])
        self.assertNotIn("private-email", json.dumps(result))
        self.assertEqual(path.read_text(), content)

    def test_valid_profile_is_unchanged(self):
        profile.save(fixture("profile.json"))
        path = Path(self._tmp) / "profile.json"
        before = path.read_bytes()
        self.assertTrue(doctor.check()["ready"])
        self.assertEqual(path.read_bytes(), before)

    def test_doctor_checks_format_even_without_a_profile(self):
        marker = Path(self._tmp) / "format.json"
        for value in ("null", "{", '{"version":999}', '{"version":2}'):
            with self.subTest(value=value):
                marker.write_text(value)
                result = doctor.check()
                self.assertEqual(result["ready"], value == '{"version":2}')
                self.assertEqual(marker.read_text(), value)
                self.assertEqual(list(marker.parent.iterdir()), [marker])

    def test_bundle_exit_status_matches_doctor(self):
        root = Path(self._tmp)
        invalid = root / "file"
        invalid.write_text("unchanged")
        profile.save(fixture("profile.json"))
        for name, path, browser, expected in (("ok", root, "chrome", 0),
                                              ("warning", root / "missing", None, 0),
                                              ("error", invalid, None, 1)):
            with self.subTest(name=name), mock.patch.dict(os.environ, {"RESUSKILL_HOME": str(path)}), \
                    mock.patch.object(render, "find_browser", return_value=browser):
                target = root / (name + ".json")
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(cli.main(["doctor"]), expected)
                    self.assertEqual(cli.main(["doctor", "--bundle", str(target)]), expected)
                self.assertIs(json.loads(target.read_text())["ready"], expected == 0)
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["doctor", "--bundle", str(root / "absent" / "out")]), 1)
            self.assertEqual(cli.main(["doctor", "--bundle", ""]), 1)

    def test_explicit_pdf_check_reports_failure_and_cleans_up(self):
        with mock.patch.object(render, "print_pdf", side_effect=ResuError("Browser launch failed")) as printer:
            result = doctor.check(pdf_smoke=True)
        self.assertFalse(result["ready"])
        self.assertEqual(printer.call_count, 1)
        self.assertFalse(printer.call_args.args[0].exists())

    def test_storage_path_cannot_be_a_file(self):
        path = Path(self._tmp) / "file"
        path.write_text("unchanged")
        with mock.patch.dict(os.environ, {"RESUSKILL_HOME": str(path)}):
            self.assertFalse(doctor.check()["ready"])
        self.assertEqual(path.read_text(), "unchanged")

    def test_bundle_is_redacted_and_does_not_change_stored_data(self):
        profile.save(fixture("profile.json"))
        before = store.profile_path().read_bytes()
        destination = Path(self._tmp) / "debug bundle.json"
        result = diagnostics.bundle(str(destination))
        text = destination.read_text(encoding="utf-8")
        self.assertEqual(result["bundle"], str(destination))
        self.assertNotIn("Jordan Example", text)
        self.assertNotIn("jordan@example.com", text)
        self.assertEqual(json.loads(text)["bundle_version"], 1)
        self.assertEqual(before, store.profile_path().read_bytes())

    def test_bundle_does_not_create_a_missing_data_directory(self):
        root = Path(self._tmp) / "new" / "data"
        with mock.patch.dict(os.environ, {"RESUSKILL_HOME": str(root)}), \
                mock.patch.object(render, "find_browser", return_value=None):
            result = diagnostics.bundle(str(Path(self._tmp) / "fresh.json"))
        self.assertFalse(root.exists())
        self.assertFalse(result["data_summary"]["exists"])

    def test_bundle_refuses_existing_profile_and_symlinks(self):
        profile.save(fixture("profile.json"))
        path = store.profile_path()
        before = path.read_bytes()
        with self.assertRaises(ResuError):
            diagnostics.bundle(str(path))
        self.assertEqual(path.read_bytes(), before)
        profile.load()
        for target in (path, path.with_name("absent")):
            link = path.with_name("link-" + target.name)
            try:
                link.symlink_to(target)
            except OSError:
                self.skipTest("Creating symlinks requires permission on this platform")
            with self.assertRaises(ResuError):
                diagnostics.bundle(str(link))
            self.assertTrue(link.is_symlink())
            self.assertEqual(path.read_bytes(), before)
        self.assertFalse(path.with_name("absent").exists())

    def test_failed_bundle_write_does_not_leave_a_partial_file(self):
        profile.save(fixture("profile.json"))
        before = store.profile_path().read_bytes()
        target = Path(self._tmp) / "failed.json"

        def fail(data, stream, **kwargs):
            stream.write("{")
            raise OSError("disk full")

        with mock.patch.object(json, "dump", side_effect=fail), self.assertRaises(ResuError):
            diagnostics.bundle(str(target))
        self.assertFalse(target.exists())
        self.assertEqual(store.profile_path().read_bytes(), before)
        profile.load()

    def test_diagnostics_cannot_claim_reserved_storage_paths(self):
        root = Path(self._tmp)
        for name in ("profile.json", "format.json", "answer_bank.json", "project_evidence.json", "stories.json",
                     "jobs", "history", "imports", ".command-lock"):
            target = root / name
            with self.subTest(name=name):
                with self.assertRaises(ResuError):
                    diagnostics.bundle(str(target))
                with mock.patch.dict(os.environ, RESUSKILL_ERROR_LOG=str(target)):
                    diagnostics.record("status", ValueError("private error"))
                self.assertFalse(target.exists())
        self.assertTrue(doctor.check()["ready"])

    def test_bundle_cannot_share_an_error_log_or_append_to_it_on_failure(self):
        target = Path(self._tmp) / "errors.jsonl"
        with mock.patch.dict(os.environ, RESUSKILL_ERROR_LOG=str(target)), redirect_stdout(io.StringIO()), \
                redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["doctor", "--bundle", str(target)]), 1)
            self.assertFalse(target.exists())
            target.write_bytes(b"unchanged\n")
            self.assertEqual(cli.main(["doctor", "--bundle", str(target)]), 1)
            self.assertEqual(target.read_bytes(), b"unchanged\n")

    def test_bundle_collision_does_not_log_through_an_alias_of_the_target(self):
        target = Path(self._tmp) / "report.json"
        target.write_bytes(b"unchanged\n")
        log = target.with_name("log.jsonl")
        try:
            os.link(target, log)
        except OSError:
            self.skipTest("Hard links are unavailable on this file system")
        with mock.patch.dict(os.environ, RESUSKILL_ERROR_LOG=str(log)), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["doctor", "--bundle", str(target)]), 1)
        self.assertEqual(target.read_bytes(), b"unchanged\n")

    def test_bundle_rejects_a_link_before_attempting_to_open_it(self):
        # Windows can create a dangling link's destination even in exclusive mode.
        with mock.patch.object(Path, "is_symlink", return_value=True), \
                mock.patch.object(Path, "open", side_effect=AssertionError("destination opened")), \
                mock.patch.object(doctor, "check", return_value={"ready": True, "checks": []}), \
                mock.patch.object(diagnostics, "_data_summary", return_value={}), self.assertRaises(ResuError):
            diagnostics.bundle(str(Path(self._tmp) / "link"))

    def test_bundle_and_json_output_exclude_paths_check_details_and_log_contents(self):
        root = Path(self._tmp) / "private-employer"
        root.mkdir()
        (root / "format.json").write_text('{"version":"private-version"}')
        log = root / "private-log"
        log.write_text('private-malformed\n{"error":{"type":"private-type","message":"private-message"}}\n')
        target = root / "private-report.json"
        stdout = io.StringIO()
        env = {"RESUSKILL_HOME": str(root), "RESUSKILL_ERROR_LOG": str(log), "RESUSKILL_DEBUG": "1"}
        with mock.patch.dict(os.environ, env), redirect_stdout(stdout), \
                mock.patch.object(render, "find_browser", return_value="private-browser"):
            diagnostics.record("job show", ValueError("private-job"))
            cli.main(["doctor", "--bundle", str(target), "--json"])
        body = target.read_text(encoding="utf-8")
        self.assertNotIn("private-", body)
        self.assertNotIn("private-", stdout.getvalue())
        self.assertEqual(json.loads(body), json.loads(stdout.getvalue()))
        self.assertTrue(json.loads(body)["checks"])
        for check in json.loads(body)["checks"]:
            self.assertEqual(set(check), {"name", "status"})
