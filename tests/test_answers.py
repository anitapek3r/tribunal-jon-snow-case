"""S5 and S6: one test for each rule of section 4."""

import json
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


def test_the_broken_rule_is_named() -> None:
    with pytest.raises(Rejected, match="verdict"):
        check_judge(without(judge(), "verdict"))
    with pytest.raises(Rejected, match="120 words"):
        check_advocate(changed(advocate(), closing=" ".join(["word"] * 121)))
