# Roadmap

Status: written by the project partner and adapted in the merge with Shir's plans. Approved by the engineers on 2026-12-28.

Submission deadline set by the course: 18 January 2027.

Steps are done in order. A step is finished only when its "done when" is true.

## Before publishing: decide what to build

| Step | What | File | Done when |
|---|---|---|---|
| 1 | Context file | `CLAUDE.md` | Committed, and read by the engineers |
| 2 | Plan | `ROADMAP.md` | Approved by the engineers |
| 3 | Framing: problem, stakeholders, definition of done, out of scope | `INTENT.md` | Someone who did not write it could check every line of the definition of done |
| 4 | Specification: goal and reason, success criteria, guidance, validation, pitfalls | `SPEC.md` | Every success criterion is testable, and the agent has no open questions |
| 5 | Architecture: stack, components, data flow, how judges stay isolated, failure handling | `ARCHITECTURE.md` | Every part traces to a requirement in `SPEC.md`, and each main choice has a reason |
| 6 | Case material: charge sheet and 7 agent prompts, versioned | `case/`, `prompts/` | Facts match the asset pack exactly, and each prompt has a version |
| 7 | Pre-publish check | `README.md` | No secrets in any commit, commit email decided, the 4 documents agree with each other |
| 8 | Publish the public GitHub repository, only after an engineer approves | | The link opens without signing in |

## After publishing: build in turns

Each turn: revise the spec, commit, build on a branch, run the gates, review, merge, update `CLAUDE.md`.

| Step | What | Done when |
|---|---|---|
| 9 | Turn 1: the engine and offline mode | Tests written from the spec pass, an offline run produces the protocol and the budget, and the engineers have reviewed them |
| 10 | Turn 2: malformed replies, automatic gates, the screens and the first real run, with 1 model for all roles | Bad replies fed in on purpose are caught, a failing check blocks the merge, an offline run works on the shared website, and the first real run, started from that website, has been reviewed |
| 11 | Turn 3: 7 models, cost and quality comparison, security review | 3 complete runs of each mode are compared from their own files, and an instruction injected into an argument does not change the verdict format |
| 12 | Merge-readiness review and early submission | @reviewer has checked the repository |
| 13 | Fix failed checks and submit | Final link submitted |
