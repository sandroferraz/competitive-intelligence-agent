import subprocess
import sys
from pathlib import Path

import pytest

CHECKER = Path(__file__).resolve().parents[1] / "scripts" / "check_pr_title.py"


def run_check(title: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECKER), "--", title],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    "title",
    [
        "ci(repo): add contributor checks",
        "feat(cli)!: change the input format",
        "docs(repo): explain how contributors can run the same checks from a fresh checkout",
    ],
)
def test_accepts_conventional_title(title: str) -> None:
    result = run_check(title)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "title",
    [
        "add contributor checks",
        "ci: add contributor checks",
        "hotfix(repo): add contributor checks",
        "ci(infra): add contributor checks",
        "ci(repo): ",
        "ci(repo): Add contributor checks",
        "ci(repo): add contributor checks.",
        "ci(repo): add contributor checks. ",
    ],
)
def test_rejects_nonconventional_title(title: str) -> None:
    result = run_check(title)
    assert result.returncode == 1, result.stderr
