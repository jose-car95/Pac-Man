"""Smoke tests for the command line entry point.

The error cases run pac-man.py as a real process. The cases that would
open the game window replace ``run`` with a fake, so no window is opened.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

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


def load_entrypoint() -> ModuleType:
    """Import pac-man.py as a module, so its functions can be replaced.

    Returns:
        The module of the entry point.
    """
    spec = importlib.util.spec_from_file_location("pac_man", ENTRYPOINT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def test_default_config_file_is_accepted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The config.json of the repository is loaded and the game starts."""
    module = load_entrypoint()
    started: list[object] = []

    def fake_run(*args: object) -> None:
        started.append(args)

    monkeypatch.setattr(module, "run", fake_run)
    code = module.main([str(ROOT / "config.json")])
    assert code == 0
    assert len(started) == 1


def test_invalid_value_logs_a_warning_and_continues(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A wrong value is replaced, reported as a warning and the game starts."""
    module = load_entrypoint()
    started: list[object] = []

    def fake_run(*args: object) -> None:
        started.append(args)

    monkeypatch.setattr(module, "run", fake_run)
    config = tmp_path / "config.json"
    config.write_text('{"lives": "three"}', encoding="utf-8")
    code = module.main([str(config)])
    assert code == 0
    assert len(started) == 1
    assert "lives must be an integer" in caplog.text
