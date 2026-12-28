"""Offline mode: the whole path from the files in the repository to the 2 files of a run."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.helpers import ROOT
from tribunal.runner import offline_run


@pytest.mark.parametrize("mode", ["single-model", "multi-model"])
def test_an_offline_run_is_complete_and_free(tmp_path: Path, mode: str) -> None:
    folder = offline_run(ROOT, mode, 1, tmp_path)
    budget = json.loads((folder / "budget.json").read_text(encoding="utf-8"))
    assert budget["status"] == "COMPLETE"
    assert budget["mode"] == mode
    assert budget["run_total"]["cost_usd"] == 0


def test_s7_s8_a_broken_case_makes_no_call_and_still_writes_both_files(tmp_path: Path) -> None:
    root = tmp_path / "project"
    for name in ("case", "prompts", "config", "prepared"):
        shutil.copytree(ROOT / name, root / name)
    sheet = root / "case/charge-sheet.md"
    sheet.write_text(sheet.read_text(encoding="utf-8").replace("**F3.**", ""), encoding="utf-8")
    folder = offline_run(root, "single-model", 1, tmp_path / "runs")
    budget = json.loads((folder / "budget.json").read_text(encoding="utf-8"))
    assert budget["status"] == "INCOMPLETE"
    assert budget["attempts"] == []
    assert "F3" in (folder / "protocol.md").read_text(encoding="utf-8")


def test_the_command_line_starts_an_offline_run(tmp_path: Path) -> None:
    command = [sys.executable, "-m", "tribunal", "--mode", "multi-model", "--out", str(tmp_path)]
    done = subprocess.run(  # noqa: S603
        command, cwd=ROOT, capture_output=True, text=True, timeout=60, check=False
    )
    assert done.returncode == 0, done.stderr
    assert len(list(tmp_path.glob("*/protocol.md"))) == 1
