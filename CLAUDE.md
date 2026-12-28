# The Tribunal

A simple website that puts one hard decision before 7 AI agents and returns 3 separate, reasoned verdicts. The case is TRB-JS-001: was Jon Snow justified in killing Daenerys Targaryen (HBO series)? It is a course project for Agentic Software Engineering, built by Shir and her project partner, "the engineers". The working trail in this repository is graded as well as the result.

Read `SPEC.md` before any task; it decides what to build. `INTENT.md` says why, `ROADMAP.md` says in what order. If code and spec disagree, stop and ask which one is wrong.

## Rules that never change

1. **Never combine the 3 verdicts.** No majority, score, summary verdict or "final decision", in code, UI or files.
2. **Judges are isolated.** A judge receives the charge sheet, all 4 arguments and the verdict format. It never sees another judge's ruling.
3. **Advocates run separately**, each with the same charge sheet.
4. **A verdict is exactly `JUSTIFIED` or `NOT JUSTIFIED`.** Anything else is a failed response. Never guess a verdict from the reasoning.
5. **Each run produces 2 files:** the protocol and the budget.
6. **The panel, protocol, charge sheet and case are fixed by the course.** Do not reword the facts or the profiles.
7. **No real model call without an engineer's approval for that run.** The whole project may spend 5 US dollars.
8. **Never read, print or commit `.env` or an API key.** A committed key is exposed for good.
9. **Never push, create a remote or publish without an engineer's explicit approval.** One engineer's approval is enough here and for paid runs. The only exception: approving a real run also approves the automatic upload of its 2 files.

## The panel

| Role | Agents |
|---|---|
| Defense | Jon Snow, Tyrion Lannister |
| Prosecution | Daenerys Targaryen, Grey Worm |
| Judges | A: Duty and Right (Kant), B: Harm and Liberty (Mill), C: Power and Responsibility (Arendt) |

Judges apply principles drawn from these thinkers. They do not pretend to be them.

## Current state

- Specification: version 4, merged from both partners' drafts, approved 2026-12-28.
- Output examples in `docs/design/`: approved 2026-12-28.
- `ARCHITECTURE.md`: version 1, approved 2026-12-28.
- `case/charge-sheet.md`, the 7 prompts (version 1.0) and the 2 output formats (version 1.1) in `prompts/`: approved 2026-12-28.
- Turn 1 of `ROADMAP.md`: the engine and offline mode are written in `tribunal/` and approved 2026-12-28. No OpenRouter client and no real run yet.
- Next: turn 2. The first real run is made there, from the website, so no engineer's computer holds a key.
- Commands, from the project folder with `.venv` active:
  - Install: `python -m pip install -e . --group dev`
  - Test: `python -m pytest`
  - Lint and format: `ruff check .` and `ruff format --check .`
  - Types: `mypy`
  - Offline run: `python -m tribunal --mode single-model` or `--mode multi-model`
- GitHub Actions runs the tests, lint, format, types and a search for secrets on every pushed branch (`.github/workflows/checks.yml`).
- `main` cannot be deleted or force-pushed. The rule that a failing check blocks a merge is not set yet.
- Not decided: the 7 models and the cost limit of a run. Do not assume them.

Update this section in the same commit that changes the state.

## How to work

- Change `SPEC.md` first when a requirement changes, then the code.
- Commit the working state before every agent run that changes several files, adds a dependency or touches something that works.
- Work on a branch. The engineers work side by side and review together, so an approved branch is merged straight into `main`, without a pull request.
- Merge into `main` with `git merge --ff-only`, so that `main` receives exactly the commit that was checked. If Git refuses, merge `main` into the branch, wait for the checks again, then retry.
- Write tests from the specification before the code. Tests never call a paid model.
- After each change, run the checks and show the command with its output.
- Send all model calls through one client, so that every call is logged and budgeted.
- Reject and record bad answers. Never repair them silently.
- Use one agent by default. Add another only for a stated reason, such as a fresh review.
- Take answers from the course material and the case pack first. Ask the engineers about real choices that these leave open.
- When an engineer corrects the agent, add the rule it implies to this file.
- At the end of each turn, review this file: remove what is stale, add what is missing.
- Write to the engineers in Hebrew. Keep repository files in English.

## Commits

- One logical change per commit. The subject says what changed, the body says why.
- Describe what really happened, including failures. Never backdate or rewrite history.

## Stop and ask

- Before adding a dependency or anything outside the specification.
- Before weakening, skipping or deleting a test.
- After 2 failed attempts to fix the same problem.
- When the spec does not answer a question that affects results.
