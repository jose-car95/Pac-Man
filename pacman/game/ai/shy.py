"""The shy ghost: chases from afar, and goes home when close."""

from pacman.game.contracts import ChaseContext
from pacman.game.geometry import squared_distance
from pacman.shared.types import Position

SHY_DISTANCE = 8
"""Cells under which the shy ghost gives up chasing and goes home."""

SHY_CORNER_INDEX = 2
"""Corner of the shy ghost in ``Board.corners()``: bottom-left."""


class ShyChase:
    """Chase strategy that keeps its distance from the player.

    While the ghost is more than ``SHY_DISTANCE`` cells away from the
    player, it chases the player. Closer than that, it goes to its own
    corner, and it does so until the player moves away again.
    """

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Choose the cell that the ghost goes towards.

        Args:
            ghost: Cell of the ghost that is choosing.
            context: What the ghost can know about the game.

        Returns:
            The cell of the player when it is far away, or the ghost's own
            corner when the player is close.
        """
        far = SHY_DISTANCE * SHY_DISTANCE
        if squared_distance(ghost, context.player) > far:
            return context.player
        return context.board.corners()[SHY_CORNER_INDEX]
