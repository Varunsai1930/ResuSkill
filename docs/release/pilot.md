# First-time tester pilot

**Status — waiting for three independent first-time testers.** Use one clean checkout at the candidate SHA for each person. The technical checks in [candidate verification](../verification/17-release-candidate.md) do not count as pilot sessions.

## Give this section to the tester

You’re helping test a local resume tool. Use only the built-in fictional example. Leave real resumes, contact details, job listings and passwords out of this session. You can stop at any time. You do not need an AI subscription.

Start with the [README](../../README.md) in the provided checkout. Try to do the following without coaching.

1. Check setup and open the fictional application review. Tell the observer when you can see the job and an original bullet.
2. Explain which requirement is missing. Find the salary question. Decide whether to skip it or supply a made-up answer, then check the result.
3. Explain the current status. If comfortable, approve the fictional draft. Explain what changed and whether anyone received it.
4. Locate the document you would share. Identify a file you would keep private. If a PDF is unavailable, show how you would print the resume.
5. Stop before deleting any files. Point out the command that would remove this demo. Tell the observer where you had to guess.

## Observer guide

- Use separate sessions with three people new to ResuSkill. Obtain consent for anonymous notes. Use an isolated OS account or sandbox with Python and Git, no prior skill install and no personal application data. Give the tester the local checkout at the recorded revision. Do not let a fresh clone of the default branch substitute for the candidate.
- Start timing at the first README instruction. Record the first time the correct review opens, even if more than ten minutes. Track setup friction separately. If they ask for help, record the exact obstacle and time before intervening. Never approve content on the tester’s behalf.
- Verify that they understand Rust is unmet, Python has evidence, and the user controls salary. A draft with no blockers still needs approval. Approval does not apply to the job. The reviewed resume is shareable. The review page, snapshots and diagnostic logs stay private.
- End with the tester’s permission to remove their fictional demo and test installation. Record only anonymized observations. Keep filled forms outside Git. Never request a screenshot of a personal terminal or real application.

## Blank private record

Copy this table into a private note. Leave unobserved fields blank. Do not infer a pass from a partial session.

| Observation | T1 | T2 | T3 |
|---|---|---|---|
| Candidate SHA and date | | | |
| OS, shell, Python and installation method | | | |
| Minutes to correct review | | | |
| Opened review without help | | | |
| Identified evidence and the unmet requirement | | | |
| Answered or skipped the sensitive question | | | |
| Distinguished draft, approval and submission | | | |
| Selected resume and protected review | | | |
| PDF or manual fallback located | | | |
| First obstacle, help given and total minutes | | | |
| Most useful improvement | | | |

**Proposed pass condition** — all three independently open the review within ten minutes, understand the states, resolve the sensitive question and select the shareable document. Record each miss. Fix any repeated blocker and retest the affected steps with fresh participants. Hold for any privacy or data-loss incident. Record only totals and the tested revision in [release status](status.md).
