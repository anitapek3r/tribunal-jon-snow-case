"""The only door to a model. Sends 1 request and never retries on its own."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Protocol

from tribunal.messages import Message


@dataclass(frozen=True)
class Request:
    agent: str
    """For our own records. It is not part of what a model receives."""
    model: str
    messages: tuple[Message, ...]
    max_output_tokens: int


@dataclass(frozen=True)
class Reply:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost: Decimal | None


class CallFailed(Exception):
    """No answer arrived: an error or a timeout. Its cost is unknown."""


class ModelClient(Protocol):
    def send(self, request: Request) -> Reply: ...


class PreparedClient:
    """Offline mode: free answers from files, not produced by a model."""

    def __init__(self, answers: Mapping[str, str]) -> None:
        self._answers = answers

    @classmethod
    def from_folder(cls, folder: Path) -> "PreparedClient":
        files = sorted(folder.glob("*.json"))
        return cls({file.stem: file.read_text(encoding="utf-8") for file in files})

    def send(self, request: Request) -> Reply:
        if request.agent not in self._answers:
            raise CallFailed("There is no prepared answer for this agent.")
        return Reply(self._answers[request.agent], request.model, 0, 0, Decimal(0))


def input_bytes(messages: tuple[Message, ...]) -> int:
    return len(json.dumps(messages, ensure_ascii=False).encode())
