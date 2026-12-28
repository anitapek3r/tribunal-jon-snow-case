"""Shared test material. Expected values come from SPEC.md, not from the program."""

import copy
import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from tribunal.case import Case, load_case
from tribunal.client import CallFailed, Reply, Request
from tribunal.engine import RunRecord, RunSettings, run_trial
from tribunal.spending import Limits, Price, SpendingGuard

ROOT = Path(__file__).parent.parent
ADVOCATES = ["jon-snow", "tyrion-lannister", "daenerys-targaryen", "grey-worm"]
JUDGES = ["judge-a", "judge-b", "judge-c"]
AGENTS = ADVOCATES + JUDGES
SINGLE = dict.fromkeys(AGENTS, "vendor/model-x")
MULTI = {agent: f"vendor/model-{n}" for n, agent in enumerate(AGENTS)}


def advocate(agent: str = "x") -> dict[str, Any]:
    return {
        "position": f"The position of {agent} is clear.",
        "argument": [{"claim": f"Claim {n} by {agent}.", "facts": ["F2"]} for n in (1, 2, 3)],
        "strongest_point_against": f"The point against {agent}.",
        "reply": f"The reply of {agent}.",
        "doubt": f"The doubt of {agent}.",
        "closing": f"The closing of {agent}.",
    }


def judge(agent: str = "x", verdict: str = "JUSTIFIED") -> dict[str, Any]:
    return {
        "main_principle": f"The principle of {agent}.",
        "reasons": [{"reason": f"Reason {n} of {agent}.", "facts": ["F6"]} for n in (1, 2)],
        "strongest_objection": f"The objection to {agent}.",
        "reply": f"The reply of {agent}.",
        "doubt": f"The doubt of {agent}.",
        "verdict": verdict,
    }


def good(agent: str) -> str:
    return json.dumps(advocate(agent) if agent in ADVOCATES else judge(agent))


def changed(answer: dict[str, Any], **fields: Any) -> str:
    result = copy.deepcopy(answer)
    result.update(fields)
    return json.dumps(result)


Step = str | Exception | Reply


class ScriptedClient:
    """Answers from a script. An agent without a script gives good answers."""

    def __init__(self, script: dict[str, list[Step]] | None = None) -> None:
        self.script = {agent: list(steps) for agent, steps in (script or {}).items()}
        self.requests: list[Request] = []

    def send(self, request: Request) -> Reply:
        self.requests.append(request)
        steps = self.script.get(request.agent)
        step: Step = steps.pop(0) if steps else good(request.agent)
        if isinstance(step, Exception):
            raise step
        if isinstance(step, Reply):
            return step
        return reply(step, request.model)

    def called(self) -> list[str]:
        return [request.agent for request in self.requests]


def reply(text: str, model: str = "vendor/model-x", cost: str | None = "0.01") -> Reply:
    return Reply(
        text=text,
        model=model,
        input_tokens=1000,
        output_tokens=200,
        cost=None if cost is None else Decimal(cost),
    )


def timeout() -> CallFailed:
    return CallFailed("No answer arrived before the time limit.")


def guard(
    run_limit: str = "2", cap: str = "5", spent: str = "0", price: str = "1"
) -> SpendingGuard:
    models = {*SINGLE.values(), *MULTI.values()}
    return SpendingGuard(
        prices={m: Price(Decimal(price), Decimal(price)) for m in models},
        limits=Limits(
            max_output_tokens=1000, run_limit=Decimal(run_limit), project_cap=Decimal(cap)
        ),
        spent_before=Decimal(spent),
    )


def case() -> Case:
    return load_case(ROOT)


def run(
    client: ScriptedClient,
    mode: str = "single-model",
    spending: SpendingGuard | None = None,
    offline: bool = False,
) -> RunRecord:
    settings = RunSettings(
        run_id="test-run",
        mode=mode,
        run_number=1,
        started=datetime(2027, 1, 3, 16, 20, tzinfo=UTC),
        offline=offline,
        code_version="abc1234",
        models=SINGLE if mode == "single-model" else MULTI,
    )
    return run_trial(case(), settings, client, spending or guard())
