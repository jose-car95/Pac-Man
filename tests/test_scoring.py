"""Tests for the score of the player."""

import pytest

from pacman.config.models import GameConfig
from pacman.game.events import (
    GameOver,
    GhostEaten,
    LevelWon,
    LifeLost,
    PacgumEaten,
    SuperPacgumEaten,
    Victory,
)
from pacman.game.scoring import ScoreCounter
from pacman.shared.types import Position

CELL = Position(1, 1)
CONFIG = GameConfig(
    points_per_pacgum=11,
    points_per_super_pacgum=51,
    points_per_ghost=201,
)


def test_score_starts_at_zero() -> None:
    """Nothing has been eaten yet."""
    assert ScoreCounter(CONFIG).value == 0


def test_each_event_gives_its_configured_points() -> None:
    """The points come from the configuration, not from the code."""
    score = ScoreCounter(CONFIG)
    assert score.apply(PacgumEaten(CELL)) == 11
    assert score.apply(SuperPacgumEaten(CELL)) == 51
    assert score.apply(GhostEaten(CELL)) == 201
    assert score.value == 263


def test_default_config_gives_the_default_points() -> None:
    """With the default settings a pacgum gives 10, a super-pacgum 50..."""
    score = ScoreCounter(GameConfig())
    score.apply(PacgumEaten(CELL))
    score.apply(SuperPacgumEaten(CELL))
    score.apply(GhostEaten(CELL))
    assert score.value == 260


@pytest.mark.parametrize(
    "event", [LifeLost(2), LevelWon(1), GameOver(), Victory()]
)
def test_events_without_points_leave_the_score_as_it_is(
    event: LifeLost | LevelWon | GameOver | Victory,
) -> None:
    """Losing a life or winning a level is not worth points."""
    score = ScoreCounter(CONFIG)
    score.apply(PacgumEaten(CELL))
    assert score.apply(event) == 0
    assert score.value == 11


@pytest.mark.parametrize(
    "config",
    [
        GameConfig(points_per_pacgum=-1),
        GameConfig(points_per_super_pacgum=-1),
        GameConfig(points_per_ghost=-1),
    ],
)
def test_negative_points_are_rejected(config: GameConfig) -> None:
    """With negative points the score could go down."""
    with pytest.raises(ValueError, match="points cannot be negative"):
        ScoreCounter(config)
