"""The dots of a maze: where the pacgums go and how they are eaten."""

import random

from pacman.game.events import PacgumEaten, SuperPacgumEaten
from pacman.maze.contracts import Board
from pacman.shared.types import Position


def _by_row_then_col(cell: Position) -> tuple[int, int]:
    """Sort key that puts the cells in reading order."""
    return (cell.row, cell.col)


def place_pacgums(
    board: Board, count: int | None, rng: random.Random
) -> frozenset[Position]:
    """Choose the cells that get a pacgum.

    The corners, where the super-pacgums go, and the start cell of the
    player never get one.

    Args:
        board: The maze of the level.
        count: How many pacgums to place, or None to place one in every
            corridor. If it is more than the cells available, every
            available cell gets one.
        rng: Source of randomness. The same seed gives the same cells.

    Returns:
        The cells with a pacgum.
    """
    excluded = {board.start_cell, *board.corners()}
    candidates = sorted(
        board.walkable_cells() - excluded, key=_by_row_then_col
    )
    if count is None or count >= len(candidates):
        return frozenset(candidates)
    return frozenset(rng.sample(candidates, count))


class PacgumField:
    """The pacgums and super-pacgums that are left in a maze.

    The super-pacgums are in the four corners. A level is cleared when no
    pacgum is left; the super-pacgums are not needed to win it.
    """

    def __init__(
        self, board: Board, count: int | None, rng: random.Random
    ) -> None:
        """Place the dots on a maze.

        Args:
            board: The maze of the level.
            count: How many pacgums to place, or None for one in every
                corridor (see ``place_pacgums``).
            rng: Source of randomness for the place of the pacgums.
        """
        self._pacgums = set(place_pacgums(board, count, rng))
        self._super_pacgums = set(board.corners())

    @property
    def pacgums(self) -> frozenset[Position]:
        """Cells that still have a pacgum."""
        return frozenset(self._pacgums)

    @property
    def super_pacgums(self) -> frozenset[Position]:
        """Cells that still have a super-pacgum."""
        return frozenset(self._super_pacgums)

    @property
    def cleared(self) -> bool:
        """Whether no pacgum is left."""
        return not self._pacgums

    def eat(self, cell: Position) -> PacgumEaten | SuperPacgumEaten | None:
        """Eat whatever is on a cell.

        Args:
            cell: The cell the player has reached.

        Returns:
            The event of what was eaten, or None if the cell had nothing.
        """
        if cell in self._pacgums:
            self._pacgums.remove(cell)
            return PacgumEaten(cell)
        if cell in self._super_pacgums:
            self._super_pacgums.remove(cell)
            return SuperPacgumEaten(cell)
        return None
