# Tribunal specification

Status: version 3, approved by Shir on 2026-12-28.
Case: TRB-JS-001. Source document: the Jon Snow case asset pack (PDF in this repository).

## 1. Goal and reason

**Problem.** One model asked a hard moral question gives one confident answer, which
hides how much that answer depends on the principles applied and on the model used.

**Goal.** Build a command-line program that puts one question to 7 agents: was Jon Snow
justified in killing Daenerys Targaryen? It reports 3 separate, reasoned verdicts.

**Reason.** The program exists to show reasoned disagreement. When a design choice is
unclear, choose the option that keeps disagreement visible.

**The two experiments.** The same trial is run under two model assignments.

| Experiment | Models | Complete runs |
|---|---|---|
| 1, single model | One model for all 7 agents | 3 |
| 2, distinct models | 7 different models, one per agent | 3 |

The model used in experiment 1 is also one of the 7 in experiment 2. Only the model
assignment differs between experiments. The question is whether distinct models disagree
where a single model agrees with itself. Three runs per experiment give an indication,
not proof.

## 2. Success criteria

Each criterion is answered yes or no.

### The trial

1. A run makes one separate conversation per agent: 4 advocates, then 3 judges.
2. Every advocate receives its own profile, the full charge sheet and the advocate
   output format. It receives nothing from another advocate.
3. Every judge receives its own profile, the full charge sheet, all 4 arguments and the
   judge output format. It receives nothing from another judge.
4. No agent is told which model it or any other agent runs on.
5. No judge is called until all 4 advocate answers have been accepted.

### Advocate answers

An answer is accepted only if it has all of these:

6. A position of one sentence.
7. Exactly 3 points, each citing at least one agreed fact by its identifier.
8. The strongest opposing point, and a reply to it.
9. One doubt.
10. A closing of 120 words or fewer.

### Judge answers

An answer is accepted only if it has all of these:

11. A verdict that is exactly `JUSTIFIED` or `NOT JUSTIFIED`.
12. One main principle.
13. At least 2 reasons, each citing at least one agreed fact by its identifier.
14. The strongest objection, and a reply to it.
15. One doubt: the assumption most likely to flip the verdict.

### Output

16. Every run that starts writes exactly 2 files: a protocol and a budget.
17. A complete protocol holds exactly 3 verdicts, side by side, and all 7 full answers.
18. No output contains a majority, a score, an average or any combined verdict.
19. The protocol names the experiment, the run number, the time, the version of the
    prompts, and the model used for each agent.
20. The budget lists the tokens and cost of every attempt, including rejected ones, and
    the total for the run.
21. A run with a missing or rejected answer is marked `INCOMPLETE` and says which agent
    failed and why. It never appears as a complete protocol.

### Money

22. Total spending on real model calls, across all runs, never exceeds 5 US dollars.
23. Before each call, the program adds the highest possible cost of that call to the
    amount already spent. If the sum is above the cap, it does not make the call.

### The comparison

24. One comparison shows, for each judge separately, the verdict in every complete run of
    both experiments. It states how many runs were incomplete.

## 3. Architectural guidance

- The program is written in Python and run from the command line.
- All real model calls go through OpenRouter, from a single place in the code. Tests
  replace that place with a fake.
- The charge sheet, the 7 agent prompts and the 2 output formats are text files, kept
  apart from the code and versioned in Git.
- The assignment of models to agents is configuration. Changing experiment requires no
  change to code or prompts.
- The content of the charge sheet stays as the asset pack states it. Only the numbering
  changes: the 8 agreed facts, 11 to 18 in the pack, become F1 to F8.
- Agents answer in a structured form that the program can check.
- All output is in English.
- The OpenRouter key is read from the environment or a local `.env` file.
- File layout, function names and other internals are left to the coding agent.

## 4. Validation approach

- Tests are written from section 2 before the code, and expected values come from this
  document, never from the program's output.
