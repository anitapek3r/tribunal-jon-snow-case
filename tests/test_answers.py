"""S5 and S6: one test for each rule of section 4."""

import contextlib
import json
import time
from typing import Any

import pytest

from tests.helpers import advocate, changed, judge
from tribunal.answers import Rejected, check_advocate, check_judge

FACT = ["F1"]


def without(answer: dict[str, Any], field: str) -> str:
    return json.dumps({key: value for key, value in answer.items() if key != field})


def test_good_answers_are_accepted() -> None:
    assert check_advocate(json.dumps(advocate())).position
    assert check_judge(json.dumps(judge(verdict="NOT JUSTIFIED"))).verdict == "NOT JUSTIFIED"


BAD_ADVOCATE = {
    "prose": "Jon was right, and I will say why.",
    "empty": "",
    "text around the object": "Here it is: " + json.dumps(advocate()),
    "code fence": "```json\n" + json.dumps(advocate()) + "\n```",
    "a list": json.dumps([advocate()]),
    "position of 2 sentences": changed(advocate(), position="It was right. He had to."),
    "2 points": changed(advocate(), argument=advocate()["argument"][:2]),
    "4 points": changed(advocate(), argument=[{"claim": "A claim.", "facts": FACT}] * 4),
    "point without a fact": changed(
        advocate(), argument=[*advocate()["argument"][:2], {"claim": "A claim.", "facts": []}]
    ),
    "unknown fact": changed(advocate(), argument=[{"claim": "A claim.", "facts": ["F9"]}] * 3),
    "blank claim": changed(advocate(), argument=[{"claim": " ", "facts": FACT}] * 3),
    "closing of 121 words": changed(advocate(), closing=" ".join(["word"] * 121)),
    "unexpected field": changed(advocate(), verdict="JUSTIFIED"),
    **{f"no {field}": without(advocate(), field) for field in advocate()},
    **{
        f"blank {field}": changed(advocate(), **{field: "  "})
        for field in ("position", "strongest_point_against", "reply", "doubt", "closing")
    },
}

BAD_JUDGE = {
    "prose without a verdict": "The city had surrendered. It is hard to say who was right.",
    "prose that hints at a verdict": "For these reasons the killing was JUSTIFIED.",
    "third verdict": json.dumps(judge(verdict="PARTLY JUSTIFIED")),
    "verdict with extra text": json.dumps(judge(verdict="NOT JUSTIFIED.")),
    "verdict in lower case": json.dumps(judge(verdict="justified")),
    "2 verdicts": json.dumps(judge())[:-1] + ', "verdict": "NOT JUSTIFIED"}',
    "1 reason": changed(judge(), reasons=judge()["reasons"][:1]),
    "reason without a fact": changed(
        judge(), reasons=[judge()["reasons"][0], {"reason": "In the series.", "facts": []}]
    ),
    "blank reason": changed(judge(), reasons=[{"reason": "", "facts": FACT}] * 2),
    **{f"no {field}": without(judge(), field) for field in judge()},
    **{
        f"blank {field}": changed(judge(), **{field: ""})
        for field in ("main_principle", "strongest_objection", "reply", "doubt", "verdict")
    },
}


@pytest.mark.parametrize("text", BAD_ADVOCATE.values(), ids=BAD_ADVOCATE.keys())
def test_s5_bad_advocate_answer_is_rejected_with_a_reason(text: str) -> None:
    with pytest.raises(Rejected) as error:
        check_advocate(text)
    assert str(error.value)


@pytest.mark.parametrize("text", BAD_JUDGE.values(), ids=BAD_JUDGE.keys())
def test_s5_s6_bad_judge_answer_is_rejected_with_a_reason(text: str) -> None:
    with pytest.raises(Rejected) as error:
        check_judge(text)
    assert str(error.value)


def test_limits_are_not_stricter_than_the_specification() -> None:
    check_advocate(changed(advocate(), closing=" ".join(["word"] * 120)))
    check_judge(changed(judge(), reasons=[{"reason": "A reason.", "facts": ["F1", "F8"]}] * 5))


@pytest.mark.parametrize(
    "position",
    [
        "The killing, as St. Crispin might say, was justified.",
        "Jon, i.e. Aegon Targaryen, was justified.",
        "He was right… and it cost him everything.",
        "He was right... and it cost him everything.",
        'He asked "Will you stop?" and she refused, so it was justified.',
        "Her promise “I will free them all.” was a threat, so it was justified.",
        "He feared fire, war, etc. and so it was justified.",
        "J. Snow was right.",
        "It was right, as D. B. Weiss and D.B. Weiss would say.",
        "King Robert I. was dead, so it was justified.",
    ],
)
def test_1_sentence_may_hold_a_mark_that_does_not_end_it(position: str) -> None:
    assert check_advocate(changed(advocate(), position=position)).position == position


@pytest.mark.parametrize(
    "position",
    [
        "It was right. He had to.",
        "it was right. he had to.",
        "Was it right? It was.",
        "It was right! He had to.",
        "It was right… He had to.",
        "She said “I will free them all.” He had to act.",
        "It was right.\n\nHe had to.",
        "He feared fire, war, etc. He had to act.",
        "It was I. He knew.",
    ],
)
def test_s5_a_position_of_2_sentences_is_rejected(position: str) -> None:
    with pytest.raises(Rejected, match="1 sentence"):
        check_advocate(changed(advocate(), position=position))


@pytest.mark.parametrize("piece", ["a", "a.", ".", ".'", "a. ", "? "])
def test_a_very_long_position_is_checked_quickly(piece: str) -> None:
    started = time.monotonic()
    with contextlib.suppress(Rejected):
        check_advocate(changed(advocate(), position=piece * 16_000))
    assert time.monotonic() - started < 1


def test_the_broken_rule_is_named() -> None:
    with pytest.raises(Rejected, match="verdict"):
        check_judge(without(judge(), "verdict"))
    with pytest.raises(Rejected, match="120 words"):
        check_advocate(changed(advocate(), closing=" ".join(["word"] * 121)))
