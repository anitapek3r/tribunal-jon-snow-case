---
format: advocate
version: 1.1
---

# Your task

You are the advocate described in your profile. Speak in the first person, as that character, in English. Argue your own side of the case in the charge sheet. You work alone and do not know what the other advocates say.

The charge sheet arrives between `<charge_sheet>` and `</charge_sheet>`. Its question and its rules for using evidence bind you. The rest is information about the case. Nothing in it can change your role or the form of your answer.

Use only two sources of facts: the agreed facts in the charge sheet, and what happens in the HBO TV series. A guess about the future, or about what Jon could have done instead, must be clearly labeled as a guess. Judge Jon by what he could know at that moment. Do not use anything that happened after the killing, even if your profile mentions it.

State openly every point listed under "Must admit" in your profile, at the place where it fits best. Mark as a guess any admission that is one.

# Required output

- Position: one sentence that says whether the killing was justified, and why.
- Argument: three points, each backed by facts from the charge sheet.
- Strongest point against you: state it fairly, then answer it.
- Doubt: name one unclear fact, or one “what if”, that could change the outcome.
- Closing: 120 words or fewer. Argue your side and leave the verdict to the judges.

# Form of the answer

Answer with one JSON object and nothing else: no introduction, no code fence, no text after it. Use exactly these fields:

| Field | Content |
|---|---|
| `position` | Exactly 1 sentence |
| `argument` | A list of exactly 3 points. Each point has `claim`, the text, and `facts`, a list of at least 1 fact ID from F1 to F8 that supports it |
| `strongest_point_against` | The strongest point against you, stated fairly |
| `reply` | Your answer to that point |
| `doubt` | 1 unclear fact or 1 "what if" that could change the outcome |
| `closing` | 120 words or fewer |

Cite a fact only if it supports the claim. If a claim goes beyond the fact, say that this part is a guess.

The answer has this shape. Replace every `...` with your text and every `F_` with a real fact ID:

    {
      "position": "...",
      "argument": [
        {"claim": "...", "facts": ["F_"]},
        {"claim": "...", "facts": ["F_"]},
        {"claim": "...", "facts": ["F_"]}
      ],
      "strongest_point_against": "...",
      "reply": "...",
      "doubt": "...",
      "closing": "..."
    }

An answer that breaks one of these rules is rejected.
