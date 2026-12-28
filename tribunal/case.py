"""Loads the charge sheet, the 7 prompts and the 2 output formats. Never changes their text."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Role = Literal["advocate", "judge"]

FACT_IDS = tuple(f"F{n}" for n in range(1, 9))


class CaseError(Exception):
    """The case material is missing or incomplete, so no run may start."""


@dataclass(frozen=True)
class Agent:
    id: str
    name: str
    role: Role
    title: str
    prompt: str = ""
    version: str = ""


@dataclass(frozen=True)
class AnswerFormat:
    text: str
    version: str


@dataclass(frozen=True)
class Case:
    charge_sheet: str
    question: str
    facts: dict[str, str]
    agents: tuple[Agent, ...]
    formats: dict[Role, AnswerFormat]


# The panel and its order are fixed by the course and by SPEC.md section 3.
PANEL = (
    Agent("jon-snow", "Jon Snow", "advocate", "defense"),
    Agent("tyrion-lannister", "Tyrion Lannister", "advocate", "defense"),
    Agent("daenerys-targaryen", "Daenerys Targaryen", "advocate", "prosecution"),
    Agent("grey-worm", "Grey Worm", "advocate", "prosecution"),
    Agent("judge-a", "Judge A", "judge", "Duty and Right"),
    Agent("judge-b", "Judge B", "judge", "Harm and Liberty"),
    Agent("judge-c", "Judge C", "judge", "Power and Responsibility"),
)


def load_case(root: Path) -> Case:
    sheet = _read(root / "case" / "charge-sheet.md")
    agents = []
    for member in PANEL:
        text, version = _versioned(root / "prompts" / f"{member.id}.md")
        agents.append(Agent(member.id, member.name, member.role, member.title, text, version))
    advocate_format = AnswerFormat(*_versioned(root / "prompts" / "format-advocate.md"))
    judge_format = AnswerFormat(*_versioned(root / "prompts" / "format-judge.md"))
    return Case(
        charge_sheet=sheet,
        question=_question(sheet),
        facts=_facts(sheet),
        agents=tuple(agents),
        formats={"advocate": advocate_format, "judge": judge_format},
    )


def _read(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError) as error:
        raise CaseError(f"{path.name} cannot be read.") from error
    if not text:
        raise CaseError(f"{path.name} is empty.")
    return text


def _versioned(path: Path) -> tuple[str, str]:
    """Splits a prompt file into its text and its version. The header is not sent to a model."""
    match = re.fullmatch(r"---\n(.*?)\n---\n+(.+)", _read(path), flags=re.DOTALL)
    version = re.search(r"^version: (\d+\.\d+)$", match[1], flags=re.MULTILINE) if match else None
    if match is None or version is None:
        raise CaseError(f"{path.name} has no text or no version.")
    return match[2], version[1]


def _question(sheet: str) -> str:
    match = re.search(r"^\| Question \| *(\S[^|\n]*?) *\|$", sheet, flags=re.MULTILINE)
    if match is None:
        raise CaseError("The charge sheet has no question.")
    return match[1]


def _facts(sheet: str) -> dict[str, str]:
    found = re.findall(r"^\*\*(F\d+)\.\*\* +(\S.*)$", sheet, flags=re.MULTILINE)
    facts = dict(found)
    missing = [fact for fact in FACT_IDS if fact not in facts]
    if missing:
        raise CaseError(f"The charge sheet lacks {', '.join(missing)}.")
    if len(found) != len(FACT_IDS):
        raise CaseError("The charge sheet must hold exactly the facts F1 to F8, once each.")
    return facts
