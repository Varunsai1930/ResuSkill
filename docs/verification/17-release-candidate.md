# Verify a release candidate

Use a clean checkout at a single revision. Keep logs, exported pages, screenshots, local paths and tester notes in a private directory outside the repository. Record the exact operating system, Python, browser and client versions with each run. Publish only reviewed summaries.

## 1. Identify and test the checkout

Run in Bash with a new virtual environment on Python 3.13 or 3.14. The application itself requires only Python 3.9 or later. Set `QA` to a new, private directory outside this checkout.

```bash
QA=$(mktemp -d)
git status --porcelain
git rev-parse HEAD
git rev-parse HEAD:skills/resuskill
python3 -c 'import hashlib,pathlib; print(hashlib.sha256(pathlib.Path("evals/cases-v7.json").read_bytes()).hexdigest())'
python3 -m venv "$QA/env"
source "$QA/env/bin/activate"
python3 -m pip install -r requirements-dev.txt
python3 skills/resuskill/scripts/resuskill.py --version
ruff check .
mypy
python3 -m pytest -q tests/test_harness_fixtures.py
python3 -m coverage run -m unittest discover -s tests
python3 -m coverage report
python3 tools/check_copy.py
RESUSKILL_HOME="$QA/empty" python3 skills/resuskill/scripts/resuskill.py doctor --pdf-smoke
python3 skills/resuskill/scripts/resuskill.py demo --json
```

Both status checks, before and after testing, should be clean. Use the [pinned v7 manifest](../../evals/README.md) and require every configured CI job on the pull request. Check the tested tree if the host builds a merge commit. Tests exercise fictional records, including the scoring calculator. They cannot establish agent behavior.

## 2. Exercise installations and recovery

Use a disposable account or an isolated home per method. Keep the checkout and home paths long enough to include spaces. Clear inherited client and skill directory overrides. Never remove a real installation for this check.

1. Run `./install.sh` and repeat it. Verify the two symlinks target the candidate. In another empty home run `./install.sh --copy` and check that neither installed folder depends on the repository. Start the CLI from outside the checkout.
2. Use Codex’s skill list and Claude Code’s available commands to confirm each client recognizes one ResuSkill installation. Verify the resolved path when available. Discovery does not require a model response.
3. In a third home validate both manifests under `.claude-plugin`. Register the absolute checkout as a local marketplace with `claude plugin marketplace add PATH`, install `resuskill@resuskill`, inspect `claude plugin details resuskill@resuskill` and confirm discovery. Never install a second standalone copy in the same test home.
4. Try the [quickstart](../../README.md) from the installed skill. Run the generated skip and check commands in Bash and PowerShell when available. Verify a separate profile stays unchanged. At phone width, check that the long draft and its sources appear below the full question. Inspect the fictional package before approval and verify approval does not change tracking to applied.
5. Create a fictional record on the previous build. Save a byte-for-byte data backup. Update the linked or copied skill and exercise plugin update. Verify both current data and a separate restored copy with `doctor`, `profile show` and `jobs`. Remove each test installation, restart discovery and compare data hashes. Only the skills should disappear.

## 3. Inspect exported documents

```bash
python3 tools/check_exports.py --output "$QA/visual checks" --pdf
git status --porcelain
```

The helper generates isolated draft records with the normal validation and print paths. Omit `--pdf` for HTML only. Existing directories are refused. Inspect **every page** and save the evidence privately.

| Example | What to check |
|---|---|
| Short | Name, contact line, dates, education, summary, skills, phone, email and working link destinations |
| Long | Full portfolio URL, no horizontal clipping, sensible page breaks between roles, no blank page, skills together |
| Multilingual | Zoë García 山田, Montréal, 東京, Aufgabenübersicht and परियोजना render and extract correctly |
| All three | Check the resume and private review on a phone-width screen and a desktop. Keep status labels and question IDs on one line. Confirm the salary question is only on the review page. Verify links by comparing destinations without navigating to fictional sites. |

Run `ats JOB --pdf FILE` with the corresponding example directory as `RESUSKILL_HOME`. Compare extracted content against the HTML and inspect a rasterization of each PDF. Poppler or optional pypdf can extract text. A clean text check alone cannot prove visual fit. If extracted characters are corrupt, compare another reader, retain the warning and do not claim universal compatibility.

For the failure path, set `RESUSKILL_BROWSER` to a nonexistent file **for one render**. Require a nonzero exit, a usable HTML path, clear manual printing instructions and unchanged previous PDF bytes. Test the original browser again without the override.

## Findings on the development candidate

The original contact row overflowed the viewport and truncated a long printed portfolio address. After wrapping, the three examples fit at 390 and 1024 pixels. Local Chrome produced one, two and one pages respectively. The long document preserved the full visible URL. Separate text and link checks are necessary.

On macOS, pypdf 6.21.4 returned a null character within the Hindi project name. The glyphs were visible and an independent MuPDF extraction recovered the original text. ResuSkill now flags unreadable characters for review. Check complex scripts in the intended reader before sending a resume.

See [release status](../release/status.md) for open gates and [the pilot](../release/pilot.md) for human usability checks.
