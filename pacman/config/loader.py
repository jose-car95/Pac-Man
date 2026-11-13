"""Load the JSON configuration file, which may contain comment lines."""

import json
from pathlib import Path
from typing import Any

from pacman.config.errors import ConfigError


def _strip_comments(text: str) -> str:
    """Blank out the comment lines of a config file.

    A comment line is a line that starts with ``#``, after optional
    spaces. Each one is replaced by an empty line instead of being
    removed, so the line numbers of the rest of the text stay the same.

    Args:
        text: Content of the config file.

    Returns:
        The text with the comment lines emptied.
    """
    lines = text.splitlines()
    kept = ["" if line.lstrip().startswith("#") else line for line in lines]
    return "\n".join(kept)


def load_config(path: Path) -> dict[str, Any]:
    """Read a config file and return its content.

    The values are returned as they are in the file: checking them and
    filling the missing ones is not done here.

    Args:
        path: Location of the config file.

    Returns:
        The JSON object of the file, as a dictionary.

    Raises:
        ConfigError: If the file does not exist, cannot be read, is not
            UTF-8 text, is not valid JSON or does not contain a JSON
            object.
    """
    try:
        with path.open(encoding="utf-8") as config_file:
            text = config_file.read()
    except FileNotFoundError as error:
        raise ConfigError(
            f"Config file not found: {path}"
        ) from error
    except UnicodeDecodeError as error:
        raise ConfigError(
            f"Config file is not UTF-8 text: {path}"
        ) from error
    except OSError as error:
        raise ConfigError(
            f"Cannot read config file {path}: {error.strerror}"
        ) from error

    try:
        data = json.loads(_strip_comments(text))
    except json.JSONDecodeError as error:
        raise ConfigError(
            f"Invalid JSON in {path}: {error.msg} "
            f"(line {error.lineno}, column {error.colno})"
        ) from error

    if not isinstance(data, dict):
        raise ConfigError(
            f"Config file {path} must contain a JSON object"
        )

    return data
