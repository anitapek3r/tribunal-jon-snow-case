"""Writes the 2 files of a run. Shows the verdicts side by side and never combines them."""

import json
import re
from decimal import Decimal
from pathlib import Path
from typing import Any

from tribunal.answers import AdvocateAnswer, JudgeAnswer
from tribunal.case import PANEL
from tribunal.engine import MODELS_IN_MODE, Attempt, RunRecord

OFFLINE_NOTE = "Offline run. The answers were prepared in advance and not produced by a model."
ADVOCATES = [member for member in PANEL if member.role == "advocate"]
JUDGES = [member for member in PANEL if member.role == "judge"]


def write_run(record: RunRecord, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    texts = {
        "protocol.md": protocol(record),
        "budget.json": json.dumps(budget(record), indent=2, ensure_ascii=False) + "\n",
    }
    for name, text in texts.items():
        with (folder / name).open("x", encoding="utf-8", newline="\n") as file:
            file.write(text)


def protocol(record: RunRecord) -> str:
    blocks = [
        f"> **{OFFLINE_NOTE}**" if record.settings.offline else "",
        "# Tribunal protocol: TRB-JS-001",
        _status(record),
        f"**Question:** {record.case.question}" if record.case else "",
        _details(record),
        _verdicts(record),
        _rulings(record),
        _arguments(record),
        _facts(record),
        _how_it_was_made(record),
    ]
    return "\n\n".join(block for block in blocks if block) + "\n"


def _status(record: RunRecord) -> str:
    if record.status == "COMPLETE":
        return "**Status: COMPLETE**"
    return (
        "**Status: INCOMPLETE. This run does not count as one of the 3 complete runs.**\n\n"
        f"**What failed:** {_safe(record.reason or 'Unknown.')}"
    )


def _details(record: RunRecord) -> str:
    settings = record.settings
    rows = [
        ["Run ID", f"`{settings.run_id}`"],
        ["Mode", settings.mode.capitalize()],
        ["Run", str(settings.run_number)],
        ["Started", settings.started.strftime("%Y-%m-%d %H:%M UTC")],
        ["Code version", f"`{settings.code_version}`"],
        ["Budget file", "`budget.json`"],
    ]
    return _table(["Run detail", "Value"], rows)


def _verdicts(record: RunRecord) -> str:
    if not record.arguments and not record.rulings:
        return ""

    def row(label: str, field: str) -> list[str]:
        cells = [f"**{label}**"]
        for judge in JUDGES:
            ruling = record.rulings.get(judge.id)
            cells.append(_safe(getattr(ruling, field)) if ruling else "")
        return cells

    verdicts = ["**Verdict**"]
    attempts = ["**Accepted on attempt**"]
    for judge in JUDGES:
        ruling = record.rulings.get(judge.id)
        verdicts.append(f"**{ruling.verdict if ruling else 'NOT GIVEN'}**")
        accepted = [a.number for a in record.attempts if a.agent == judge.id and a.accepted]
        attempts.append(str(accepted[0]) if accepted else "")
    table = _table(
        ["", *(f"{judge.name}: {judge.title}" for judge in JUDGES)],
        [
            verdicts,
            row("Main principle", "main_principle"),
            row("Doubt that could flip it", "doubt"),
            attempts,
        ],
    )
    return (
        "## The three verdicts\n\nEach judge ruled separately and saw no other ruling. "
        f"The verdicts are not combined.\n\n{table}"
    )


def _rulings(record: RunRecord) -> str:
    sections = ["## Judges' rulings in full"]
    for judge in JUDGES:
        if ruling := record.rulings.get(judge.id):
            sections.append(f"### {judge.name}: {judge.title}\n\n{_ruling(ruling)}")
    return "\n\n".join(sections) if len(sections) > 1 else ""


def _ruling(ruling: JudgeAnswer) -> str:
    reasons = [(reason.reason, reason.facts) for reason in ruling.reasons]
    return "\n\n".join(
        [
            f"**Verdict:** {ruling.verdict}",
            f"**Main principle:** {_safe(ruling.main_principle)}",
            f"**Reasons**\n\n{_numbered(reasons)}",
            f"**Strongest objection:** {_safe(ruling.strongest_objection)}",
            f"**Reply:** {_safe(ruling.reply)}",
            f"**Doubt:** {_safe(ruling.doubt)}",
        ]
    )


def _arguments(record: RunRecord) -> str:
    sections = ["## Advocates' arguments in full"]
    for advocate in ADVOCATES:
        if answer := record.arguments.get(advocate.id):
            sections.append(f"### {advocate.name}, {advocate.title}\n\n{_argument(answer)}")
    return "\n\n".join(sections) if len(sections) > 1 else ""


def _argument(answer: AdvocateAnswer) -> str:
    points = [(point.claim, point.facts) for point in answer.argument]
    return "\n\n".join(
        [
            f"**Position:** {_safe(answer.position)}",
            f"**Argument**\n\n{_numbered(points)}",
            f"**Strongest point against:** {_safe(answer.strongest_point_against)}",
            f"**Reply:** {_safe(answer.reply)}",
            f"**Doubt:** {_safe(answer.doubt)}",
            f"**Closing:** {_safe(answer.closing)}",
        ]
    )


def _facts(record: RunRecord) -> str:
    if record.case is None:
        return ""
    lines = [f"- **{key}.** {text}" for key, text in record.case.facts.items()]
    return "## The agreed facts\n\n" + "\n".join(lines)


def _how_it_was_made(record: RunRecord) -> str:
    settings = record.settings
    agents = {agent.id: agent for agent in record.case.agents} if record.case else {}
    made, received = [], []
    for member in PANEL:
        tries = [attempt for attempt in record.attempts if attempt.agent == member.id]
        prompt = agents[member.id].version if agents else "not loaded"
        form = record.case.formats[member.role].version if record.case else "not loaded"
        answered = next((t.answered_by for t in reversed(tries) if t.answered_by), None)
        made.append(
            [
                member.name,
                prompt,
                form,
                f"`{settings.models[member.id]}`",
                f"`{_code(answered)}`" if answered else "none",
                str(len(tries)),
            ]
        )
        parts = record.received.get(member.id)
        received.append([member.name, ", ".join(parts).capitalize() if parts else "Not called"])
    names = {member.id: member.name for member in PANEL}
    rejected = [
        [names[a.agent], str(a.number), _safe(a.reason or "")]
        for a in record.attempts
        if not a.accepted
    ]
    header = ["Agent", "Prompt version", "Format version", "Model requested"]
    blocks = [
        "## How this run was made",
        _table([*header, "Model that answered", "Attempts"], made),
        "**What each agent received**",
        _table(["Agent", "Input"], received),
        "A second or third attempt also receives the agent's own rejected answer and the "
        "broken rule.",
        "**Rejected answers**",
        _table(["Agent", "Attempt", "Reason"], rejected) if rejected else "None.",
    ]
    return "\n\n".join(blocks)


def budget(record: RunRecord) -> dict[str, Any]:
    settings = record.settings
    if settings.mode not in MODELS_IN_MODE:
        raise ValueError(f"Unknown mode: {settings.mode}")
    names = {member.id: member.name for member in PANEL}
    by_agent: dict[str, list[Attempt]] = {}
    for attempt in record.attempts:
        by_agent.setdefault(names[attempt.agent], []).append(attempt)
    after = record.spent_before + record.total_cost
    result: dict[str, Any] = {"note": OFFLINE_NOTE} if settings.offline else {}
    result |= {
        "case": "TRB-JS-001",
        "run_id": settings.run_id,
        "mode": settings.mode,
        "run": settings.run_number,
        "status": record.status,
        "attempts": [
            {
                "agent": names[a.agent],
                "attempt": a.number,
                "model": a.model,
                "input_tokens": a.input_tokens,
                "output_tokens": a.output_tokens,
                "cost_usd": _usd(a.cost),
                "cost_is_estimate": a.cost_is_estimate,
                "duration_seconds": a.seconds,
                "outcome": "accepted" if a.accepted else "rejected",
            }
            for a in record.attempts
        ],
        "agent_totals": {
            name: {"attempts": len(tries), **_totals(tries)} for name, tries in by_agent.items()
        },
        "run_total": _totals(record.attempts),
        "project_spending": {
            "cap_usd": _usd(record.project_cap),
            "before_this_run_usd": _usd(record.spent_before),
            "after_this_run_usd": _usd(after),
            "remaining_usd": _usd(record.project_cap - after),
        },
    }
    return result


def _totals(attempts: list[Attempt]) -> dict[str, int | float]:
    return {
        "input_tokens": sum(a.input_tokens for a in attempts),
        "output_tokens": sum(a.output_tokens for a in attempts),
        "cost_usd": _usd(sum((a.cost for a in attempts), Decimal(0))),
    }


def _usd(amount: Decimal) -> float:
    return float(amount)


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(cells) + " |" for cells in lines)


def _numbered(items: list[tuple[str, Any]]) -> str:
    return "\n".join(
        f"{number}. {_safe(text)} [{', '.join(facts)}]"
        for number, (text, facts) in enumerate(items, 1)
    )


def _safe(text: str) -> str:
    """Model text as plain text: 1 line, and no character that Markdown or HTML would act on."""
    line = " ".join(text.split())
    line = re.sub(r"([\\`*_\[\]<>#|~$&])", r"\\\1", line)
    line = re.sub(r"^(\d+)([.)])", r"\1\\\2", line)
    return re.sub(r"^([-+=])", r"\\\1", line)


def _code(name: str) -> str:
    return re.sub(r"[^\w./:@-]", "?", name)
