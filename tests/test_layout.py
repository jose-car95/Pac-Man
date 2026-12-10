"""Tests for the sizes and places on the screen."""

import pytest

from pacman.config.models import DEFAULT_LEVELS
from pacman.maze.contracts import Board
from pacman.maze.provider import MazeGeneratorProvider
from pacman.ui.layout import (
    CELL,
    HUD_HEIGHT,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    cell_to_pixels,
    maze_origin,
)

SIZES = [(level.height, level.width) for level in DEFAULT_LEVELS]
SIZES += [(10, 14), (22, 40)]


def make_board(rows: int, cols: int) -> Board:
    """Generate a real maze of one size.

    Args:
        rows: Number of rows.
        cols: Number of columns.

    Returns:
        The board.
    """
    return MazeGeneratorProvider().generate(rows, cols, 42)


@pytest.mark.parametrize(("rows", "cols"), SIZES)
def test_every_maze_fits_below_the_hud(rows: int, cols: int) -> None:
    """From the smallest to the biggest level, nothing leaves the window."""
    x, y = maze_origin(make_board(rows, cols))
    assert x >= 0
    assert x + cols * CELL <= WINDOW_WIDTH
    assert y >= HUD_HEIGHT
    assert y + rows * CELL <= WINDOW_HEIGHT


@pytest.mark.parametrize(("rows", "cols"), SIZES)
def test_the_maze_is_centred(rows: int, cols: int) -> None:
    """The space left on both sides differs by one pixel at most."""
    x, y = maze_origin(make_board(rows, cols))
    right = WINDOW_WIDTH - x - cols * CELL
    below = WINDOW_HEIGHT - y - rows * CELL
    assert abs(right - x) <= 1
    assert abs(below - (y - HUD_HEIGHT)) <= 1


def test_a_whole_cell_is_a_whole_number_of_sprites() -> None:
    """Cell (2, 3) is two sprites down and three to the right."""
    assert cell_to_pixels((10, 100), 2, 3) == (10 + 3 * CELL, 100 + 2 * CELL)


def test_a_place_between_two_cells_is_drawn_between_them() -> None:
    """Half a cell is half a sprite: this makes the movement smooth."""
    assert cell_to_pixels((0, 0), 0.0, 1.5) == (round(1.5 * CELL), 0)
    assert cell_to_pixels((0, 0), 0.25, 0.0) == (0, CELL // 4)
