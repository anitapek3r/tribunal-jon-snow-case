"""S2, and the row of section 5 about an incomplete charge sheet."""

import re
import shutil
from pathlib import Path

import pytest

from tests.helpers import AGENTS, ROOT
from tribunal.case import CaseError, load_case


def words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text)


def test_s2_charge_sheet_matches_the_case_pack_word_for_word() -> None:
    pack = (ROOT / "tests/reference/charge-sheet-from-pdf.txt").read_text(encoding="utf-8")
    pack = re.sub(r"(?m)^\f?(TRIBUNAL / CASE ASSET PACK|ASE26 · \d+|ASSET 01 .*)$", "", pack)
    pack = re.sub(r"(?m)^\f?\d+\. ", "", pack)
    sheet = (ROOT / "case/charge-sheet.md").read_text(encoding="utf-8")
    sheet = re.sub(r"\*\*F\d\.\*\*", "", sheet).replace("## Case record", "")
    assert words(sheet) == words(pack.replace("FIELD CASE RECORD", "Field Case record"))


def test_case_has_7_agents_in_the_fixed_order_with_versions() -> None:
    case = load_case(ROOT)
    assert [agent.id for agent in case.agents] == AGENTS
    assert all(re.fullmatch(r"\d+\.\d+", agent.version) for agent in case.agents)
    assert list(case.facts) == [f"F{n}" for n in range(1, 9)]
    assert "justified in killing Daenerys Targaryen on purpose?" in case.question


@pytest.mark.parametrize(
    ("file", "pattern", "replacement"),
    [
        ("case/charge-sheet.md", r"\| Question \|.*\n", ""),
        ("case/charge-sheet.md", r"\| Question \|.*\n", "| Question |  |\n"),
        ("case/charge-sheet.md", r"\*\*F5\.\*\*.*\n", ""),
        ("case/charge-sheet.md", r"\*\*F8\.\*\*.*\n", "**F8.**\n"),
        ("prompts/judge-b.md", r"version: .*\n", ""),
        ("prompts/format-judge.md", r"(?s).*", ""),
    ],
)
def test_s7_an_incomplete_case_is_refused(
    tmp_path: Path, file: str, pattern: str, replacement: str
) -> None:
    for folder in ("case", "prompts"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    path = tmp_path / file
    text = path.read_text(encoding="utf-8")
    broken = re.sub(pattern, replacement, text, count=1)
    assert broken != text
    path.write_text(broken, encoding="utf-8")
    with pytest.raises(CaseError):
        load_case(tmp_path)


def test_s7_a_case_file_that_is_not_text_is_refused_by_name(tmp_path: Path) -> None:
    for folder in ("case", "prompts"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    (tmp_path / "prompts/judge-a.md").write_bytes(b"\xff\xfe\x81")
    with pytest.raises(CaseError, match="judge-a.md"):
        load_case(tmp_path)
