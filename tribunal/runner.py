"""Starts an offline run from the files in the repository and saves its 2 files."""

import json
import secrets
import shutil
import subprocess
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from tribunal.case import Case, CaseError, load_case
from tribunal.client import PreparedClient
from tribunal.engine import (
    ConfigurationError,
    RunRecord,
    RunSettings,
    check_models,
    run_trial,
    unexpected,
)
from tribunal.spending import Limits, Price, SpendingGuard
from tribunal.writer import write_run


def offline_run(root: Path, mode: str, run_number: int, out: Path) -> Path:
    models, limits = _configuration(root / "config" / "offline.json", mode)
    free = Price(Decimal(0), Decimal(0))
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
    case: Case | None = None
    try:
        case = load_case(root)
        client = PreparedClient.from_folder(root / "prepared")
    except Exception as error:
        # No call is made, but the run still leaves both files.
        reason = str(error) if isinstance(error, CaseError) else unexpected(error)
        record = RunRecord(settings, case, limits.project_cap, Decimal(0), reason=reason)
    else:
        record = run_trial(case, settings, client, guard)
    folder = out / settings.run_id
    write_run(record, folder)
    return folder


def _configuration(path: Path, mode: str) -> tuple[dict[str, str], Limits]:
    """Without models and limits there is no run, so a broken file is refused before it starts."""
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
        models = dict(config["modes"].get(mode, {}))
        limits = Limits(
            max_output_tokens=int(config["max_output_tokens"]),
            run_limit=Decimal(config["run_limit_usd"]),
            project_cap=Decimal(config["project_cap_usd"]),
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as error:
        raise ConfigurationError(f"{path.name} is missing or broken, so no run starts.") from error
    check_models(mode, models)
    return models, limits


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
