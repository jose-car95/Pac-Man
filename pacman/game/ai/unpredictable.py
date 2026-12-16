"""The unpredictable ghost: its target depends on another ghost."""

from pacman.game.contracts import ChaseContext
from pacman.game.geometry import clamp_to_board
from pacman.shared.types import Position

PIVOT_AHEAD = 2
"""Cells in front of the player where the pivot point is."""

RED_GHOST_INDEX = 0
"""Position of the red ghost in ``ChaseContext.ghosts``, the first ghost."""


class UnpredictableChase:
    """Chase strategy that reflects the red ghost across a point ahead.

    A pivot point is ``PIVOT_AHEAD`` cells in front of the player. The
    target is the point on the other side of the pivot, as far from the
    red ghost as the pivot is. It is hard to predict for the player, and it
    is always the same for the same positions. A target outside the maze is
    moved to the nearest edge cell.

    The ghost that uses this strategy is not the red one, and the red ghost
    must be at ``RED_GHOST_INDEX`` in the context.
    """

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Choose the cell that the ghost goes towards.

        Args:
            ghost: Cell of the ghost that is choosing.
            context: What the ghost can know about the game. Its ghosts
                must have the red one at ``RED_GHOST_INDEX``.

        Returns:
            A cell of the maze, the reflection of the red ghost across
            the pivot.
        """
        pivot = self._pivot(context)
        red_ghost = context.ghosts[RED_GHOST_INDEX]
        row = 2 * pivot.row - red_ghost.row
        col = 2 * pivot.col - red_ghost.col
        return clamp_to_board(context.board, row, col)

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
