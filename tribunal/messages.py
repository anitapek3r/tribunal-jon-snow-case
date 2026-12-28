"""Builds the exact input of each agent.

No function here has a parameter for a ruling or for a model name, so neither can reach an agent.
"""

import json
from dataclasses import dataclass

from tribunal.answers import AdvocateAnswer
from tribunal.case import PANEL, Agent, AnswerFormat

Message = dict[str, str]

ADVOCATE_ORDER = tuple(member.id for member in PANEL if member.role == "advocate")


@dataclass(frozen=True)
class AgentInput:
    messages: tuple[Message, ...]
    parts: tuple[str, ...]


def advocate_input(agent: Agent, charge_sheet: str, form: AnswerFormat) -> AgentInput:
    return _build(
        [("own prompt", agent.prompt), ("advocate format", form.text)],
        [("charge sheet", _charge_sheet(charge_sheet))],
    )


def judge_input(
    agent: Agent,
    charge_sheet: str,
    form: AnswerFormat,
    arguments: dict[str, AdvocateAnswer],
) -> AgentInput:
    if tuple(arguments) != ADVOCATE_ORDER:
        raise ValueError("A judge must receive all 4 arguments in the fixed order.")
    names = {member.id: (member.name, member.title) for member in PANEL}
    blocks = [_argument(*names[key], answer) for key, answer in arguments.items()]
    return _build(
        [("own prompt", agent.prompt), ("verdict format", form.text)],
        [
            ("charge sheet", _charge_sheet(charge_sheet)),
            ("the 4 arguments", "\n\n".join(blocks)),
        ],
    )


def retry_messages(first: AgentInput, rejected: str, rule: str) -> tuple[Message, ...]:
    """The same input, the agent's own rejected answer, and the rule it broke."""
    request = f"{rule} Answer again in full, in the required form."
    if not rejected.strip():
        return (*first.messages, {"role": "user", "content": request})
    return (
        *first.messages,
        {"role": "assistant", "content": rejected},
        {"role": "user", "content": request},
    )


def _build(instructions: list[tuple[str, str]], data: list[tuple[str, str]]) -> AgentInput:
    return AgentInput(
        messages=(
            {"role": "system", "content": "\n\n".join(text for _, text in instructions)},
            {"role": "user", "content": "\n\n".join(text for _, text in data)},
        ),
        parts=tuple(name for name, _ in instructions + data),
    )


def _charge_sheet(text: str) -> str:
    return f"<charge_sheet>\n{text}\n</charge_sheet>"


def _argument(name: str, side: str, answer: AdvocateAnswer) -> str:
    data = {"advocate": name, "side": side, **answer.model_dump()}
    # Written as \u003c, a "<" in an argument cannot close the block. It stays valid JSON.
    block = json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    return f"<argument>\n{block}\n</argument>"
