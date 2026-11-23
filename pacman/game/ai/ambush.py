"""The ambush: aim a few cells ahead of the player."""

from pacman.game.contracts import ChaseContext
from pacman.shared.types import Position

AHEAD = 4
"""Cells in front of the player that the ambush aims at."""


class AmbushChase:
    """Chase strategy that aims ahead of the player, inside the maze.

    The target is ``AHEAD`` cells in front of the player, in the direction
    the player is moving. If the player is stopped, the target is the
    player's own cell. A target outside the maze is moved to the nearest
    edge cell.
    """

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Choose the cell that is ahead of the player.

        Args:
            ghost: Cell of the ghost that is choosing.
            context: What the ghost can know about the game.

        Returns:
            A cell of the maze, ahead of the player or the player's cell.
        """
        player = context.player
        direction = context.player_direction
        if direction is None:
            return player
        row_step, col_step = direction.value
        row = player.row + row_step * AHEAD
        col = player.col + col_step * AHEAD
        board = context.board
        return Position(
            min(max(row, 0), board.rows - 1),
            min(max(col, 0), board.cols - 1)
        )
