"""Tests for the GridBoard, built from small hand-written grids.

Wall bits: 1 = north, 2 = east, 4 = south, 8 = west. A cell with several
walls holds their sum, so 9 is north + west. 15 is a closed cell.
"""

from typing import Any

import pytest

from pacman.maze.board import GridBoard
from pacman.maze.errors import MazeProviderError
from pacman.shared.types import Position

# 3x3 with walls only on the border.
OPEN_3X3 = [
    [9, 1, 3],
    [8, 0, 2],
    [12, 4, 6],
]

# 3x3 with a closed cell in the middle, like a piece of the "42".
CLOSED_CENTRE = [
    [9, 5, 3],
    [10, 15, 10],
    [12, 5, 6],
]

# 3x3 with a closed top-left corner.
CLOSED_CORNER = [
    [15, 9, 3],
    [9, 0, 2],
    [12, 4, 6],
]


def open_grid(rows: int, cols: int) -> list[list[int]]:
    """Build a grid with walls only on its border.

    Args:
        rows: Number of rows.
        cols: Number of columns.

    Returns:
        The wall bits of a maze with no walls inside.
    """
    grid = []
    for row in range(rows):
        line = []
        for col in range(cols):
            value = 0
            if row == 0:
                value |= 1
            if col == cols - 1:
                value |= 2
            if row == rows - 1:
                value |= 4
            if col == 0:
                value |= 8
            line.append(value)
        grid.append(line)
    return grid


def test_board_knows_its_size() -> None:
    """Rows and columns are not mixed up on a grid that is not square."""
    board = GridBoard(open_grid(3, 5))
    assert board.rows == 3
    assert board.cols == 5


def test_every_cell_of_an_open_grid_is_walkable() -> None:
    """A grid without closed cells has all its cells walkable."""
    board = GridBoard(OPEN_3X3)
    assert isinstance(board.walkable_cells(), frozenset)
    assert len(board.walkable_cells()) == 9


def test_closed_cell_is_not_walkable() -> None:
    """A cell with a wall on every side cannot be walked on."""
    board = GridBoard(CLOSED_CENTRE)
    assert Position(1, 1) not in board.walkable_cells()
    assert len(board.walkable_cells()) == 8


def test_corners_are_in_the_documented_order() -> None:
    """Top-left, top-right, bottom-left and bottom-right."""
    board = GridBoard(open_grid(3, 5))
    assert board.corners() == (
        Position(0, 0),
        Position(0, 4),
        Position(2, 0),
        Position(2, 4),
    )


def test_start_cell_of_an_odd_grid_is_the_centre() -> None:
    """With an odd size the centre is a cell."""
    assert GridBoard(OPEN_3X3).start_cell == Position(1, 1)


def test_start_cell_of_a_rectangular_grid() -> None:
    """The centre uses the rows for the row and the columns for the column."""
    assert GridBoard(open_grid(3, 5)).start_cell == Position(1, 2)


def test_start_cell_of_an_even_grid_breaks_the_tie() -> None:
    """The four central cells are equally near: the lowest row and column."""
    assert GridBoard(open_grid(4, 4)).start_cell == Position(1, 1)
    assert GridBoard(open_grid(2, 2)).start_cell == Position(0, 0)


def test_start_cell_skips_a_closed_centre() -> None:
    """With a closed centre, the nearest open cell is used."""
    assert GridBoard(CLOSED_CENTRE).start_cell == Position(0, 1)


def test_board_does_not_change_if_the_grid_given_does() -> None:
    """The board keeps its own copy of the grid."""
    grid = open_grid(3, 3)
    board = GridBoard(grid)
    grid[1][1] = 15
    assert Position(1, 1) in board.walkable_cells()


@pytest.mark.parametrize(
    ("grid", "message"),
    [
        ([], "empty"),
        ([[]], "empty"),
        ([[9, 3], [12]], "different lengths"),
        ([[9, 16], [12, 6]], "invalid wall value 16"),
        ([[9, -1], [12, 6]], "invalid wall value -1"),
        ([[9, True], [12, 6]], "invalid wall value True"),
        ([[9, "1"], [12, 6]], "invalid wall value '1'"),
        ([[9, 3], 12], "not a list"),
    ],
)
def test_invalid_grid_raises_maze_provider_error(
    grid: Any, message: str
) -> None:
    """A grid that is not valid is rejected with a clear message."""
    with pytest.raises(MazeProviderError, match=message):
        GridBoard(grid)


def test_closed_corner_raises_maze_provider_error() -> None:
    """The four corners must be open cells."""
    with pytest.raises(MazeProviderError, match="corner at row 0, column 0"):
        GridBoard(CLOSED_CORNER)
