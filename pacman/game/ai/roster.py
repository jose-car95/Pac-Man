"""Which chase strategy each ghost uses, in the order of the corners.

The order is the one of ``Board.corners()``: top-left, top-right,
bottom-left and bottom-right. Two strategies rely on it:
``UnpredictableChase`` reads the red ghost as the first one, and
``ShyChase`` goes home to the bottom-left corner.
"""

from pacman.game.ai.ambush import AmbushChase
from pacman.game.ai.direct import DirectChase
from pacman.game.ai.shy import ShyChase
from pacman.game.ai.unpredictable import UnpredictableChase
from pacman.game.contracts import ChaseStrategy


def chase_strategies() -> tuple[ChaseStrategy, ...]:
    """Return a new strategy for each ghost, in corner order.

    Returns:
        The red (direct), pink (ambush), orange (shy) and cyan
        (unpredictable) ghosts.
    """
    return (
        DirectChase(),
        AmbushChase(),
        ShyChase(),
        UnpredictableChase()
    )
