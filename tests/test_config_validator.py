"""Tests for the validation of the configuration values."""

import logging
from typing import Any

import pytest

from pacman.config.models import DEFAULT_LEVELS, GameConfig, LevelConfig
from pacman.config.validator import build_config


def valid_raw() -> dict[str, Any]:
    """Return settings where every value is valid and not a default."""
    return {
        "highscore_filename": "scores.json",
        "lives": 5,
        "points_per_pacgum": 11,
        "points_per_super_pacgum": 51,
        "points_per_ghost": 201,
        "seed": 7,
        "level_max_time": 60,
        "frightened_time": 12,
        "ghost_respawn_time": 9,
        "pacgum": 42,
        "levels": [{"width": 16, "height": 12}] * 10,
    }


def mentions(caplog: pytest.LogCaptureFixture, text: str) -> bool:
    """Tell whether a logged message contains a text."""
    return any(text in message for message in caplog.messages)


def test_valid_settings_are_kept_without_warnings(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Valid values come out unchanged and nothing is logged."""
    config = build_config(valid_raw())
    assert config.highscore_filename == "scores.json"
    assert config.lives == 5
    assert config.points_per_pacgum == 11
    assert config.points_per_super_pacgum == 51
    assert config.points_per_ghost == 201
    assert config.seed == 7
    assert config.level_max_time == 60
    assert config.frightened_time == 12
    assert config.ghost_respawn_time == 9
    assert config.pacgum == 42
    assert config.levels == (LevelConfig(16, 12),) * 10
    assert caplog.messages == []


def test_empty_settings_give_the_default_config(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Without any key, every value is the default one."""
    assert build_config({}) == GameConfig()
    assert mentions(caplog, "lives is missing")


def test_unknown_keys_are_ignored(caplog: pytest.LogCaptureFixture) -> None:
    """A key that the game does not know changes nothing and is not logged."""
    raw = valid_raw()
    raw["colour"] = "yellow"
    assert build_config(raw) == build_config(valid_raw())
    assert caplog.messages == []


def test_missing_value_uses_the_default(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A missing key gives the default and a warning."""
    raw = valid_raw()
    del raw["lives"]
    assert build_config(raw).lives == 3
    assert mentions(caplog, "lives is missing")


@pytest.mark.parametrize("value", ["three", 3.5, None, [3], True])
def test_wrong_type_uses_the_default(
    value: object, caplog: pytest.LogCaptureFixture
) -> None:
    """A value that is not an integer, booleans included, is replaced."""
    raw = valid_raw()
    raw["lives"] = value
    assert build_config(raw).lives == 3
    assert mentions(caplog, "lives must be an integer")


def test_value_below_the_minimum_is_clamped(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A value that is too small becomes the minimum."""
    raw = valid_raw()
    raw["lives"] = 0
    assert build_config(raw).lives == 1
    assert mentions(caplog, "lives must be between 1 and 1000")


def test_value_above_the_maximum_is_clamped(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A value that is too big becomes the maximum."""
    raw = valid_raw()
    raw["points_per_ghost"] = 5000
    assert build_config(raw).points_per_ghost == 1000
    assert mentions(caplog, "points_per_ghost must be between")


def test_level_max_time_is_clamped(caplog: pytest.LogCaptureFixture) -> None:
    """The time limit cannot be shorter than 10 seconds."""
    raw = valid_raw()
    raw["level_max_time"] = 3
    assert build_config(raw).level_max_time == 10
    assert mentions(caplog, "level_max_time")


@pytest.mark.parametrize(("value", "expected"), [(0, 1), (500, 60)])
def test_frightened_time_is_clamped(
    value: int, expected: int, caplog: pytest.LogCaptureFixture
) -> None:
    """The time the ghosts stay edible is moved to the nearest limit."""
    raw = valid_raw()
    raw["frightened_time"] = value
    assert build_config(raw).frightened_time == expected
    assert mentions(caplog, "frightened_time must be between 1 and 60")


def test_frightened_time_of_the_wrong_type_uses_the_default(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A value that is not an integer gives the default of 8 seconds."""
    raw = valid_raw()
    raw["frightened_time"] = "long"
    assert build_config(raw).frightened_time == 8
    assert mentions(caplog, "frightened_time must be an integer")


@pytest.mark.parametrize("value", [0, -5, 2_000_000])
def test_seed_out_of_range_uses_the_default(
    value: int, caplog: pytest.LogCaptureFixture
) -> None:
    """A seed out of range is replaced by 42, not moved to a limit."""
    raw = valid_raw()
    raw["seed"] = value
    assert build_config(raw).seed == 42
    assert mentions(caplog, "seed must be between 1 and 1000000")


@pytest.mark.parametrize(
    "value", ["", "   ", "dir/scores.json", "..\\scores.json", "..", 7],
)
def test_bad_highscore_filename_uses_the_default(
    value: object, caplog: pytest.LogCaptureFixture
) -> None:
    """Only a plain, non-empty file name is accepted."""
    raw = valid_raw()
    raw["highscore_filename"] = value
    assert build_config(raw).highscore_filename == "highscores.json"
    assert mentions(caplog, "highscore_filename must be a file name")


def test_pacgum_is_optional(caplog: pytest.LogCaptureFixture) -> None:
    """Without the key there is no value and nothing is logged."""
    raw = valid_raw()
    del raw["pacgum"]
    assert build_config(raw).pacgum is None
    assert caplog.messages == []


def test_pacgum_wrong_type_means_every_corridor(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A pacgum value that is not an integer is dropped with a warning."""
    raw = valid_raw()
    raw["pacgum"] = "many"
    assert build_config(raw).pacgum is None
    assert mentions(caplog, "pacgum must be an integer")


@pytest.mark.parametrize(("value", "expected"), [(0, 1), (5000, 1000)])
def test_pacgum_out_of_range_is_clamped(
    value: int, expected: int, caplog: pytest.LogCaptureFixture
) -> None:
    """The number of pacgums is moved to the nearest limit."""
    raw = valid_raw()
    raw["pacgum"] = value
    assert build_config(raw).pacgum == expected
    assert mentions(caplog, "pacgum must be between")


def test_missing_levels_use_the_default_levels(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Without the key the 10 default levels are used."""
    raw = valid_raw()
    del raw["levels"]
    assert build_config(raw).levels == DEFAULT_LEVELS
    assert mentions(caplog, "levels is missing")


def test_levels_that_are_not_a_list_use_the_default_levels(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A value that is not a list is replaced by the default levels."""
    raw = valid_raw()
    raw["levels"] = {"width": 20}
    assert build_config(raw).levels == DEFAULT_LEVELS
    assert mentions(caplog, "levels must be a list")


def test_empty_levels_use_the_default_levels(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """An empty list is filled with the default levels."""
    raw = valid_raw()
    raw["levels"] = []
    assert build_config(raw).levels == DEFAULT_LEVELS
    assert mentions(caplog, "levels has only 0 entries")


def test_few_levels_are_completed_with_the_default_ones(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The file levels come first and the defaults fill the rest."""
    raw = valid_raw()
    raw["levels"] = [{"width": 20, "height": 12}, {"width": 30, "height": 20}]
    levels = build_config(raw).levels
    assert len(levels) == 10
    assert levels[:2] == (LevelConfig(20, 12), LevelConfig(30, 20))
    assert levels[2:] == DEFAULT_LEVELS[2:]
    assert mentions(caplog, "levels has only 2 entries")


def test_more_than_ten_levels_are_all_kept(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A file with 12 levels gives 12 levels."""
    raw = valid_raw()
    raw["levels"] = [{"width": 16, "height": 12}] * 12
    assert len(build_config(raw).levels) == 12
    assert caplog.messages == []


def test_too_many_levels_are_cut(caplog: pytest.LogCaptureFixture) -> None:
    """Only the first 100 levels are used."""
    raw = valid_raw()
    raw["levels"] = [{"width": 16, "height": 12}] * 150
    assert len(build_config(raw).levels) == 100
    assert mentions(caplog, "levels has 150 entries")


def test_level_that_is_not_an_object_uses_its_default(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A bad level is replaced by the default level of its position."""
    raw = valid_raw()
    raw["levels"] = [{"width": 16, "height": 12}, "big"] + [
        {"width": 16, "height": 12}
    ] * 8
    levels = build_config(raw).levels
    assert levels[1] == DEFAULT_LEVELS[1]
    assert levels[0] == LevelConfig(16, 12)
    assert mentions(caplog, "levels[1] must be an object")


def test_level_with_a_bad_size_keeps_its_good_part(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A wrong width is replaced and the valid height is kept."""
    raw = valid_raw()
    raw["levels"] = [{"width": "wide", "height": 12}] + [
        {"width": 16, "height": 12}
    ] * 9
    assert build_config(raw).levels[0] == LevelConfig(
        DEFAULT_LEVELS[0].width, 12
    )
    assert mentions(caplog, "levels[0].width must be an integer")


@pytest.mark.parametrize(
    ("width", "height", "expected"),
    [(13, 9, LevelConfig(14, 10)), (99, 99, LevelConfig(40, 22))],
)
def test_level_size_is_clamped(
    width: int,
    height: int,
    expected: LevelConfig,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A level size out of range is moved to the nearest limit."""
    raw = valid_raw()
    raw["levels"] = [{"width": width, "height": height}] * 10
    assert build_config(raw).levels[0] == expected
    assert mentions(caplog, "levels[0].width must be between 14 and 40")
    assert mentions(caplog, "levels[0].height must be between 10 and 22")


def test_warnings_use_the_warning_level(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The messages are logged as warnings."""
    build_config({})
    assert {record.levelno for record in caplog.records} == {logging.WARNING}


@pytest.mark.parametrize(("value", "expected"), [(0, 1), (500, 60)])
def test_ghost_respawn_time_is_clamped(
    value: int, expected: int, caplog: pytest.LogCaptureFixture
) -> None:
    """The wait of an eaten ghost is moved to the nearest limit."""
    raw = valid_raw()
    raw["ghost_respawn_time"] = value
    assert build_config(raw).ghost_respawn_time == expected
    assert mentions(caplog, "ghost_respawn_time must be between 1 and 60")


def test_ghost_respawn_time_of_the_wrong_type_uses_the_default(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A value that is not an integer gives the default of 5 seconds."""
    raw = valid_raw()
    raw["ghost_respawn_time"] = "soon"
    assert build_config(raw).ghost_respawn_time == 5
    assert mentions(caplog, "ghost_respawn_time must be an integer")


def test_the_default_level_time_is_four_minutes() -> None:
    """Time enough to cross the biggest level at the player's speed."""
    assert build_config({}).level_max_time == 240
