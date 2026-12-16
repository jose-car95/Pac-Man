"""Small types shared by every layer.

This module imports nothing from the rest of the project, so any layer
can use it without breaking the dependency rule.
"""

from dataclasses import dataclass
from enum import Enum


class Direction(Enum):
    """A movement direction on the maze grid.

    The value of each member is the ``(row_delta, col_delta)`` that a
    step in that direction adds to a position. Rows grow downwards, like
    on the screen.
    """

    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)


@dataclass(frozen=True, order=True)
class Position:
    """A cell of the maze grid.

    Cells compare by row first, then by column, so ``sorted()`` gives them
    in reading order.

    Attributes:
        row: Row index, starting at 0 on the top row.
        col: Column index, starting at 0 on the left column.
    """

    row: int
    col: int

    def moved(self, direction: Direction) -> "Position":
        """Return the neighbouring cell in the given direction.

        This does not check walls or grid limits; that is the job of
        the board.

        Args:
            direction: The direction of the step.

        Returns:
            A new position one cell away from this one.
        """
        row_delta, col_delta = direction.value
        return Position(self.row + row_delta, self.col + col_delta)


@dataclass(frozen=True)
class Point:
    """An exact place in the maze, with decimals between two cells.

    Attributes:
        row: Row, where a whole number is the centre of a cell.
        col: Column, where a whole number is the centre of a cell.
    """

    row: float
    col: float
