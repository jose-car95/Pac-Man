"""Turn the raw content of a config file into a validated GameConfig.

A wrong value never stops the game: it is replaced by a safe one and a
warning is logged. Keys that the game does not know are ignored.
"""

import logging
from collections.abc import Mapping
from typing import Any

from pacman.config.models import DEFAULT_LEVELS, GameConfig, LevelConfig

logger = logging.getLogger(__name__)

MIN_VALUE = 1
MAX_VALUE = 1000
MIN_SEED = 1
MAX_SEED = 1_000_000
"""Upper limit of ``seed`` in the config.

The seeds that the game draws for each maze are below it too, so a seed
from the log can be written in the config.
"""
MIN_LEVEL_TIME = 10
MAX_LEVEL_TIME = 1000
MIN_FRIGHTENED_TIME = 1
MAX_FRIGHTENED_TIME = 60
MIN_GHOST_RESPAWN_TIME = 1
MAX_GHOST_RESPAWN_TIME = 60
MIN_LEVELS = 10
MAX_LEVELS = 100
MIN_WIDTH = 14
MAX_WIDTH = 40
MIN_HEIGHT = 10
MAX_HEIGHT = 22


def _show(value: Any) -> str:
    """Return a short text of a value, to put it in a log message.

    Args:
        value: Any value read from the config file.

    Returns:
        Its ``repr``, cut to 40 characters with "..." if it is longer.
    """
    text = repr(value)
    return text if len(text) <= 40 else text[:37] + "..."


