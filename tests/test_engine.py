"""S1, S7 and S11."""

import pytest

from tests.helpers import (
    ADVOCATES,
    AGENTS,
    JUDGES,
    MULTI,
    SINGLE,
    ScriptedClient,
    good,
    reply,
    run,
    timeout,
)
from tribunal.engine import ConfigurationError, RunSettings, check_models


@pytest.mark.parametrize("mode", ["single-model", "multi-model"])
def test_s1_a_complete_run_has_4_arguments_and_3_rulings(mode: str) -> None:
    client = ScriptedClient()
    record = run(client, mode=mode)
    assert record.status == "COMPLETE"
    assert client.called() == AGENTS
    assert list(record.arguments) == ADVOCATES
    assert list(record.rulings) == JUDGES


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "prose",
        timeout(),
        ValueError("unreadable body"),
        reply(good("jon-snow"), model="vendor/other"),
    ],
)
def test_s7_a_failed_attempt_is_retried_on_the_same_model(bad: object) -> None:
    client = ScriptedClient({"jon-snow": [bad, bad]})  # type: ignore[list-item]
    record = run(client)
    assert record.status == "COMPLETE"
    assert client.called()[:4] == ["jon-snow"] * 3 + ["tyrion-lannister"]
    assert {request.model for request in client.requests} == {"vendor/model-x"}
    assert [a.accepted for a in record.attempts[:3]] == [False, False, True]
    assert all(a.reason for a in record.attempts[:2])


def test_s7_an_advocate_that_fails_3_times_ends_the_run_before_the_judges() -> None:
    client = ScriptedClient({"daenerys-targaryen": ["bad"] * 9})
    record = run(client)
    assert record.status == "INCOMPLETE"
    assert client.called().count("daenerys-targaryen") == 3
    assert not set(client.called()) & set(JUDGES)
    assert record.rulings == {}
    assert "Daenerys Targaryen" in str(record.reason)


def test_s7_a_judge_that_fails_3_times_does_not_stop_the_other_judges() -> None:
    client = ScriptedClient({"judge-a": ["bad"] * 9})
    record = run(client)
    assert record.status == "INCOMPLETE"
    assert client.called().count("judge-a") == 3
    assert list(record.rulings) == ["judge-b", "judge-c"]
    assert "Judge A" in str(record.reason)


def test_an_unexpected_error_is_recorded_without_its_text_and_costs_the_highest() -> None:
    record = run(ScriptedClient({"jon-snow": [ValueError("Authorization: Bearer secret")]}))
    first = record.attempts[0]
    assert not first.accepted and first.cost_is_estimate and first.cost > 0
    assert "ValueError" in str(first.reason)
    assert "secret" not in str(first.reason)


def test_s7_an_error_outside_a_call_ends_the_run_and_keeps_what_was_received(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken(*_: object) -> None:
        raise RuntimeError("Authorization: Bearer secret")

    monkeypatch.setattr("tribunal.engine.judge_input", broken)
    record = run(ScriptedClient())
    assert record.status == "INCOMPLETE"
    assert list(record.arguments) == ADVOCATES
    assert len(record.attempts) == 4 and record.total_cost > 0
    assert "RuntimeError" in str(record.reason)
    assert "secret" not in str(record.reason)


def test_s11_the_modes_use_1_model_and_7_models() -> None:
    single, multi = ScriptedClient(), ScriptedClient()
    run(single, mode="single-model")
    run(multi, mode="multi-model")
    assert len({request.model for request in single.requests}) == 1
    assert len({request.model for request in multi.requests}) == 7


@pytest.mark.parametrize(
    ("mode", "models"),
    [
        ("single-model", MULTI),
        ("multi-model", SINGLE),
        ("multi-model", {**MULTI, "judge-c": MULTI["judge-a"]}),
        ("single-model", {k: v for k, v in SINGLE.items() if k != "judge-c"}),
        ("some-other-mode", SINGLE),
    ],
)
def test_s11_a_wrong_assignment_of_models_is_refused(mode: str, models: dict[str, str]) -> None:
    with pytest.raises(ConfigurationError):
        check_models(mode, models)


def test_settings_cannot_be_changed_during_a_run() -> None:
    assert RunSettings.__dataclass_params__.frozen  # type: ignore[attr-defined]
