"""Tests for the small calculations with cells."""

from pacman.game.geometry import clamp_to_board, squared_distance
from pacman.maze.board import GridBoard
from pacman.shared.types import Position

BOARD = GridBoard([[9, 1, 3], [8, 0, 2], [12, 4, 6]])


def test_squared_distance_keeps_the_numbers_whole() -> None:
    """Pythagoras without the square root."""
    assert squared_distance(Position(0, 0), Position(3, 4)) == 25
    assert squared_distance(Position(2, 2), Position(2, 2)) == 0


def test_a_cell_inside_the_board_is_kept() -> None:
    """Nothing changes when the place is already a cell of the maze."""
    assert clamp_to_board(BOARD, 1, 2) == Position(1, 2)


def test_a_place_outside_goes_to_the_nearest_edge_cell() -> None:
    """Rows and columns are limited on their own, on every side."""
    assert clamp_to_board(BOARD, -3, 1) == Position(0, 1)
    assert clamp_to_board(BOARD, 1, 9) == Position(1, 2)
    assert clamp_to_board(BOARD, 7, -4) == Position(2, 0)
