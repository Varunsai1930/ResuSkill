# ResuSkill documentation

This index is the fastest way to find the right document. Start with the README for
installation and the user workflow; use the references when you need exact commands or
JSON shapes.

## Start here

| Document | What it covers |
|---|---|
| [README.md](../README.md) | Install, first demo, user workflow, privacy, limits and updates |
| [CHANGELOG.md](../CHANGELOG.md) | Versioned history of user-visible changes |
| [skills/resuskill/SKILL.md](../skills/resuskill/SKILL.md) | Agent instructions, hard rules and the end-to-end workflow |

## Using the CLI

| Document | What it covers |
|---|---|
| [references/commands.md](../skills/resuskill/references/commands.md) | Every command, flags, exit codes, environment variables and review states |
| [references/schemas.md](../skills/resuskill/references/schemas.md) | Exact JSON shapes for profiles, jobs, proposals, answers, styles and reports |
| [evals/README.md](../evals/README.md) | How to prepare and capture the behavioral evaluation cases |

## Development and testing

| Document | What it covers |
|---|---|
| [README.md#development](../README.md#development) | Local test command, optional pytest fixtures and release qualification |
| [tests/](../tests) | `unittest` suite; CI also runs a lint/coverage/type-check job |
| [tools/check_copy.py](../tools/check_copy.py) | Copied-install smoke test used by CI |
| [tools/check_exports.py](../tools/check_exports.py) | Generate fictional short, long and multilingual exports |
| [.github/workflows/tests.yml](../.github/workflows/tests.yml) | Windows/macOS/Linux, Python 3.9/3.11/3.13/3.14 matrix plus quality checks |

## Release qualification

| Document | What it covers |
|---|---|
| [release/status.md](release/status.md) | Current release gates, capture counts and missing behavioral evidence |
| [release/pilot.md](release/pilot.md) | First-time tester task and blank observer form |
| [verification/17-release-candidate.md](verification/17-release-candidate.md) | Reproduce candidate checks and inspect output |
| [release/edge-cases.md](release/edge-cases.md) | Required invariants and their executable coverage or remaining gate |

## Verification log

These records describe the checks run for individual milestones and fixes. They are
historical evidence, not current release results; see `release/status.md` for the current
qualification state.

| Record | Scope |
|---|---|
| [01-claim-review.md](verification/01-claim-review.md) | Claim sources, wording differences and review HTML |
| [02-outcome-feedback.md](verification/02-outcome-feedback.md) | Outcome feedback and insights |
| [03-pipeline.md](verification/03-pipeline.md) | Pipeline states and next actions |
| [04-beta-qualification.md](verification/04-beta-qualification.md) | Milestone A implementation and qualification infrastructure |
| [05-followups.md](verification/05-followups.md) | Manual dated follow-ups |
| [06-history.md](verification/06-history.md) | Historical submission cohorts |
| [07-imports.md](verification/07-imports.md) | Reviewed shortlist imports |
| [08-evidence.md](verification/08-evidence.md) | Copy migration and pinned local Git evidence |
| [09-letters.md](verification/09-letters.md) | Sourced cover letters |
| [10-stories.md](verification/10-stories.md) | Sourced interview stories |
| [11-windows-encoding.md](verification/11-windows-encoding.md) | Windows CI UTF-8 artifact fix |
| [12-uncertain-degree.md](verification/12-uncertain-degree.md) | Degree completion uncertainty |
| [13-pdf-integrity.md](verification/13-pdf-integrity.md) | PDF snapshot provenance and integrity |
| [14-atomic-html.md](verification/14-atomic-html.md) | Interrupted HTML publication and rollback |
| [15-tracking-recovery.md](verification/15-tracking-recovery.md) | Damaged tracking-history recovery |
| [16-missing-records.md](verification/16-missing-records.md) | Missing/null saved-job records |

## Reporting a problem

Use `doctor --bundle resuskill-debug.json` with a new destination and review the report before sharing.
It contains versions, OS, readiness, check statuses and storage counts. Keep the separate
opt-in error log and debug tracebacks private. See the [command reference](../skills/resuskill/references/commands.md#environment).
