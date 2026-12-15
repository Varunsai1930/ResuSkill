import copy
import io
from pathlib import Path
from unittest import mock
from contextlib import redirect_stdout, redirect_stderr
from helpers import IsolatedHome, fixture
from resuskill_core import checklist, jobs, package, store
from resuskill_core.cli import main
from resuskill_core.util import ResuError


class JobRecoveryTests(IsolatedHome):
    def test_only_absent_marker_selects_legacy_storage(self):
        marker = Path(self._tmp) / "format.json"
        self.assertEqual(store.data_version(), 1)
        for raw in ("null", "{", "false", "[]", '{"version":1}', '{"version":true}', '{"version":999}'):
            with self.subTest(raw=raw):
                marker.write_text(raw)
                with self.assertRaises(ResuError):
                    store.data_version()
                self.assertEqual(marker.read_text(), raw)
        marker.write_text('{"version":2}')
        self.assertEqual(store.data_version(), 2)
        self.assertEqual(jobs.add("Test", "Dev", "Python")["schema_version"], 2)

    def test_failed_creations_leave_no_ghost_jobs_or_changes_to_existing_data(self):
        root = Path(self._tmp)
        marker = root / "format.json"
        for raw in ("null", '{"version":999}', "invalid"):
            marker.write_text(raw)
            for retry in range(2):
                with self.subTest(raw=raw, retry=retry), self.assertRaises(ResuError):
                    jobs.add("Test", "Dev", "Python")
                self.assertEqual(list(root.iterdir()), [marker])
                self.assertEqual(marker.read_text(), raw)
        marker.unlink()
        damaged = store.jobs_dir() / "test-dev"
        damaged.mkdir()
        with mock.patch.object(store, "write_json", side_effect=OSError("disk full")), self.assertRaises(OSError):
            jobs.add("Test", "Dev", "Python")
        self.assertEqual(list(store.jobs_dir().iterdir()), [damaged])
        self.assertEqual(jobs.add("Test", "Dev", "Python")["id"], "test-dev-2")

    def test_save_failure_never_deletes_nonempty_folder(self):
        def fail(path, data):
            (path.parent / "keep.txt").write_text("keep")
            raise OSError("disk full")

        with mock.patch.object(store, "write_json", side_effect=fail), self.assertRaisesRegex(OSError, "disk full"):
            jobs.add("Test", "Dev", "Python")
        self.assertEqual((store.jobs_dir() / "test-dev" / "keep.txt").read_text(), "keep")


    def test_malformed_evidence_overrides_and_questions_fail_before_review(self):
        job = self.seed()
        package.propose_resume(job, fixture('proposal_good.json'))
        original = jobs.load(job)
        cases = []
        for field in ('evidence', 'overrides', 'questions'):
            for value in (None, False, 0, 'broken', ['broken']):
                bad = copy.deepcopy(original)
                bad[field] = value
                cases.append(bad)
        for field, value in [('evidence', {'r1': {'sources': [None]}}),
                             ('evidence', {'r1': {'sources': ['exp-1-b1'], 'source_hashes': []}}),
                             ('overrides', {'r1': {'profile_revision': 1}}),
                             ('questions', [{'id': 'q1', 'text': 'Question'}])]:
            bad = copy.deepcopy(original)
            bad[field] = value
            cases.append(bad)
        path = store.job_dir(job) / 'job.json'
        for bad in cases:
            store.write_json(path, bad)
            before = path.read_bytes()
            for command in (['checklist', job], ['render', job, '--proposal'], ['package', 'check', job]):
                with self.subTest(command=command, job=bad), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    self.assertEqual(main(command), 1)
                self.assertEqual(path.read_bytes(), before)

    def test_legacy_evidence_without_hashes_remains_readable(self):
        job = self.seed()
        checklist.link(job, 'r4', ['exp-1-b1'])
        record = jobs.load(job)
        record['evidence']['r4'].pop('source_hashes')
        store.write_json(store.job_dir(job) / 'job.json', record)
        self.assertEqual(jobs.load(job), record)
