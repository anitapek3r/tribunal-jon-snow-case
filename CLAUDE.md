# Tribunal

A Python command-line program that puts one case before 7 agents, 4 advocates and
3 judges, and reports 3 separate verdicts. It is a course project, graded on the working
trail in this repository as well as on the result.

Read `SPEC.md` before any task. It decides what to build. If code and spec disagree, stop
and ask which one is wrong.

## Rules that must never break

- Never combine the 3 verdicts: no majority, score or average, in code or in text.
- Never show a judge another judge's ruling, or an advocate another advocate's argument.
- Never infer a verdict from prose. Demand the fixed form twice, then record a failure.
- Never make a real model call without Shir's approval for that run. It costs money.
- Never read, print or commit `.env` or an API key.
- Never push, create a remote or publish anything without Shir's explicit approval.

## Current state

- Specification: version 1, approved 2026-12-27.
- Output design: draft examples in `docs/design/`, awaiting approval.
- Next: write the charge sheet and the 7 prompts as files. Code and tests: not started.
- Commands: none yet. Add the exact test, lint and run commands here once they exist.

Update this section in the same commit that changes the state.

## How to work

1. Change `SPEC.md` first when a requirement changes, then the code.
2. Commit the working state before any task that touches several files, adds a dependency
   or changes something that already works.
3. Do non-trivial work on a branch. Shir decides what is merged into `main`.
4. Write tests from the spec before the code. Take expected values from the spec, never
   from the program's output.
5. Use the fake model in every automated test.
6. After each change, run the checks and show the command with its output.
7. When a lesson is learned, record it as a rule here or as a pitfall in `SPEC.md`.

Use one agent by default. Add another only for a stated reason, such as a fresh review.

## Commits

- One logical change per commit.
- The subject says what changed. The body says why.
- Describe what really happened, including failures. Never backdate or rewrite history.

## What good work looks like

- Small, plain Python with type hints and few dependencies.
- Prompts, charge sheet and model assignments live in files, not inside code.
- Errors name the agent, the attempt and the reason.
- Bad answers are rejected and recorded, never repaired silently.
- A test fails when the behavior it protects is broken.

## Stop and ask Shir

- Before changing the wording of the charge sheet or a profile. The course fixes them.
- Before adding a dependency or anything listed as out of scope.
- Before weakening, skipping or deleting a test.
- After 2 failed attempts to fix the same problem.
- When the spec does not answer a question that affects results.