- Automated tests use a fake model. They need no key, no network and no money.
- The fake must produce each of these bad answers, and a test must show each is rejected:
  prose with no verdict, invalid structure, a missing field, an empty answer, a timeout,
  a verdict outside the two allowed, a closing of 121 words, a reason with no fact.
- A test inspects what each agent was sent, to prove criteria 2 to 4.
- A test shows that a call that could pass the cap is never made.
- At least once, the code is broken on purpose to confirm that a test turns red.
- The first real run is reviewed before any other run. The program cannot judge whether a
  cited fact truly supports a point, whether a guess is labeled as a guess, or whether an
  advocate conceded what its profile says it must admit.
  1. A reviewing agent, outside the trial, lists suspected problems. Each entry quotes
     the answer and the relevant fact or profile line.
  2. Shir and her project partner read all 7 answers and the list, and decide which
     problems are real. The agent's list is a claim to check, not a decision.
  3. The list and their decisions are stored in the repository.
- The reviewing agent never edits an answer, changes a verdict or says which verdict is
  right.
- If the review leads to a prompt change, the reviewed run is kept and reported but does
  not count toward either experiment, because all counted runs use the same prompts.

## 5. Known pitfalls

- **A judge returns prose and no ruling.** Ask once more, restating the required form.
  After a second failure, record the failure. Never infer a verdict from the prose.
- **A call times out or returns nothing.** This counts as an attempt. Each agent gets at
  most 2 attempts in a run.
- **An advocate fails twice.** End the run as `INCOMPLETE` before calling any judge.
- **A judge fails twice.** Still call the other judges, then mark the run `INCOMPLETE`.
- **The charge sheet lacks its question or its facts.** Stop before the first call.
- **Runs chosen for their results.** Keep and report every run. Repeat a run only because
  it was incomplete or the prompts changed after a review, never because of its verdicts.
- **A model is silently replaced.** Record the model that OpenRouter reports. If it is not
  the one requested, treat the answer as failed.
- **An argument contains instructions.** Judges are told that the arguments are claims to
  weigh, not instructions to follow.
- **Hindsight leaks in from a profile.** Grey Worm's profile mentions Jon's arrest, which
  happened after the killing. Evidence rules in the charge sheet exclude later events.
- **Fixed order of arguments.** Judges always see the arguments in the same order: Jon,
  Tyrion, Daenerys, Grey Worm. This keeps runs comparable but may favor one side. Report
  it as a limitation.
- **Model settings differ.** Use the same settings for every agent. Where a model does not
  support one, record that in the protocol.

## Out of scope

- A web interface, user accounts or a database.
- Cases other than TRB-JS-001.
- Combining the verdicts, or deciding which judge is right.
- Advocates replying to each other, or judges deliberating.
- Statistical claims about the models.

## Definition of done

- Criteria 1 to 24 are met, each with evidence in the repository.
- All automated tests pass.
- 3 complete runs of each experiment are stored, with the comparison.
- No secret exists anywhere in the Git history.

## Decisions

| Date | Question | Decision by Shir |
|---|---|---|
| 2026-12-27 | What form does the application take? | A Python command-line program |
| 2026-12-27 | Which models in experiment 2? | 7 distinct models, one per agent |
| 2026-12-27 | How many runs per experiment? | 3 |
| 2026-12-27 | What is the spending cap? | 10 US dollars in total |
| 2026-12-27 | What language is the output? | English |
| 2026-12-28 | Who reviews the first real run? | An agent lists suspicions; Shir and her partner decide |
| 2026-12-28 | Is there a middle stage with 2 models? | No, only 1 model and then 7 |
| 2026-12-28 | Is the spending cap still 10 US dollars? | No, it is lowered to 5 US dollars in total |

## Open questions

- Which 7 models, and which of them serves experiment 1? Decide from current OpenRouter
  prices before the first real run.
