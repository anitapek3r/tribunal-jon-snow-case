"""S12, and the way unknown costs are counted."""

from decimal import Decimal

import pytest

from tests.helpers import ScriptedClient, good, guard, reply, run, timeout
from tribunal.spending import SpendingRefused


def test_the_highest_possible_cost_counts_input_bytes_and_maximum_output() -> None:
    # 1 dollar per million tokens: 4,000 bytes and 1,000 output tokens are 0.005 dollars.
    assert guard().reserve("vendor/model-x", input_bytes=4000) == Decimal("0.005")


def test_s12_a_call_that_reaches_a_limit_exactly_is_allowed_and_1_more_byte_is_not() -> None:
    assert guard(run_limit="0.005").reserve("vendor/model-x", 4000)
    with pytest.raises(SpendingRefused, match="run"):
        guard(run_limit="0.005").reserve("vendor/model-x", 4001)
    assert guard(cap="1", spent="0.995").reserve("vendor/model-x", 4000)
    with pytest.raises(SpendingRefused, match="project"):
        guard(cap="1", spent="0.995").reserve("vendor/model-x", 4001)


def test_s12_calls_in_progress_count() -> None:
    spending = guard(run_limit="0.009")
    spending.reserve("vendor/model-x", 4000)
    with pytest.raises(SpendingRefused):
        spending.reserve("vendor/model-x", 4000)


def test_s12_a_model_without_a_price_is_refused() -> None:
    with pytest.raises(SpendingRefused, match="price"):
        guard().reserve("vendor/unknown", 1)


def test_s12_no_call_is_made_when_the_cap_is_already_used() -> None:
    client = ScriptedClient()
    record = run(client, spending=guard(spent="5"))
    assert client.requests == []
    assert record.status == "INCOMPLETE"
    assert "project" in str(record.reason)


def test_s12_a_run_stops_in_the_middle_before_it_passes_its_limit() -> None:
    client = ScriptedClient({"jon-snow": [reply(good("jon-snow"), cost="0.09")]})
    record = run(client, spending=guard(run_limit="0.1"))
    assert client.called() == ["jon-snow"]
    assert record.status == "INCOMPLETE"
    assert record.total_cost <= Decimal("0.1")


def test_an_unknown_cost_is_the_highest_possible_cost_and_is_marked() -> None:
    record = run(ScriptedClient({"jon-snow": [timeout()]}))
    first, second = record.attempts[:2]
    assert first.cost_is_estimate and first.cost > Decimal("0.001")
    assert not second.cost_is_estimate and second.cost == Decimal("0.01")
