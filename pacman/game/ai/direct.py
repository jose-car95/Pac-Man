"""The simplest way of chasing: go straight for the player."""

from pacman.game.contracts import ChaseContext
from pacman.shared.types import Position


class DirectChase:
    """Chase strategy that always targets the cell of the player."""

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Choose the cell of the player as the target.

        Args:
            ghost: Cell of the ghost that is choosing.
            context: What the ghost can know about the game.

        Returns:
            The cell where the player is.
        """
        return context.player
