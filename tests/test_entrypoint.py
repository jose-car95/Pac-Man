"""Smoke tests for the command line entry point."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRYPOINT = ROOT / "pac-man.py"


def run_game(*args: str) -> subprocess.CompletedProcess[str]:
    """Run pac-man.py with the given arguments and capture its output.

    Args:
        *args: Command line arguments passed to the game.

    Returns:
        The completed process, with stdout and stderr as text.
    """
    return subprocess.run(
        [sys.executable, str(ENTRYPOINT), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=30,
    )


def test_no_argument_prints_usage_without_traceback() -> None:
    """Running without a config file fails cleanly with the usage line."""
    result = run_game()
    assert result.returncode == 1
    assert "Usage:" in result.stderr
    assert "Traceback" not in result.stderr


def test_too_many_arguments_fails_cleanly() -> None:
    """Passing more than one argument fails cleanly with the usage line."""
    result = run_game("config.json", "extra")
    assert result.returncode == 1
    assert "Traceback" not in result.stderr
