# The Tribunal

An application that puts one hard decision before 7 AI agents and returns 3 separate, reasoned verdicts. The case is TRB-JS-001: was Jon Snow justified in killing Daenerys Targaryen (HBO series)? It is a course project for Agentic Software Engineering.

## Rules that never change

1. **Never combine the 3 verdicts.** No majority, score, summary verdict or "final decision", in code, UI or files. The purpose is to show where careful judges disagree.
2. **Judges are isolated.** A judge receives the charge sheet, all 4 arguments and the verdict format. It never sees another judge's ruling.
3. **Advocates run separately**, each with the same charge sheet.
4. **A verdict is exactly `JUSTIFIED` or `NOT JUSTIFIED`.** Anything else is a failed response. Never guess a verdict from the reasoning.
5. **Each run produces 2 files:** the protocol (arguments and verdicts) and the budget (tokens and cost).
6. **The panel, protocol, charge sheet and case are fixed by the course.** Do not reword the charge sheet's facts.

## The panel

| Role | Agents |
|---|---|
| Defense | Jon Snow, Tyrion Lannister |
| Prosecution | Daenerys Targaryen, Grey Worm |
| Judges | A: Duty and Right (Kant), B: Harm and Liberty (Mill), C: Power and Responsibility (Arendt) |

Judges apply principles drawn from these thinkers. They do not pretend to be them.

## Standards

- All model calls go through one client, so that every call is logged and appears in the budget.
- Models are reached through OpenRouter. The key lives in `.env` and is never committed, because a committed key is exposed for good.
- Write tests from the specification, not from the code, because tests drawn from the code confirm its faults.

## How we work

- Commit before every agent run. One change per commit, with an honest message that says what changed and why.
- Never backdate commits or rewrite history.
- Do not add features outside the specification. Ask first.
- When the engineer corrects the agent, add the rule it implies to this file.
- Write plans as ordered steps without dates.
- Draft documents from the course material and the case pack. Do not interview the engineer about what these already answer; state assumptions in the draft instead.
- Write to the engineer in Hebrew. Keep repository files in English.
- At the end of each turn of the spiral, review this file: remove what is stale, add what is missing.

## Not decided yet

Technology stack, user interface, storage and models. Do not assume them.
