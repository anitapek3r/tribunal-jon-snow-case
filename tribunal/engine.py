"""Performs a run: the order of calls, the attempts and the status."""

import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Literal

from tribunal.answers import AdvocateAnswer, JudgeAnswer, Rejected, check_advocate, check_judge
from tribunal.case import PANEL, Agent, Case
from tribunal.client import CallFailed, ModelClient, Reply, Request, input_bytes
from tribunal.messages import AgentInput, advocate_input, judge_input, retry_messages
from tribunal.spending import SpendingGuard, SpendingRefused

MAX_ATTEMPTS = 3
MODELS_IN_MODE = {"single-model": 1, "multi-model": 7}

Status = Literal["COMPLETE", "INCOMPLETE"]


class ConfigurationError(Exception):
    """The mode or its assignment of models is wrong."""


@dataclass(frozen=True)
class RunSettings:
    run_id: str
    mode: str
    run_number: int
    started: datetime
    offline: bool
    code_version: str
    models: Mapping[str, str]


@dataclass(frozen=True)
class Attempt:
    agent: str
    number: int
    model: str
    answered_by: str | None
    input_tokens: int
    output_tokens: int
    cost: Decimal
    cost_is_estimate: bool
    seconds: float
    accepted: bool
    reason: str | None


@dataclass
class RunRecord:
    settings: RunSettings
    case: Case | None
    project_cap: Decimal
    spent_before: Decimal
    status: Status = "INCOMPLETE"
    reason: str | None = None
    attempts: list[Attempt] = field(default_factory=list)
    received: dict[str, tuple[str, ...]] = field(default_factory=dict)
    arguments: dict[str, AdvocateAnswer] = field(default_factory=dict)
    rulings: dict[str, JudgeAnswer] = field(default_factory=dict)

    @property
    def total_cost(self) -> Decimal:
        return sum((attempt.cost for attempt in self.attempts), Decimal(0))


def check_models(mode: str, models: Mapping[str, str]) -> None:
    if mode not in MODELS_IN_MODE:
        raise ConfigurationError(f"Unknown mode: {mode}.")
    if set(models) != {member.id for member in PANEL}:
        raise ConfigurationError("Each of the 7 agents needs exactly 1 model.")
    if len(set(models.values())) != MODELS_IN_MODE[mode]:
        raise ConfigurationError(f"{mode} needs {MODELS_IN_MODE[mode]} different model(s).")


def run_trial(
    case: Case, settings: RunSettings, client: ModelClient, guard: SpendingGuard
) -> RunRecord:
    check_models(settings.mode, settings.models)
    record = RunRecord(settings, case, guard.limits.project_cap, guard.spent_before)
    try:
        _hold_trial(case, record, client, guard)
    except SpendingRefused as refusal:
        record.reason = str(refusal)
    except Exception as error:
        # The record keeps all that was received and paid for, so both files can be written.
        record.reason = unexpected(error)
    return record


def unexpected(error: Exception) -> str:
    """Names only the kind of error, because its text could hold a key."""
    return f"The program met an unexpected error ({type(error).__name__})."


def _hold_trial(case: Case, record: RunRecord, client: ModelClient, guard: SpendingGuard) -> None:
    for agent in (a for a in case.agents if a.role == "advocate"):
        given = advocate_input(agent, case.charge_sheet, case.formats["advocate"])
        text = _ask(agent, given, record, client, guard)
        if text is None:
            record.reason = f"{agent.name} gave no accepted answer in {MAX_ATTEMPTS} attempts."
            return
        record.arguments[agent.id] = check_advocate(text)

    failed = []
    for agent in (a for a in case.agents if a.role == "judge"):
        given = judge_input(agent, case.charge_sheet, case.formats["judge"], record.arguments)
        text = _ask(agent, given, record, client, guard)
        if text is None:
            failed.append(agent.name)
        else:
            record.rulings[agent.id] = check_judge(text)
    if failed:
        names = " and ".join(failed)
        record.reason = f"{names} gave no accepted answer in {MAX_ATTEMPTS} attempts."
    else:
        record.status = "COMPLETE"


def _ask(
    agent: Agent, given: AgentInput, record: RunRecord, client: ModelClient, guard: SpendingGuard
) -> str | None:
    """Returns the first accepted answer, or None after the last failed attempt."""
    model = record.settings.models[agent.id]
    messages = given.messages
    for number in range(1, MAX_ATTEMPTS + 1):
        reserved = guard.reserve(model, input_bytes(messages))
        record.received[agent.id] = given.parts
        request = Request(agent.id, model, messages, guard.limits.max_output_tokens)
        reply: Reply | None = None
        started = time.monotonic()
        try:
            reply = client.send(request)
            problem = _problem(agent, model, reply)
        except CallFailed as failure:
            problem = str(failure)
        except Exception as error:
            problem = unexpected(error)
        seconds = round(time.monotonic() - started, 1)
        actual = reply.cost if reply else None
        record.attempts.append(
            Attempt(
                agent=agent.id,
                number=number,
                model=model,
                answered_by=reply.model if reply else None,
                input_tokens=reply.input_tokens if reply else 0,
                output_tokens=reply.output_tokens if reply else 0,
                cost=guard.settle(reserved, actual),
                cost_is_estimate=actual is None,
                seconds=seconds,
                accepted=problem is None,
                reason=problem,
            )
        )
        if reply and problem is None:
            return reply.text
        messages = retry_messages(given, reply.text if reply else "", problem or "")
    return None


def _problem(agent: Agent, model: str, reply: Reply) -> str | None:
    if reply.model != model:
        return "A different model answered than the one requested."
    try:
        if agent.role == "advocate":
            check_advocate(reply.text)
        else:
            check_judge(reply.text)
    except Rejected as rejection:
        return str(rejection)
    return None
