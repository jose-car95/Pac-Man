"""Tests for the lives of the player."""

import pytest

from pacman.game.events import GameOver, LifeLost
from pacman.game.lives import Lives


def test_lives_start_with_the_given_count() -> None:
    """The player has all the lives at the beginning."""
    assert Lives(3).remaining == 3


def test_losing_a_life_reports_the_lives_left() -> None:
    """Only a LifeLost while there are lives left."""
    lives = Lives(3)
    assert lives.lose() == [LifeLost(2)]
    assert lives.remaining == 2


def test_losing_the_last_life_is_game_over() -> None:
    """LifeLost comes first and then GameOver."""
    lives = Lives(1)
    assert lives.lose() == [LifeLost(0), GameOver()]
    assert lives.remaining == 0


def test_losing_a_life_with_none_left_is_an_error() -> None:
    """The game is over: nobody should ask again."""
    lives = Lives(1)
    lives.lose()
    with pytest.raises(ValueError, match="no lives left"):
        lives.lose()


@pytest.mark.parametrize("count", [0, -1])
def test_at_least_one_life_is_needed(count: int) -> None:
    """A player with no lives could not start."""
    with pytest.raises(ValueError, match="at least 1"):
        Lives(count)


def test_adding_a_life_gives_one_more() -> None:
    """The player can have more lives than at the start."""
    lives = Lives(3)
    lives.add()
    assert lives.remaining == 4
