"""The maze grid of the game, built from the wall bits of the generator."""

from collections import deque
from collections.abc import Sequence
from enum import IntFlag

from pacman.maze.errors import MazeProviderError
from pacman.shared.types import Direction, Position


class Wall(IntFlag):
    """The sides of a cell that can have a wall.

    Each member is one bit, so the walls of a cell are stored in a single
    number: a cell with a wall on the north and on the west side is
    ``Wall.NORTH | Wall.WEST``, which is 9.
    """

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


CLOSED = Wall.NORTH | Wall.EAST | Wall.SOUTH | Wall.WEST
"""A cell with a wall on every side. It cannot be walked on."""


WALL_OF_DIRECTION = {
    Direction.UP: Wall.NORTH,
    Direction.DOWN: Wall.SOUTH,
    Direction.LEFT: Wall.WEST,
    Direction.RIGHT: Wall.EAST
}
"""The wall that blocks a step in each direction."""


def _copy_walls(
    walls: Sequence[Sequence[int]]
) -> tuple[tuple[int, ...], ...]:
    """Check the grid of wall bits and copy it.

    Args:
        walls: Wall bits, indexed ``walls[row][col]``.

    Returns:
        The same values as a tuple of tuples, which cannot be changed.

    Raises:
        MazeProviderError: If the grid is empty, its rows have different
            lengths or a value is not an integer from 0 to 15.
    """
    rows = []
    for row_index, row in enumerate(walls):
        if not isinstance(row, (list, tuple)):
            raise MazeProviderError(
                f"Row {row_index} of the maze grid is not a list"
            )
        for col_index, value in enumerate(row):
            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or not 0 <= value <= CLOSED
            ):
                raise MazeProviderError(
                    f"Cell ({row_index}, {col_index}) of the maze grid has "
                    f"the invalid wall value {value!r}"
                )
        rows.append(tuple(row))
    if not rows or not rows[0]:
        raise MazeProviderError("The maze grid is empty")
    if any(len(row) != len(rows[0]) for row in rows):
        raise MazeProviderError(
            "The rows of the maze grid have different lengths"
        )
    return tuple(rows)


class GridBoard:
    """A read-only maze, stored as a grid of wall bits.

    A cell with a wall on every side (the cells of the "42" pattern of the
    generator) cannot be walked on. All the other cells can.
    """

    def __init__(self, walls: Sequence[Sequence[int]]) -> None:
        """Build the board from a grid of wall bits.

        Args:
            walls: Wall bits, indexed ``walls[row][col]``. Each value is
                the sum of the ``Wall`` members closed in that cell.

        Raises:
            MazeProviderError: If the grid is not valid, or if one of the
                four corners is not a cell that can be walked on.
        """
        self._walls = _copy_walls(walls)
        self._rows = len(self._walls)
        self._cols = len(self._walls[0])
        self._walkable = frozenset(
            Position(row, col)
            for row in range(self._rows)
            for col in range(self._cols)
            if self._walls[row][col] != CLOSED
        )
        for corner in self.corners():
            if corner not in self._walkable:
                raise MazeProviderError(
                    f"The corner at row {corner.row}, column {corner.col} "
                    "is not an open cell"
                )
        self._check_walls_agree()
        self._start_cell = self._find_start_cell()
        self._check_all_cells_connected()

    @property
    def rows(self) -> int:
        """Number of rows of the grid."""
        return self._rows

    @property
    def cols(self) -> int:
        """Number of columns of the grid."""
        return self._cols

    @property
    def start_cell(self) -> Position:
        """Cell where the player starts."""
        return self._start_cell

    def walkable_cells(self) -> frozenset[Position]:
        """Return every cell that can be walked on.

        Returns:
            The cells that are not closed on all four sides.
        """
        return self._walkable

    def can_move(self, position: Position, direction: Direction) -> bool:
        """Tell whether a step from a cell is allowed.

        Args:
            position: The cell the step starts from.
            direction: The direction of the step.

        Returns:
            True if the step starts and ends on walkable cells and there
            is no wall on that side of the starting cell. False otherwise,
            also when a cell is outside the grid.
        """
        if position not in self._walkable:
            return False
        if position.moved(direction) not in self._walkable:
            return False
        walls = self._walls[position.row][position.col]
        return not walls & WALL_OF_DIRECTION[direction]

    def corners(self) -> tuple[Position, Position, Position, Position]:
        """Return the four corners of the grid.

        Returns:
            The corners in this order: top-left, top-right, bottom-left
            and bottom-right.
        """
        last_row = self._rows - 1
        last_col = self._cols - 1
        return (
            Position(0, 0),
            Position(0, last_col),
            Position(last_row, 0),
            Position(last_row, last_col)
        )

    def _check_walls_agree(self) -> None:
        """Check that two neighbouring cells agree about the wall between them.

        Raises:
            MazeProviderError: If a cell has a wall on one side and its
                neighbour has no wall on the opposite side, or the other way
                round.
        """
        for row in range(self._rows):
            for col in range(self._cols):
                walls = self._walls[row][col]
                if col + 1 < self._cols:
                    east = bool(walls & Wall.EAST)
                    west = bool(self._walls[row][col + 1] & Wall.WEST)
                    if east != west:
                        raise MazeProviderError(
                            f"Cells ({row}, {col}) and ({row}, {col + 1}) "
                            "disagree about the wall between them"
                        )
                if row + 1 < self._rows:
                    south = bool(walls & Wall.SOUTH)
                    north = bool(self._walls[row + 1][col] & Wall.NORTH)
                    if south != north:
                        raise MazeProviderError(
                            f"Cells ({row}, {col}) and ({row + 1}, {col}) "
                            "disagree about the wall between them"
                        )

    def _find_start_cell(self) -> Position:
        """Find the walkable cell that is nearest to the centre.

        The distance is measured in a straight line to the centre of the
        grid. When several cells are equally near, the one with the lowest
        row wins and, after that, the one with the lowest column, so the
        same maze always gives the same cell.

        Returns:
            The cell where the player starts.
        """
        centre_row = (self._rows - 1) / 2
        centre_col = (self._cols - 1) / 2

        def distance_to_centre(cell: Position) -> tuple[float, int, int]:
            """Sort key: squared distance, then row, then column.

            Args:
                cell: A walkable cell.

            Returns:
                The squared distance to the centre, the row and the
                column, so ties are broken in reading order.
            """
            squared = (
                (cell.row - centre_row) ** 2 + (cell.col - centre_col) ** 2
            )
            return (squared, cell.row, cell.col)

        return min(self._walkable, key=distance_to_centre)

    def _check_all_cells_connected(self) -> None:
        """Check that every walkable cell can be reached from the start cell.

        It walks the maze with a breadth-first search (BFS): first the cells
        next to the start cell, then the ones next to those, and so on.

        Raises:
            MazeProviderError: If some walkable cell cannot be reached.
        """
        start = self._start_cell
        reached = {start}
        pending = deque([start])
        while pending:
            cell = pending.popleft()
            for direction in Direction:
                neighbour = cell.moved(direction)
                if neighbour not in reached and self.can_move(cell, direction):
                    reached.add(neighbour)
                    pending.append(neighbour)
        missing = self._walkable - reached
        if missing:
            raise MazeProviderError(
                f"{len(missing)} cells of the maze cannot be reached"
            )
