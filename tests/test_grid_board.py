"""Tests for the GridBoard, built from small hand-written grids.

Wall bits: 1 = north, 2 = east, 4 = south, 8 = west. A cell with several
walls holds their sum, so 9 is north + west. 15 is a closed cell.
"""

from typing import Any

import pytest

from pacman.maze.board import GridBoard
from pacman.maze.contracts import Board
from pacman.maze.errors import MazeProviderError
from pacman.shared.types import Direction, Position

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


def grid_with_wall_in_the_centre(
    wall: int, neighbour: Position, neighbour_wall: int
) -> list[list[int]]:
    """Build a 3x3 grid with one wall inside, next to the centre.

    Args:
        wall: Wall bit to close on the centre cell.
        neighbour: The cell on the other side of that wall.
        neighbour_wall: Wall bit to close on the neighbour, so both sides
            of the wall agree.

    Returns:
        The wall bits of the grid.
    """
    grid = open_grid(3, 3)
    grid[1][1] = wall
    grid[neighbour.row][neighbour.col] |= neighbour_wall
    return grid


def test_can_move_through_an_open_cell() -> None:
    """A cell with no walls lets the player go in the four directions."""
    board = GridBoard(OPEN_3X3)
    for direction in Direction:
        assert board.can_move(Position(1, 1), direction)


@pytest.mark.parametrize(
    ("blocked", "wall", "neighbour", "neighbour_wall"),
    [
        (Direction.UP, 1, Position(0, 1), 4),
        (Direction.DOWN, 4, Position(2, 1), 1),
        (Direction.LEFT, 8, Position(1, 0), 2),
        (Direction.RIGHT, 2, Position(1, 2), 8),
    ],
)
def test_a_wall_blocks_only_its_own_direction(
    blocked: Direction, wall: int, neighbour: Position, neighbour_wall: int
) -> None:
    """The wall on one side stops that step and none of the others."""
    grid = grid_with_wall_in_the_centre(wall, neighbour, neighbour_wall)
    board = GridBoard(grid)
    for direction in Direction:
        assert board.can_move(Position(1, 1), direction) is (
            direction != blocked
        )


@pytest.mark.parametrize(
    ("corner", "directions"),
    [
        (Position(0, 0), (Direction.UP, Direction.LEFT)),
        (Position(0, 2), (Direction.UP, Direction.RIGHT)),
        (Position(2, 0), (Direction.DOWN, Direction.LEFT)),
        (Position(2, 2), (Direction.DOWN, Direction.RIGHT)),
    ],
)
def test_cannot_leave_the_grid(
    corner: Position, directions: tuple[Direction, Direction]
) -> None:
    """A step out of the grid is not allowed."""
    board = GridBoard(OPEN_3X3)
    for direction in directions:
        assert not board.can_move(corner, direction)


@pytest.mark.parametrize("position", [Position(-1, 0), Position(5, 5)])
def test_cannot_start_a_step_outside_the_grid(position: Position) -> None:
    """A start cell that is not in the grid gives False, not an error."""
    board = GridBoard(OPEN_3X3)
    for direction in Direction:
        assert not board.can_move(position, direction)


def test_cannot_enter_or_leave_a_closed_cell() -> None:
    """A closed cell is not walkable, so no step goes into it or out of it."""
    board = GridBoard(CLOSED_CENTRE)
    assert not board.can_move(Position(0, 1), Direction.DOWN)
    for direction in Direction:
        assert not board.can_move(Position(1, 1), direction)


def test_grid_board_follows_the_board_contract() -> None:
    """A GridBoard can be used wherever a Board is expected."""
    board: Board = GridBoard(OPEN_3X3)
    assert board.rows == 3


def test_walls_that_agree_are_accepted() -> None:
    """The closed cell of the "42" has walls on its neighbours too."""
    assert GridBoard(CLOSED_CENTRE).rows == 3


@pytest.mark.parametrize(
    ("grid", "cells"),
    [
        # (0, 0) has an east wall, but (0, 1) has no west wall.
        ([[11, 1, 3], [8, 0, 2], [12, 4, 6]], r"\(0, 0\) and \(0, 1\)"),
        # (0, 0) has a south wall, but (1, 0) has no north wall.
        ([[13, 1, 3], [8, 0, 2], [12, 4, 6]], r"\(0, 0\) and \(1, 0\)"),
        # (1, 1) has no east wall, but (1, 2) has a west wall.
        ([[9, 1, 3], [8, 0, 10], [12, 4, 6]], r"\(1, 1\) and \(1, 2\)"),
        # (1, 1) has no south wall, but (2, 1) has a north wall.
        ([[9, 1, 3], [8, 0, 2], [12, 5, 6]], r"\(1, 1\) and \(2, 1\)"),
    ],
)
def test_walls_that_disagree_raise_maze_provider_error(
    grid: list[list[int]], cells: str
) -> None:
    """Two neighbours must agree about the wall between them."""
    with pytest.raises(MazeProviderError, match=f"{cells} disagree"):
        GridBoard(grid)


def test_separated_areas_raise_maze_provider_error() -> None:
    """A wall that cuts the maze in two leaves cells that cannot be reached."""
    grid = [
        [9, 3, 9, 3],
        [8, 2, 8, 2],
        [12, 6, 12, 6],
    ]
    with pytest.raises(MazeProviderError, match="cannot be reached"):
        GridBoard(grid)


def test_closed_cells_are_not_counted_as_unreachable() -> None:
    """The cells of the "42" are not walkable: nobody needs to reach them."""
    assert len(GridBoard(CLOSED_CENTRE).walkable_cells()) == 8
