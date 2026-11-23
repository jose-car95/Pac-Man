"""The unpredictable ghost: its target depends on another ghost."""

from pacman.game.contracts import ChaseContext
from pacman.shared.types import Position

PIVOT_AHEAD = 2
"""Cells in front of the player where the pivot point is."""

BLINKY_INDEX = 0
"""Position of Blinky in ``ChaseContext.ghosts``, the first ghost."""


class UnpredictableChase:
    """Chase strategy that reflects Blinky's place across a point ahead.

    A pivot point is ``PIVOT_AHEAD`` cells in front of the player. The
    target is the point on the other side of the pivot, as far from Blinky
    as the pivot is. It is hard to predict for the player, and it is always
    the same for the same positions. A target outside the maze is moved to
    the nearest edge cell.

    The ghost that uses this strategy is not Blinky, and Blinky must be the
    ghost at ``BLINKY_INDEX`` in the context.
    """

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Choose the cell that the ghost goes towards.

        Args:
            ghost: Cell of the ghost that is choosing.
            context: What the ghost can know about the game. Its ghosts
                must have Blinky at ``BLINKY_INDEX``.

        Returns:
            A cell of the maze, the reflection of Blinky across the pivot.
        """
        pivot = self._pivot(context)
        blinky = context.ghosts[BLINKY_INDEX]
        row = 2 * pivot.row - blinky.row
        col = 2 * pivot.col - blinky.col
        board = context.board
        return Position(
            min(max(row, 0), board.rows - 1),
            min(max(col, 0), board.cols - 1)
        )

    def _pivot(self, context: ChaseContext) -> Position:
        """Find the point that is ahead of the player.

        Args:
            context: What the ghost can know about the game.

        Returns:
            The cell ``PIVOT_AHEAD`` in front of the player, or the player's
            cell if the player is stopped.
        """
        player = context.player
        direction = context.player_direction
        if direction is None:
            return player
        row_step, col_step = direction.value
        return Position(
            player.row + row_step * PIVOT_AHEAD,
            player.col + col_step * PIVOT_AHEAD
        )
