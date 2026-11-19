"""Tests for the countdown of the frightened mode of the ghosts."""

import pytest

from pacman.game.frightened import FrightenedTimer


def test_timer_is_not_running_at_first() -> None:
    """The ghosts are not edible until a super-pacgum is eaten."""
    timer = FrightenedTimer(8.0)
    assert not timer.active
    assert timer.time_left == 0.0


def test_start_makes_the_ghosts_edible_for_the_whole_time() -> None:
    """Starting gives the full duration."""
    timer = FrightenedTimer(8.0)
    timer.start()
    assert timer.active
    assert timer.time_left == 8.0


def test_time_goes_down_with_update() -> None:
    """Every update takes the elapsed seconds away."""
    timer = FrightenedTimer(8.0)
    timer.start()
    timer.update(2.5)
    assert timer.time_left == 5.5
    assert timer.active


def test_timer_ends_and_does_not_go_below_zero() -> None:
    """After the duration the ghosts are not edible and time stays at 0."""
    timer = FrightenedTimer(8.0)
    timer.start()
    timer.update(7.5)
    assert timer.active
    timer.update(10.0)
    assert not timer.active
    assert timer.time_left == 0.0


def test_eating_another_super_pacgum_restarts_the_time() -> None:
    """The times are not added: the full duration starts again."""
    timer = FrightenedTimer(8.0)
    timer.start()
    timer.update(6.0)
    timer.start()
    assert timer.time_left == 8.0


def test_stop_ends_the_mode_at_once() -> None:
    """For example when the player loses a life."""
    timer = FrightenedTimer(8.0)
    timer.start()
    timer.stop()
    assert not timer.active


def test_update_does_nothing_when_the_timer_is_not_running() -> None:
    """Time passing does not start the mode."""
    timer = FrightenedTimer(8.0)
    timer.update(3.0)
    assert not timer.active
    assert timer.time_left == 0.0


def test_negative_time_is_rejected() -> None:
    """Time cannot go backwards."""
    timer = FrightenedTimer(8.0)
    with pytest.raises(ValueError, match="dt cannot be negative"):
        timer.update(-0.5)


@pytest.mark.parametrize("duration", [0.0, -1.0])
def test_duration_must_be_above_zero(duration: float) -> None:
    """A mode that lasts no time is a mistake."""
    with pytest.raises(ValueError, match="duration must be above 0"):
        FrightenedTimer(duration)
