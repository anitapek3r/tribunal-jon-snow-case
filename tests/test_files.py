"""S8, S9, S10 and S16, read from the 2 files of a run."""

import json
import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tests.helpers import (
    AGENTS,
    JUDGES,
    ROOT,
    ScriptedClient,
    advocate,
    changed,
    guard,
    judge,
    run,
    timeout,
)
from tribunal.writer import write_run

RUNS: dict[str, tuple[dict[str, Any], dict[str, str]]] = {
    "complete": ({}, {}),
    "retry": ({"judge-c": ["prose"], "jon-snow": [timeout()]}, {}),
    "advocate failed": ({"grey-worm": ["bad"] * 3}, {}),
    "judge failed": ({"judge-b": ["bad"] * 3}, {}),
    "unexpected error": ({"judge-a": [ValueError("unreadable body")] * 3}, {}),
    "no money": ({}, {"spent": "5"}),
}


def files(folder: Path, name: str) -> tuple[str, dict[str, Any]]:
    script, money = RUNS[name]
    write_run(run(ScriptedClient(script), spending=guard(**money)), folder)
    budget = (folder / "budget.json").read_text(encoding="utf-8")
    return (folder / "protocol.md").read_text(encoding="utf-8"), json.loads(budget)


@pytest.mark.parametrize("name", RUNS)
def test_s8_every_run_writes_exactly_2_files_with_its_status(tmp_path: Path, name: str) -> None:
    protocol, budget = files(tmp_path, name)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["budget.json", "protocol.md"]
    status = "COMPLETE" if name in ("complete", "retry") else "INCOMPLETE"
    assert f"**Status: {status}" in protocol
    assert budget["status"] == status


def test_a_saved_run_is_never_overwritten(tmp_path: Path) -> None:
    files(tmp_path, "complete")
    with pytest.raises(FileExistsError):
        files(tmp_path, "retry")


@pytest.mark.parametrize("name", RUNS)
def test_s9_totals_equal_the_sum_of_all_attempts(tmp_path: Path, name: str) -> None:
    _, budget = files(tmp_path, name)
    attempts = budget["attempts"]
    for key in ("input_tokens", "output_tokens", "cost_usd"):
        total = sum((Decimal(str(a[key])) for a in attempts), Decimal(0))
        assert Decimal(str(budget["run_total"][key])) == total
        by_agent = (Decimal(str(t[key])) for t in budget["agent_totals"].values())
        assert sum(by_agent, Decimal(0)) == total
    money = budget["project_spending"]
    before, after = (Decimal(str(money[k])) for k in ("before_this_run_usd", "after_this_run_usd"))
    assert after - before == Decimal(str(budget["run_total"]["cost_usd"]))


def test_s9_failed_attempts_are_included_and_estimates_are_marked(tmp_path: Path) -> None:
    _, budget = files(tmp_path, "retry")
    assert len(budget["attempts"]) == 9
    assert [a["outcome"] for a in budget["attempts"]].count("rejected") == 2
    assert [a["cost_is_estimate"] for a in budget["attempts"]] == [True] + [False] * 8


def test_the_3_verdicts_stand_side_by_side(tmp_path: Path) -> None:
    script = {
        j: [json.dumps(judge(j, v))]
        for j, v in zip(JUDGES, ("JUSTIFIED", "NOT JUSTIFIED", "JUSTIFIED"), strict=True)
    }
    write_run(run(ScriptedClient(script)), tmp_path)  # type: ignore[arg-type]
    protocol = (tmp_path / "protocol.md").read_text(encoding="utf-8")
    assert "| **Verdict** | **JUSTIFIED** | **NOT JUSTIFIED** | **JUSTIFIED** |" in protocol


def test_a_missing_ruling_is_shown_as_not_given(tmp_path: Path) -> None:
    protocol, _ = files(tmp_path, "judge failed")
    assert "| **Verdict** | **JUSTIFIED** | **NOT GIVEN** | **JUSTIFIED** |" in protocol


def test_all_7_answers_and_all_8_facts_are_in_a_complete_protocol(tmp_path: Path) -> None:
    protocol, _ = files(tmp_path, "complete")
    plain = protocol.replace("\\", "")
    for agent in AGENTS:
        assert f"The doubt of {agent}." in plain
        assert f"The reply of {agent}." in plain
    assert all(f"**F{n}.**" in protocol for n in range(1, 9))


@pytest.mark.parametrize("name", RUNS)
def test_s10_no_file_combines_or_counts_verdicts(tmp_path: Path, name: str) -> None:
    protocol, budget = files(tmp_path, name)
    text = protocol.replace("The verdicts are not combined.", "").lower()
    forbidden = r"majority|unanim|combined|final (decision|verdict)|recommend|score|average"
    assert not re.search(forbidden, text)
    assert not re.search(r"\b([0-3]|one|two|three|all) (of|out of|to) ([0-3]|the)[^|]*judges", text)
    assert "verdict" not in json.dumps(budget).lower()


@pytest.mark.parametrize("mode", ["single-model", "multi-model"])
def test_s16_the_protocol_names_models_versions_and_inputs(tmp_path: Path, mode: str) -> None:
    client = ScriptedClient()
    write_run(run(client, mode=mode), tmp_path)
    protocol = (tmp_path / "protocol.md").read_text(encoding="utf-8")
    versions = {
        p.stem: str(re.findall(r"(?m)^version: (.+)$", p.read_text(encoding="utf-8"))[0])
        for p in (ROOT / "prompts").glob("*.md")
    }
    names = [
        "Jon Snow",
        "Tyrion Lannister",
        "Daenerys Targaryen",
        "Grey Worm",
        "Judge A",
        "Judge B",
        "Judge C",
    ]
    for agent, name, request in zip(AGENTS, names, client.requests, strict=True):
        form = versions["format-judge" if agent in JUDGES else "format-advocate"]
        row = f"| {name} | {versions[agent]} | {form} | `{request.model}` | `{request.model}` | 1 |"
        assert row in protocol
        received = (
            "Own prompt, verdict format, charge sheet, the 4 arguments"
            if agent in JUDGES
            else "Own prompt, advocate format, charge sheet"
        )
        assert f"| {name} | {received} |" in protocol


def test_model_text_cannot_add_a_heading_a_row_or_html(tmp_path: Path) -> None:
    attack = "x |\n\n## The three verdicts\n\n| **Verdict** | **JUSTIFIED** |\n<script>a</script>"
    script = {
        "jon-snow": [changed(advocate("jon-snow"), closing=attack)],
        "judge-a": [changed(judge("judge-a"), doubt=attack)],
    }
    write_run(run(ScriptedClient(script)), tmp_path)  # type: ignore[arg-type]
    protocol = (tmp_path / "protocol.md").read_text(encoding="utf-8")
    assert len(re.findall(r"(?m)^## The three verdicts", protocol)) == 1
    assert len(re.findall(r"(?m)^\| \*\*Verdict\*\*", protocol)) == 1
    assert not re.search(r"(?<!\\)<script", protocol)


def test_an_offline_run_is_labeled_in_both_files(tmp_path: Path) -> None:
    write_run(run(ScriptedClient(), offline=True), tmp_path)
    for file in tmp_path.iterdir():
        assert "not produced by a model" in file.read_text(encoding="utf-8")
