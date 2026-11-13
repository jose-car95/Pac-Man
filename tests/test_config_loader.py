"""Tests for the config file loader."""

from pathlib import Path

import pytest

from pacman.config.errors import ConfigError
from pacman.config.loader import load_config


def write_config(directory: Path, content: str) -> Path:
    """Write a config file in a directory and return its path.

    Args:
        directory: Folder where the file is created.
        content: Text of the file.

    Returns:
        The path of the new file.
    """
    path = directory / "config.json"
    path.write_text(content, encoding="utf-8")
    return path


def test_load_config_ignores_comment_lines(tmp_path: Path) -> None:
    """Lines that start with # are not read as JSON."""
    path = write_config(tmp_path, '# note\n{"lives": 3}\n# other\n')
    assert load_config(path) == {"lives": 3}


def test_load_config_ignores_indented_comments(tmp_path: Path) -> None:
    """Spaces and tabs before the # do not stop it being a comment."""
    path = write_config(tmp_path, '   # note\n\t# other\n{"lives": 3}')
    assert load_config(path) == {"lives": 3}


def test_load_config_keeps_a_hash_inside_a_value(tmp_path: Path) -> None:
    """A # that is not at the start of the line is not a comment."""
    path = write_config(tmp_path, '{"name": "a#b"}')
    assert load_config(path) == {"name": "a#b"}


def test_load_config_returns_the_object(tmp_path: Path) -> None:
    """A valid file with comments gives its content as a dictionary."""
    path = write_config(tmp_path, '# lives\n{\n  "lives": 3\n}\n')
    assert load_config(path) == {"lives": 3}


def test_load_config_missing_file(tmp_path: Path) -> None:
    """A file that does not exist raises ConfigError with its path."""
    path = tmp_path / "missing.json"
    with pytest.raises(ConfigError) as error:
        load_config(path)
    assert "not found" in str(error.value)
    assert str(path) in str(error.value)


def test_load_config_unreadable_path(tmp_path: Path) -> None:
    """A path that is a folder raises ConfigError."""
    with pytest.raises(ConfigError) as error:
        load_config(tmp_path)
    assert "Cannot read" in str(error.value)


def test_load_config_not_utf8(tmp_path: Path) -> None:
    """A file that is not UTF-8 text raises ConfigError."""
    path = tmp_path / "config.json"
    path.write_bytes(b"\xff\xfe\xfa")
    with pytest.raises(ConfigError) as error:
        load_config(path)
    assert "UTF-8" in str(error.value)


def test_load_config_invalid_json_reports_the_line(tmp_path: Path) -> None:
    """The error gives the line of the file, counting the comments."""
    path = write_config(tmp_path, '# note\n{\n  "lives": ,\n}\n')
    with pytest.raises(ConfigError) as error:
        load_config(path)
    assert "Invalid JSON" in str(error.value)
    assert "line 3" in str(error.value)


def test_load_config_empty_file(tmp_path: Path) -> None:
    """An empty file is invalid JSON."""
    path = write_config(tmp_path, "")
    with pytest.raises(ConfigError) as error:
        load_config(path)
    assert "Invalid JSON" in str(error.value)


def test_load_config_root_is_not_an_object(tmp_path: Path) -> None:
    """A JSON list at the root raises ConfigError."""
    path = write_config(tmp_path, "[1, 2]")
    with pytest.raises(ConfigError) as error:
        load_config(path)
    assert "JSON object" in str(error.value)
