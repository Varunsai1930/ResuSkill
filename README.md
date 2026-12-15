# ResuSkill

[![Tests](https://github.com/Varunsai1930/ResuSkill/actions/workflows/tests.yml/badge.svg)](https://github.com/Varunsai1930/ResuSkill/actions/workflows/tests.yml)

ResuSkill helps you turn a confirmed profile and a job description into a tailored resume, a requirements checklist and answers you can review. Use it with **Claude Code or Codex**. You decide what to approve and submit your own application.

**Friend testing is open.** The [public beta](docs/release/status.md) is pending human review of [34 scenarios per client](evals/README.md). Try the fictional application first. It requires no account or API key.

## Install and try a fictional application

You need Git and Python 3.9 or later. The CLI needs no Python packages. Run these commands in Bash or Zsh on macOS or Linux. If you already have a checkout, start in its root and skip the clone.

```bash
git clone https://github.com/Varunsai1930/ResuSkill.git
cd ResuSkill
./install.sh
python3 skills/resuskill/scripts/resuskill.py doctor
python3 skills/resuskill/scripts/resuskill.py demo
```

<details>
<summary>Windows PowerShell</summary>

```powershell
git clone https://github.com/Varunsai1930/ResuSkill.git
cd ResuSkill
python skills/resuskill/scripts/resuskill.py doctor
python skills/resuskill/scripts/resuskill.py demo --shell powershell
```

For agent discovery, copy the entire `skills/resuskill` folder into `$HOME/.agents/skills` for Codex or `$HOME/.claude/skills` for Claude Code. Create the parent directory if needed. Avoid merging with a previous copy. Alternatively use `./install.sh --copy` in Git Bash and request `demo --shell bash` there.

</details>

A missing profile is expected on first use. A missing browser affects automatic PDF printing only. Fix any **ERROR** from `doctor` before importing your own information.

1. Open the printed **review.html** path in a browser. Check the source of the Python bullet, the missing Rust skill and the unanswered salary question. Open **resume.html** to see what an employer would receive.
2. Copy the demo's **skip** command, or replace the answer placeholder with fictional text and run that command instead. The generated commands select only the demo directory. Do not set a permanent `RESUSKILL_HOME` for this exercise.
3. Run the printed **package check** command. Expect “No blockers” and a **Draft** state. Refresh the files with the next command and reopen the review. Warnings about the fictional listing are expected.
4. If you agree with the draft, run **package approve**. Approval records your decision locally. Nothing has been sent.
5. Run **render --pdf**. Open the PDF at the printed path and check the text, links and page breaks. If the browser cannot run, open the newly generated `resume.html` and choose **Print → Save as PDF**. An older PDF may still exist after a failed export.
6. Keep `review.html`, source files and diagnostic logs private. Copy out any demo files you want to keep before running the optional cleanup command.

Use `demo --json` for machine-readable paths, steps and commands. `demo --output NEW_DIR` uses a new folder you choose. `demo --clean DATA_DIR` removes the entire marked demo directory and its exports. Keep other files out of that directory.

## Connect your agent

`install.sh` symlinks `skills/resuskill` into `~/.claude/skills/` and `~/.agents/skills/` (the [documented Codex user location](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)). Use `./install.sh claude` or `./install.sh codex` for one tool, or add `--copy` to copy instead of symlinking. Keep the cloned repository in place when using symlinks. Restart the agent if the skill does not appear.

For a custom or older Codex install location, set `RESUSKILL_CODEX_SKILLS_DIR` to the complete skills directory before running the installer. If you already have ResuSkill under `~/.codex/skills/`, remove that previous skill installation before installing in the new location so it is not discovered twice. Your application data in `~/.resuskill/` is separate from the installed skill.

**Claude Code plugin (alternative):** inside Claude Code run `/plugin marketplace add Varunsai1930/ResuSkill`, then `/plugin install resuskill@resuskill`.

## Use it

Restart the client and ask in a fresh chat. Use the skill name shown in your client's picker if needed.

- "Use resuskill to set up my profile from this resume." (attach or point to the file)
- "Add this job and show me how I match." (paste the description)
- "Tailor my resume for the Demo Corp job."
- "Here are the application questions: …"
- "Check the package and export the PDF."
- "I submitted it. Mark it applied." / "Show my applications."

Check the proposed profile changes and compare every rewritten line with its source. Answer sensitive questions yourself or explicitly skip optional ones. Decline any unreviewed change.

## Why it's trustworthy

A skill is instructions an agent follows, so ResuSkill pairs its workflow with executable checks:

| The agent | The CLI |
|---|---|
| Talks to you, reads your resume, drafts content | Stores your profile, jobs and packages under `~/.resuskill/` |
| Extracts job requirements | Rejects any requirement whose quote isn't really in the job description |
| Rewrites bullets for the job | Rejects bullets with numbers, years, technologies or credentials their sources don't contain |
| Drafts answers to allow-listed writing prompts | Fills exact factual fields from your profile; leaves sensitive and unclear questions to you |
| Explains results | Computes a deterministic **Met / Unmet / Unknown** checklist (no fake scores) |
| | Tracks Draft / Approved / Stale, and freezes exactly what you submitted |

Missing information stays **Unknown** in the checklist. The CLI checks citations and selected claim types; it cannot prove that a paraphrase is true or authenticate whether an agent actually obtained your approval.

## Finding jobs

Ask "find me data analyst jobs" and the agent runs `profile search-terms --role "Data Analyst"`, which builds search queries from the skills your profile actually backs (ranked by how many roles and projects use them), your location and work-mode preferences, and your level. Queries start with at most two confirmed skills and include broader alternatives without skills; the agent chooses skills relevant to each role. It searches with its own web search tool, checks individual employer postings for location and timing, removes duplicates and expired ads, lists verified postings with links and a quick fit note, and saves only the ones you pick, then continues with the normal checklist and tailoring.

Search locations come from your saved preferences or an explicit `--location` city/region. If they are missing, the agent asks you; your contact address is never used to infer a search location. Remote-only preferences apply even with an explicit city, and uncertain graduation dates or additional degrees leave your target level Unknown until you clarify it. Use `--level` to set the level you want; `--level any` leaves searches unrestricted by level. Mid-level and management titles keep their stated level.

The agent records live checks with `job observe`: source, timestamp, visible open/closed status, deadline, program dates and eligibility conditions. `jobs`, the HTML review and `package check` show expired, stale or unverified listings and conditional alternatives. A saved job is not automatically an open vacancy; observations older than seven days need rechecking. The CLI remains offline and cannot guarantee that a posting is still open.

## Showcasing GitHub projects

Give the agent your GitHub and LinkedIn links when it builds your profile. Before tailoring a resume, it reads your public GitHub repositories, ranks them against the job with `job repos`, and suggests the few that best show relevant work. A project reaches your resume only after you confirm it into your profile, with your role, dates and any outcomes in your words. LinkedIn needs a login, so the agent asks you to save your LinkedIn profile as a PDF instead of reading it.

## Example

```text
You:    Here's the job description for Demo Corp's backend internship. How do I match?
Agent:  Met 5 · Unmet 1 · Unknown 1
        ✓ Python and SQL: profile lists both
        ✓ Pursuing a CS bachelor's: B.S. Computer Science, Example State University
        ✓ REST APIs: you confirmed your Sample Analytics API bullet as evidence
        ✗ Rust (preferred): you said you don't have it
        ? Java or Kafka (preferred): not in your profile. Have you used either?

You:    Tailor my resume for it.
Agent:  [writes a proposal → CLI rejects "Built Java pipelines…": Java isn't in that bullet's sources]
        Here's a revised version; open review.html to compare each line with the original.
```

## What gets produced

Each job has a directory under `~/.resuskill/jobs/<job-id>/`.

- `out/review.html` (private) contains the checklist, claim-by-claim sources and wording changes, current rule-check results, and every answer with its label. Meaning and attribution remain human review tasks; a passing rule check is not approval.
- `out/resume.html` is a single-column A4 resume; names, employers, dates and degrees always come from your profile.
- `out/<Your_Name>_Resume.pdf` is printed with your local Chrome/Edge (or use Print → Save as PDF).
- `snapshots/<time>/` holds a frozen copy of what you submitted, unaffected by later profile edits.

## Privacy

- The CLI stores your local records in `~/.resuskill/` (override with `RESUSKILL_HOME`). Back up this whole directory, including the JSON, exports and snapshots.
- Your agent sends what it reads, including your profile, to its model provider (Anthropic or OpenAI) as part of normal use, under your account's terms. Leave anything confidential out of the profile.
- Nothing is uploaded anywhere else. The skill's CLI makes no network requests.
- When you share a GitHub link, the agent reads your public repositories from GitHub's API.
- When you ask the agent to find jobs, it sends search terms (target roles, skills, locations, never your name or contact details) to its web search provider.

## Limits

- Automated checks catch invented numbers, technologies and credentials; they can't judge meaning. Your review is what makes the content accurate.
- Job search uses your agent's own web search, so it only works in clients that have one. Many job boards block automated access; the agent marks postings it could not open as unverified. It does not fill employer forms or submit applications.
- One profile, configurable resume presentation, English-oriented keyword rules. Use `render JOB --proposal --style skills/resuskill/assets/navy_style.json` for the included navy style, or create validated style JSON using the [presentation schema](skills/resuskill/references/schemas.md). The agent can translate supported design choices from a supplied resume; this is not pixel-exact PDF template import. Inspect page breaks before sharing.
- Unknown questions default to user input. The conservative writing-prompt allow-list may send harmless questions to you too.
- Cross-client behavioral evaluation is still required before claiming a validated public release. The [34-case v7 suite](evals/README.md) records this separately from Python test results.

## Updating, restoring and uninstalling

- **Back up first.** Stop active commands and copy the entire `~/.resuskill/` folder, or your custom `RESUSKILL_HOME`, to a new private location outside the checkout and skills folders. Keep the original until the backup works.
- **Update.** For an unmodified linked checkout, run `git pull --ff-only` in the repo. For copies, move the old installed folder outside the skills directory, then run `./install.sh --copy` for the same targets. For the Claude plugin use `claude plugin marketplace update resuskill` and `claude plugin update resuskill@resuskill`. Restart the client and run `doctor`.
- **Restore.** Copy the backup into a new empty directory. Point `RESUSKILL_HOME` there for a test session, run `doctor`, then verify `profile show` and `jobs` locally. Keep the damaged directory separate. Missing `format.json` means original v1 storage. Invalid markers stop writes. Never delete a format marker to force a downgrade.
- **Uninstall.** Remove only the `resuskill` link or copied folder under the selected agent's skills directory. With the Claude plugin use `claude plugin uninstall resuskill@resuskill`, then optionally `claude plugin marketplace remove resuskill`. Restart the client. The application directory is separate and stays in place.

Check the installed CLI with `python3 "<installed-skill>/scripts/resuskill.py" --version`. This candidate reports `0.1.1-rc.1`. Older approvals can become stale when validation rules change. Review any changed evidence and re-export PDFs from older renderers before recording submissions. See [CHANGELOG.md](CHANGELOG.md).

## Troubleshooting

Run `python3 skills/resuskill/scripts/resuskill.py doctor --pdf-smoke` to test printing with temporary fictional content. For multilingual resumes, copy names and project titles from the PDF into plain text. If a reader drops or changes characters, compare a second reader and inspect the original HTML before sharing.

For a [bug report](https://github.com/Varunsai1930/ResuSkill/issues/new?template=bug_report.yml), use fictional input. Run `doctor --bundle resuskill-debug.json` with a **new filename** separate from application data and your error log. Review the file first. It includes versions, OS, status codes and storage counts. It omits paths, raw diagnostics and log contents. The optional `RESUSKILL_ERROR_LOG` and `RESUSKILL_DEBUG=1` output can include personal details. Keep them private. Failed bundle attempts skip the error log to protect the destination.

## Multi-job resume packs

After preparing a proposal for each selected job, run `batch-export JOB1 JOB2 --output /path/to/new-pack --pdf`. The pack includes a review index, per-job HTML/PDF files, a failure report and a ZIP. It does not approve drafts or apply for jobs. Use `--accepted` for already accepted resumes and `--style F` for a pack-specific presentation. Share only the intended resumes: the review pages contain source evidence and application context. See the [command reference](skills/resuskill/references/commands.md).

## ATS preflight

Use `ats JOB --proposal --pdf /path/to/resume.pdf` before sharing a tailored draft. It checks current source validity, required/preferred skill groups, missing contact/education details, and text retained in the actual PDF. Supported omissions come with sources; unconfirmed skills stay out. PDF checks need local Poppler or optional `pypdf`, and are explicitly marked unrun when unavailable. This is an offline review aid with concrete findings, not a simulated employer score or a guarantee of parsing or selection. See the [command reference](skills/resuskill/references/commands.md#ats-preflight).

## Learning from recorded results

Ask “What gaps keep appearing across my saved jobs?” or run `python3 skills/resuskill/scripts/resuskill.py insights`. The report counts recorded application statuses and groups recurring requirements, separating missing evidence from confirmed missing skills. It shows the jobs and evidence behind each finding, preserves alternative requirements, and recalculates against your current profile. It does not infer rejection causes or claim a conversion rate from incomplete tracking history. Add `--json` for structured output.

## See what needs attention

Run `python3 skills/resuskill/scripts/resuskill.py pipeline` for review states, listing freshness, deadlines, blockers and suggested next steps. Add `--output NEW_DIR` for a local HTML overview and JSON report. Applied jobs point to recording progress; stale approvals and pending drafts point back to review. Reports leave application records unchanged and show incomplete data explicitly. They do not schedule reminders or contact employers.

## Development

```bash
python3 -m unittest discover -s tests
python3 tools/check_copy.py
```

The CLI is `skills/resuskill/scripts/resuskill.py` (`--help` lists every command). The [command reference](skills/resuskill/references/commands.md) and [JSON schemas](skills/resuskill/references/schemas.md) describe the supported interface. [docs/README.md](docs/README.md) indexes every user, development and verification document. Tests and evaluation cases use fictional data. A companion web app with the same workflow lives at [ResuApply](https://github.com/Varunsai1930/ResuApply).

`pytest` is optional; `tests/conftest.py` provides `isolated_home`, `seeded_home` and `run_cli` fixtures for new tests. CI runs the full `unittest` suite on Windows/macOS/Linux with Python 3.9/3.11/3.13/3.14, a copied-install smoke test, and a lint, coverage and type-check job.

For release qualification, follow the [candidate checks](docs/verification/17-release-candidate.md), [pilot](docs/release/pilot.md) and [evaluation guide](evals/README.md). Tag a version and publish its changelog only after reviewing those results. This checkout's unreleased changes are not a published GitHub release.

## License

[MIT](LICENSE)
