# The Tribunal

One hard decision, 7 AI agents, 3 separate verdicts.

The Tribunal puts case TRB-JS-001 before a panel of AI agents: **was Jon Snow justified in killing Daenerys Targaryen?** (HBO series *Game of Thrones*). Four advocates argue the case, then 3 judges rule on it, each from a different principle.

The 3 verdicts are never combined. There is no majority, score or final decision, because the purpose is to show where careful judges disagree and why.

## Status

**The engine works offline.** It performs a full run with prepared answers and writes both files. No real model has been called yet, and there is no website yet.

## Run it offline

Offline runs are free and need no key. Their answers were prepared in advance and not produced by a model. You need Python 3.13 or later and pip 25.1 or later.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e . --group dev
python -m tribunal --mode multi-model
```

On macOS or Linux, the second line is `source .venv/bin/activate`. The other mode is `single-model`. Each run saves `protocol.md` and `budget.json` in its own folder under `offline-runs/`, which Git ignores.

To check the code:

```
python -m pytest
ruff check .
ruff format --check .
mypy
```

## The panel

| Role | Agents |
|---|---|
| Defense | Jon Snow, Tyrion Lannister |
| Prosecution | Daenerys Targaryen, Grey Worm |
| Judges | A: Duty and Right (based on Kant), B: Harm and Liberty (based on Mill), C: Power and Responsibility (based on Arendt) |

The judges apply principles drawn from these thinkers. They do not claim to give the verdicts the thinkers would have given.

## How a run works

1. Each advocate receives the same charge sheet and argues separately.
2. Each judge receives the charge sheet and all 4 arguments, and rules without seeing another judge's ruling.
3. The run writes 2 files: a **protocol** with the arguments and the verdicts side by side, and a **budget** with the tokens and cost.

A run uses either 1 model for all 7 roles or 7 different models, to be reached through OpenRouter. An invalid answer is retried and recorded, never repaired or guessed.

The [example protocol](docs/design/protocol-example.md), [example of an incomplete run](docs/design/protocol-incomplete-example.md) and [example budget](docs/design/budget-example.json) show the planned layout. Their content is invented; no model was called.

## Documents

| File | What it answers |
|---|---|
| [INTENT.md](INTENT.md) | Why we build it, for whom, and what done means |
| [SPEC.md](SPEC.md) | What to build and how it is checked |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How it is built |
| [ROADMAP.md](ROADMAP.md) | In what order |
| [case/](case/) and [prompts/](prompts/) | What the agents read |
| [CLAUDE.md](CLAUDE.md) | The working rules for the AI agent |
| [Case asset pack](<Tribunal_Jon_Snow_Case_Asset_Pack (2).pdf>) | The charge sheet and the 7 profiles, supplied by the course |

## About

A course project for Agentic Software Engineering, built by [shirjer2401-ux](https://github.com/shirjer2401-ux) and [anitapek3r](https://github.com/anitapek3r) with Claude Code.
