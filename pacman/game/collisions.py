"""What happens when the player and the ghosts meet."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from pacman.game.contracts import GhostBody
from pacman.game.events import GhostEaten
from pacman.game.movement import Point

COLLISION_RADIUS = 0.5
"""Distance, in cells, under which two entities are touching."""


@dataclass(frozen=True)
class CollisionResult:
    """What came out of the meetings of one moment.

    Attributes:
        eaten: One event for each edible ghost that the player ate.
        player_hit: True if a ghost that is not edible touched the player.
    """

    eaten: tuple[GhostEaten, ...]
    player_hit: bool


def check_collisions(
    player: Point,
    ghosts: Sequence[GhostBody],
    radius: float = COLLISION_RADIUS
) -> CollisionResult:
    """Find which ghosts the player touches.

    The ghosts are checked in order. The ones that are not in play are
    skipped. After the first one that hits the player the check stops,
    because the player starts again anyway.

    Args:
        player: Exact place of the player.
        ghosts: The ghosts of the level.
        radius: Distance under which two entities are touching.

    Returns:
        The ghosts that were eaten and whether the player was hit.
    """
    eaten: list[GhostEaten] = []
    for ghost in ghosts:
        if not ghost.in_play:
            continue
        place = ghost.point
        distance = math.hypot(player.row - place.row, player.col - place.col)
        if distance >= radius:
            continue
        if not ghost.edible:
            return CollisionResult(tuple(eaten), True)
        eaten.append(GhostEaten(ghost.cell))
    return CollisionResult(tuple(eaten), False)
