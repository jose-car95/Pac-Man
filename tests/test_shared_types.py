"""Tests for the shared Position and Direction types."""

import dataclasses

import pytest

from pacman.shared.types import Direction, Position


def test_moved_up_decreases_the_row() -> None:
    """Moving up goes to the row above, in the same column."""
    assert Position(1, 1).moved(Direction.UP) == Position(0, 1)


def test_moved_down_increases_the_row() -> None:
    """Moving down goes to the row below, in the same column."""
    assert Position(1, 1).moved(Direction.DOWN) == Position(2, 1)


def test_moved_left_decreases_the_col() -> None:
    """Moving left goes to the previous column, in the same row."""
    assert Position(1, 1).moved(Direction.LEFT) == Position(1, 0)


def test_moved_right_increases_the_col() -> None:
    """Moving right goes to the next column, in the same row."""
    assert Position(1, 1).moved(Direction.RIGHT) == Position(1, 2)


def test_moved_returns_a_new_position() -> None:
    """The original position is left untouched by a move."""
    start = Position(1, 1)
    start.moved(Direction.UP)
    assert start == Position(1, 1)


def test_position_is_immutable() -> None:
    """Changing a field of a Position raises an error."""
    position = Position(1, 1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        position.row = 5  # type: ignore[misc]


def test_equal_positions_share_a_set_entry() -> None:
    """Positions with the same row and col count as one set element."""
    assert len({Position(2, 3), Position(2, 3)}) == 1
