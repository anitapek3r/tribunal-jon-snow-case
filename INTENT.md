# Intent

Status: written by the project partner and adapted in the merge with Shir's plans. Approved by the engineers on 2026-12-28. Revised after each build.

Sources: the course program page, study modules 6 and 9, and the Jon Snow case asset pack (TRB-JS-001, version 1.0). The main user and the single-case scope were chosen by the engineers.

## Problem statement

A person facing a hard decision who asks an AI for help usually gets one confident answer. That answer hides three things: that careful people would disagree, what the strongest case for the other side is, and which principle and which doubt the conclusion rests on. The person can accept the answer or reject it, but has little to weigh.

## Primary usefulness

To let a person see one hard decision argued from both sides and judged from 3 different principles, so that they can see where careful judgment divides and why.

This is why the verdicts are never combined: a combined verdict would be one more answer to accept.

## Users and stakeholders

| Who | What they need |
|---|---|
| **Main user:** a person who faces hard decisions and wants to learn to weigh them | To follow the disagreement and its reasons without technical knowledge |
| The engineers, Shir and her project partner, who build and run the Tribunal | To see what each run did, what failed and what it cost |
| The lecturer, who reviews the repository | To trace each result to a specification, a prompt version and a check |
| OpenRouter and the model providers, on whom each run depends | Not controlled by us: models can fail, change, or be withdrawn |
| Kant, Mill and Arendt, whose ideas the judges use | Not to have verdicts presented as their own |
| The writers of the series, whose story is the case | To have events reported as shown, with guesses labeled as guesses |

## Definition of done

Each line can be checked by someone who did not write it.

1. One run starts from the charge sheet for TRB-JS-001 and calls all 7 agents: 4 advocates and 3 judges.
2. Each advocate's output has the 5 required parts: position, argument with 3 points, strongest point against, doubt, and a closing of 120 words or fewer.
3. Each judge's output has the 5 required parts: verdict, main principle, at least 2 reasons, strongest objection, and doubt.
4. Each verdict is exactly `JUSTIFIED` or `NOT JUSTIFIED`. Any other response is retried up to 2 times, then recorded as failed, never guessed.
5. The recorded input of each judge contains the charge sheet and all 4 arguments, and no other judge's ruling.
6. Each run writes 2 files: a protocol with the 3 verdicts side by side, and a budget with the tokens of each agent and the total cost.
7. No file or screen contains a combined verdict, a vote count or a recommendation.
8. The user can choose between 2 modes: **single-model** (1 model for all 7 roles) and **multi-model** (a different model for each role). There are 3 complete runs of each. Their quality and cost are compared in writing.
9. The 7 prompts are versioned, and each protocol names the prompt versions and models it used.
10. The automated checks pass, and a deliberately malformed model response makes the relevant check fail.
11. A failure is shown as a failure. Every retry is recorded in the run's files, and a failed model is never replaced by another.
12. Spending is bounded: a run stops before it passes its cost limit, and all real calls together cost no more than 5 US dollars.

One check needs a human reader: a person who has not seen the project reads a protocol and can say where the 3 judges differ and why.

## Out of scope

A reasonable person might expect each of these. We leave them out on purpose.

- **A final or majority verdict.** It would hide the disagreement the Tribunal exists to show.
- **Other cases, including the user's own.** The course fixes the case, and the 4 advocates belong to this story.
- **Advice on the user's own decision.** The Tribunal shows ways of weighing; it does not recommend.
- **Judges who discuss, or see each other's rulings.** Their independence is what makes the difference between them meaningful.
- **A ruling under real criminal law.** The charge sheet asks for a moral and political judgment.
- **Evidence from the novels, interviews or fan theories.** The case pack excludes it.
- **The verdicts Kant, Mill or Arendt would have given.** The profiles only apply principles taken from their books.

## Constraints

| Constraint | Kind |
|---|---|
| The case, charge sheet, panel and protocol are fixed | Intentional, set by the course |
| Models are reached through OpenRouter | Intentional, set by the course |
| Models sometimes return malformed or failed responses | Real |
| 7 agents must be expensive to run | Misperceived: low-cost models exist, so we measure instead |
| A panel must reach a majority | Obsolete: carried over from courts that vote; this one does not |
