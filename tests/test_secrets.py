"""S14, the part about commits: no key or token appears in the history of this repository.

The access code has no fixed form, so this search cannot recognize it.
"""

import re
import shutil
import subprocess

import pytest

from tests.helpers import ROOT

SECRETS = {
    "OpenRouter key": r"sk-or-[\w-]{20,}",
    "GitHub token": r"gh[pousr]_\w{30,}|github_pat_\w{30,}",
    "Supabase key": r"sb_secret_[\w-]{16,}|sbp_\w{30,}",
    "JSON web token, such as an older Supabase key": r"eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}


def found(text: str) -> set[str]:
    """Names the kinds of secret. Never returns the secret, because the log is public."""
    return {kind for kind, form in SECRETS.items() if re.search(form, text)}


def git(*arguments: str) -> str:
    program = shutil.which("git")
    if program is None or not (ROOT / ".git").exists():
        pytest.skip("this copy of the project has no git history")
    command = [program, "-C", str(ROOT), *arguments]
    done = subprocess.run(command, capture_output=True, timeout=60, check=True)  # noqa: S603
    return done.stdout.decode("utf-8", errors="replace")


# Put together here, so that this file holds nothing that looks like a secret.
EXAMPLES = {
    "OpenRouter key": "sk-or-" + "v1-" + "0a" * 32,
    "GitHub token": "github_" + "pat_" + "0A" * 30,
    "Supabase key": "sb_" + "secret_" + "0a" * 12,
    "JSON web token, such as an older Supabase key": ".".join(["eyJ" + "a" * 20] * 2 + ["b" * 20]),
    "private key": "-----BEGIN " + "PRIVATE KEY-----",
}


@pytest.mark.parametrize("kind", SECRETS)
def test_s14_the_search_recognizes_each_kind_of_secret(kind: str) -> None:
    assert found(f"+KEY={EXAMPLES[kind]}\n") == {kind}


def test_s14_no_commit_holds_a_secret() -> None:
    assert git("rev-parse", "--is-shallow-repository").strip() == "false", "history is missing"
    # -m also shows what a merge changed.
    shown = ("--text", "--no-color", "--no-ext-diff", "--format===commit %h==%n%B")
    parts = re.split(r"(?m)^==commit ([0-9a-f]{7,40})==$", git("log", "-p", "-m", *shown))
    assert len(parts) > 1, "no commit was read"
    commits = zip(parts[1::2], parts[2::2], strict=True)
    leaks = {commit: kinds for commit, text in commits if (kinds := found(text))}
    assert leaks == {}


def test_s14_no_env_file_was_ever_committed() -> None:
    names = set(git("log", "--name-only", "--format=").splitlines())
    env = {n for n in names if re.fullmatch(r"(.*/)?\.env(\..+)?", n)}
    assert {n for n in env if not n.endswith(".env.example")} == set()
