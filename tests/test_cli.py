import subprocess
import sys


def test_greets_ana():
    result = subprocess.run(
        [sys.executable, "-m", "competitive_intelligence", "Ana"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout == "Olá, Ana!"
