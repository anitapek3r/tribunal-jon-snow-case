"""Starts an offline run from the files in the repository and saves its 2 files."""

import json
import secrets
import shutil
import subprocess
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from tribunal.case import CaseError, load_case
from tribunal.client import PreparedClient
from tribunal.engine import RunRecord, RunSettings, check_models, run_trial
from tribunal.spending import Limits, Price, SpendingGuard
from tribunal.writer import write_run


def offline_run(root: Path, mode: str, run_number: int, out: Path) -> Path:
    config = json.loads((root / "config" / "offline.json").read_text(encoding="utf-8"))
    models: dict[str, str] = config["modes"].get(mode, {})
    check_models(mode, models)
    free = Price(Decimal(0), Decimal(0))
    limits = Limits(
        max_output_tokens=config["max_output_tokens"],
        run_limit=Decimal(config["run_limit_usd"]),
        project_cap=Decimal(config["project_cap_usd"]),
    )
    guard = SpendingGuard({model: free for model in models.values()}, limits, Decimal(0))
    started = datetime.now(UTC)
    settings = RunSettings(
        run_id=f"offline-{mode}-{started:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}",
        mode=mode,
        run_number=run_number,
        started=started,
        offline=True,
        code_version=_code_version(root),
        models=models,
    )
    try:
        case = load_case(root)
    except CaseError as error:
        # No call is made, but the run still leaves both files.
        record = RunRecord(settings, None, limits.project_cap, Decimal(0), reason=str(error))
    else:
        client = PreparedClient.from_folder(root / "prepared")
        record = run_trial(case, settings, client, guard)
    folder = out / settings.run_id
    write_run(record, folder)
    return folder


def _code_version(root: Path) -> str:
    """The commit of the code, marked when files were changed after it."""
    git = shutil.which("git")
    if git is None or not (root / ".git").exists():
        return "unknown"
    command = [git, "-C", str(root), "describe", "--always", "--dirty", "--exclude=*"]
    done = subprocess.run(  # noqa: S603
        command, capture_output=True, text=True, timeout=30, check=False
    )
    return done.stdout.strip() or "unknown"
