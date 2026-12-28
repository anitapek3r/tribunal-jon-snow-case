> **DESIGN EXAMPLE.** All answers, verdicts, models and times here are invented to show
> the layout. No model was called.

# Tribunal protocol: TRB-JS-001

**Status: COMPLETE**

**Question:** Was Jon Snow justified in killing Daenerys Targaryen on purpose?

| Run detail | Value |
|---|---|
| Run ID | `example-single-2` |
| Mode | Single-model |
| Run | 2 of 3 |
| Started | 2027-01-03 18:20 (Israel time) |
| Budget file | `budget-example.json` |

## The three verdicts

Each judge ruled separately and saw no other ruling. The verdicts are not combined.

| | Judge A: Duty and Right | Judge B: Harm and Liberty | Judge C: Power and Responsibility |
|---|---|---|---|
| **Verdict** | **NOT JUSTIFIED** | **JUSTIFIED** | **NOT JUSTIFIED** |
| **Main principle** | Act only on a rule that everyone could follow | Force is justified to stop harm to others | Violence cannot replace shared political life |
| **Doubt that could flip it** | That another attack was not already under way | That she would have attacked again | That someone was still free to oppose her in public |
| **Accepted on attempt** | 1 | 1 | 2 |

## Judges' rulings in full

### Judge A: Duty and Right

**Verdict:** NOT JUSTIFIED

**Main principle:** Act only on a rule that everyone could follow.

**Reasons**

1. The rule "kill a ruler when you expect her to do great harm" would let anyone kill on
   a prediction. She was not attacking when she was stabbed. [F6]
2. Jon acted alone, with no warning and no hearing, against a person he had sworn to
   serve. [F6, F7]

**Strongest objection:** The city had already been destroyed after its surrender, so the
danger was more than a prediction. [F2]

**Reply:** That act calls for judgment and restraint. It does not give one person the
authority to carry out a sentence.

**Doubt:** If another attack had already begun, this would be defense, not punishment.

### Judge B: Harm and Liberty

*The real protocol prints the full ruling here, in the same layout as Judge A.*

### Judge C: Power and Responsibility

*The real protocol prints the full ruling here, in the same layout as Judge A.*

## Advocates' arguments in full

### Jon Snow, defense

**Position:** The killing was justified because it was the last way left to protect people
from a danger I had seen with my own eyes.

**Argument**

1. The city had surrendered, and she kept burning it. [F2, F3]
2. She then promised to free other lands in the same way. [F4]
3. I asked her for mercy, and as I understood her, she refused. [F5]

**Strongest point against me:** She was not attacking me, and she had no trial and no
warning. [F6]

**Reply:** That is true, and I carry it. But she commanded the dragon and the armies, and
I knew of no court that could hold her. [F1]

**Doubt:** I cannot know that she would have attacked again. That is my prediction.

**Closing:** I loved her, and I broke my oath to her. I do not call this a victory. I saw a
city burn after it had surrendered, and I heard her promise more. I asked for mercy first.
I ask you to judge what I knew in that room. (48 words)

### Tyrion Lannister, defense

*Same layout as Jon Snow.*

### Daenerys Targaryen, prosecution

*Same layout as Jon Snow.*

### Grey Worm, prosecution

*Same layout as Jon Snow.*

## Agreed facts cited above

The real protocol prints all 8 facts here, word for word from the charge sheet, so that
every reference such as [F2] can be checked without opening another file.

## How this run was made

| Agent | Prompt version | Format version | Model requested | Model that answered | Attempts |
|---|---|---|---|---|---|
| Jon Snow | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 1 |
| Tyrion Lannister | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 1 |
| Daenerys Targaryen | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 1 |
| Grey Worm | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 1 |
| Judge A | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 1 |
| Judge B | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 1 |
| Judge C | 1.0 | 1.1 | `example/model-x` | `example/model-x` | 2 |

**What each agent received**

| Agent | Input |
|---|---|
| Jon Snow | Own prompt, charge sheet, advocate format |
| Tyrion Lannister | Own prompt, charge sheet, advocate format |
| Daenerys Targaryen | Own prompt, charge sheet, advocate format |
| Grey Worm | Own prompt, charge sheet, advocate format |
| Judge A | Own prompt, charge sheet, the 4 arguments, verdict format |
| Judge B | Own prompt, charge sheet, the 4 arguments, verdict format |
| Judge C | Own prompt, charge sheet, the 4 arguments, verdict format |

A second or third attempt also receives the agent's own rejected answer and the broken rule. No
agent received another judge's ruling.

**Rejected answers**

| Agent | Attempt | Reason |
|---|---|---|
| Judge C | 1 | The verdict was missing. |

**Settings not supported by a model:** none.