def _is_integer(value: Any) -> bool:
    """Tell whether a value is an integer.

    ``bool`` is a kind of ``int`` in Python, so ``True`` is rejected here.

    Args:
        value: Any value read from the config file.

    Returns:
        True if it is an ``int`` and not a ``bool``.
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _read_int(
    raw: Mapping[str, Any],
    key: str,
    default: int,
    minimum: int,
    maximum: int,
    *,
    name: str | None = None,
    clamp: bool = True
) -> int:
    """Read an integer setting, replacing it if it is not valid.

    Args:
        raw: The settings as they were read from the file.
        key: Key to look for in ``raw``.
        default: Value used when the key is missing or is not an integer.
        minimum: Smallest valid value.
        maximum: Biggest valid value.
        name: How to call the setting in the log messages. It is ``key``
            when not given.
        clamp: If True, a value out of range is moved to the nearest limit.
            If False, it is replaced by ``default``.

    Returns:
        The valid value.
    """
    label = name or key
    if key not in raw:
        logger.warning("%s is missing: using %d", label, default)
        return default
    value = raw[key]
    if not _is_integer(value):
        logger.warning(
            "%s must be an integer, got %s: using %d",
            label, _show(value), default
        )
        return default
    if minimum <= value <= maximum:
        return int(value)
    replacement = max(minimum, min(int(value), maximum)) if clamp else default
    logger.warning(
        "%s must be between %d and %d, got %d: using %d",
        label, minimum, maximum, value, replacement
    )
    return replacement


def _read_highscore_filename(raw: Mapping[str, Any], default: str) -> str:
    """Read the name of the highscore file.

    Only a plain file name is accepted, so the game cannot write outside
    its own folder.

    Args:
        raw: The settings as they were read from the file.
        default: Name used when the value is missing or not valid.

    Returns:
        The valid file name.
    """
    key = "highscore_filename"
    if key not in raw:
        logger.warning("%s is missing: using %s", key, default)
        return default
    value = raw[key]
    if (
        not isinstance(value, str)
        or not value.strip()
        or "/" in value
        or "\\" in value
        or value in (".", "..")
    ):
        logger.warning(
            "%s must be a file name without folders, got %s: using %s",
            key, _show(value), default
        )
        return default
    return value


def _read_pacgum(raw: Mapping[str, Any]) -> int | None:
    """Read how many pacgums to place in each maze.

    The key is optional: when it is missing nothing is logged.

    Args:
        raw: The settings as they were read from the file.

    Returns:
        The number of pacgums, or None to place one in every corridor.
    """
    key = "pacgum"
    if key not in raw:
        return None
    value = raw[key]
    if not _is_integer(value):
        logger.warning(
            "%s must be an integer, got %s: placing a pacgum in every "
            "corridor", key, _show(value)
        )
        return None
    return _read_int(raw, key, 1, 1, MAX_VALUE)


def _read_level(entry: Any, index: int) -> LevelConfig:
    """Read one level of the ``levels`` list.

    Args:
        entry: The item of the list.
        index: Position of the item in the list, starting at 0.

    Returns:
        The level. A wrong part of it is replaced by the value of the
        default level in the same position.
    """
    fallback = DEFAULT_LEVELS[min(index, len(DEFAULT_LEVELS) - 1)]
    if not isinstance(entry, dict):
        logger.warning(
            "levels[%d] must be an object with width and height, got %s: "
            "using %dx%d",
            index, _show(entry), fallback.width, fallback.height
        )
        return fallback
    width = _read_int(
        entry, "width", fallback.width, MIN_WIDTH, MAX_WIDTH,
        name=f"levels[{index}].width"
    )
    height = _read_int(
        entry, "height", fallback.height, MIN_HEIGHT, MAX_HEIGHT,
        name=f"levels[{index}].height"
    )
    return LevelConfig(width, height)


def _read_levels(raw: Mapping[str, Any]) -> tuple[LevelConfig, ...]:
    """Read the list of levels, making sure there are enough of them.

    Args:
        raw: The settings as they were read from the file.

    Returns:
        Between MIN_LEVELS and MAX_LEVELS levels. When the file has fewer
        than MIN_LEVELS, the default levels fill the missing positions.
    """
    if "levels" not in raw:
        logger.warning(
            "levels is missing: using the %d default levels",
            len(DEFAULT_LEVELS)
        )
        return DEFAULT_LEVELS
    entries = raw["levels"]
    if not isinstance(entries, list):
        logger.warning(
            "levels must be a list, got %s: using the default levels",
            _show(entries)
        )
        return DEFAULT_LEVELS
    if len(entries) > MAX_LEVELS:
        logger.warning(
            "levels has %d entries: only the first %d are used",
            len(entries), MAX_LEVELS
        )
        entries = entries[:MAX_LEVELS]
    levels = [_read_level(entry, index) for index, entry in enumerate(entries)]
    if len(levels) < MIN_LEVELS:
        logger.warning(
            "levels has only %d entries: the default levels fill up to %d",
            len(levels), MIN_LEVELS
        )
        levels.extend(DEFAULT_LEVELS[len(levels):MIN_LEVELS])
    return tuple(levels)


def build_config(raw: Mapping[str, Any]) -> GameConfig:
    """Build the game configuration from the content of a config file.

    Missing or wrong values are replaced and reported with a warning in
    the log. Keys that are not known are ignored.

    Args:
        raw: The settings as they were read from the file.

    Returns:
        A complete and valid configuration.
    """
    defaults = GameConfig()
    return GameConfig(
        highscore_filename=_read_highscore_filename(
            raw,
            defaults.highscore_filename
        ),
        lives=_read_int(
            raw,
            "lives",
            defaults.lives,
            MIN_VALUE,
            MAX_VALUE
        ),
        points_per_pacgum=_read_int(
            raw,
            "points_per_pacgum",
            defaults.points_per_pacgum,
            MIN_VALUE,
            MAX_VALUE
        ),
        points_per_super_pacgum=_read_int(
            raw,
            "points_per_super_pacgum",
            defaults.points_per_super_pacgum,
            MIN_VALUE,
            MAX_VALUE
        ),
        points_per_ghost=_read_int(
            raw,
            "points_per_ghost",
            defaults.points_per_ghost,
            MIN_VALUE,
            MAX_VALUE
        ),
        seed=_read_int(
            raw,
            "seed",
            defaults.seed,
            MIN_SEED,
            MAX_SEED,
            clamp=False
        ),
        level_max_time=_read_int(
            raw,
            "level_max_time",
            defaults.level_max_time,
            MIN_LEVEL_TIME,
            MAX_LEVEL_TIME
        ),
        frightened_time=_read_int(
            raw,
            "frightened_time",
            defaults.frightened_time,
            MIN_FRIGHTENED_TIME,
            MAX_FRIGHTENED_TIME
        ),
        ghost_respawn_time=_read_int(
            raw,
            "ghost_respawn_time",
            defaults.ghost_respawn_time,
            MIN_GHOST_RESPAWN_TIME,
            MAX_GHOST_RESPAWN_TIME
        ),
        pacgum=_read_pacgum(raw),
        levels=_read_levels(raw)
    )
