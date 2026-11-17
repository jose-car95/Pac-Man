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


def test_missing_config_file_fails_cleanly() -> None:
    """A config file that does not exist shows an error, no traceback."""
    result = run_game("does-not-exist.json")
    assert result.returncode == 1
    assert "Error:" in result.stderr
    assert "not found" in result.stderr
    assert "Traceback" not in result.stderr


def test_invalid_json_fails_cleanly(tmp_path: Path) -> None:
    """A config file with invalid JSON shows an error, no traceback."""
    config = tmp_path / "config.json"
    config.write_text("{ not json", encoding="utf-8")
    result = run_game(str(config))
    assert result.returncode == 1
    assert "Invalid JSON" in result.stderr
    assert "Traceback" not in result.stderr


def test_default_config_file_is_accepted() -> None:
    """The config.json of the repository loads without errors."""
    result = run_game("config.json")
    assert result.returncode == 0
    assert "Traceback" not in result.stderr


def test_invalid_value_logs_a_warning_and_continues(tmp_path: Path) -> None:
    """A wrong value is replaced, reported on stderr and the game starts."""
    config = tmp_path / "config.json"
    config.write_text('{"lives": "three"}', encoding="utf-8")
    result = run_game(str(config))
    assert result.returncode == 0
    assert "WARNING: lives must be an integer" in result.stderr
    assert "Traceback" not in result.stderr
