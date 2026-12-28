"""Checks an answer against every rule of SPEC.md section 4. Never repairs an answer."""

import json
import re
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, ValidationError

MAX_CLOSING_WORDS = 120

# A full stop after one of these does not end a sentence.
ABBREVIATIONS = {"mr", "mrs", "ms", "dr", "st", "vs", "i.e", "e.g", "cf"}


class Rejected(Exception):
    """The answer breaks a rule. The message names the rule and is sent with the retry."""


def _not_blank(text: str) -> str:
    if not text.strip():
        raise ValueError("must not be empty")
    return text


def _one_sentence(answer: str) -> str:
    text = answer.strip()
    for mark in re.finditer(r"(?<![.!?…])([.!?…]+)([\"'”’)\]]*)\s", text):
        if _ends_sentence(text, mark):
            raise ValueError("must be exactly 1 sentence")
    return answer


def _ends_sentence(text: str, mark: re.Match[str]) -> bool:
    """Says whether a mark in the middle of a text ends a sentence there."""
    following = re.compile(r"\w").search(text, mark.end())
    goes_on = following is not None and following[0].islower()
    if mark[1] != ".":
        return not goes_on
    word = re.split(r"[^\w.]", text[max(0, mark.start() - 8) : mark.start()])[-1]
    before = word.lower()
    if before in ABBREVIATIONS:
        return False
    # An initial, as in "J. Snow". "I" is also a word, so it counts only if the text goes on.
    if re.fullmatch(r"(?:[A-Z]\.)*[A-Z]", word) and (word != "I" or goes_on):
        return False
    return not (goes_on and (mark[2] != "" or before == "etc"))


def _short_closing(text: str) -> str:
    # A dash between words does not join them into 1 word.
    count = sum(1 for part in re.split(r"[\s—–]+", text) if re.search(r"\w", part))
    if count > MAX_CLOSING_WORDS:
        raise ValueError(f"must have {MAX_CLOSING_WORDS} words or fewer, but has {count}")
    return text


Text = Annotated[str, AfterValidator(_not_blank)]
Facts = Annotated[
    list[Literal["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8"]], Field(min_length=1)
]


class _Answer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Point(_Answer):
    claim: Text
    facts: Facts


class Reason(_Answer):
    reason: Text
    facts: Facts


class AdvocateAnswer(_Answer):
    position: Annotated[Text, AfterValidator(_one_sentence)]
    argument: Annotated[list[Point], Field(min_length=3, max_length=3)]
    strongest_point_against: Text
    reply: Text
    doubt: Text
    closing: Annotated[Text, AfterValidator(_short_closing)]


class JudgeAnswer(_Answer):
    main_principle: Text
    reasons: Annotated[list[Reason], Field(min_length=2)]
    strongest_objection: Text
    reply: Text
    doubt: Text
    verdict: Literal["JUSTIFIED", "NOT JUSTIFIED"]


def check_advocate(text: str) -> AdvocateAnswer:
    return _check(AdvocateAnswer, text)


def check_judge(text: str) -> JudgeAnswer:
    return _check(JudgeAnswer, text)


def _check[T: _Answer](model: type[T], text: str) -> T:
    if not text.strip():
        raise Rejected("The answer was empty.")
    try:
        data = json.loads(text, object_pairs_hook=_no_repeated_fields)
    except (json.JSONDecodeError, RecursionError) as error:
        raise Rejected(
            "The answer was not 1 JSON object with nothing before or after it."
        ) from error
    if not isinstance(data, dict):
        raise Rejected("The answer was not a JSON object.")
    try:
        return model.model_validate(data)
    except ValidationError as error:
        raise Rejected(_explain(error)) from error


def _no_repeated_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    names = [name for name, _ in pairs]
    repeated = sorted({name for name in names if names.count(name) > 1})
    if repeated:
        raise Rejected(f"The answer repeats the field {', '.join(repeated)}.")
    return dict(pairs)


def _explain(error: ValidationError) -> str:
    rules = []
    for problem in error.errors(include_url=False, include_input=False):
        place = ".".join(
            str(part + 1 if isinstance(part, int) else part) for part in problem["loc"]
        )
        rules.append(f"{place}: {problem['msg'].removeprefix('Value error, ')}")
    return "Broken rules: " + "; ".join(rules) + "."
