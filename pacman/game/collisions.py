"""What happens when the player and the ghosts meet."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from pacman.game.events import GhostEaten
from pacman.game.movement import Point
from pacman.shared.types import Position

COLLISION_RADIUS = 0.5
"""Distance, in cells, under which two entities are touching."""


class GhostBody(Protocol):
    """What the collisions need to know about a ghost."""

    @property
    def point(self) -> Point:
        """Exact place of the ghost."""
        ...

    @property
    def cell(self) -> Position:
        """Cell the ghost stands on or is leaving."""
        ...

    @property
    def edible(self) -> bool:
        """Whether the player can eat the ghost now."""
        ...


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

    The ghosts are checked in order. After the first one that hits the
    player the check stops, because the player starts again anyway.

    Args:
        player: Exact place of the player.
        ghosts: The ghosts of the level.
        radius: Distance under which two entities are touching.

    Returns:
        The ghosts that were eaten and whether the player was hit.
    """
    eaten: list[GhostEaten] = []
    for ghost in ghosts:
        place = ghost.point
        distance = math.hypot(player.row - place.row, player.col - place.col)
        if distance >= radius:
            continue
        if not ghost.edible:
            return CollisionResult(tuple(eaten), True)
        eaten.append(GhostEaten(ghost.cell))
    return CollisionResult(tuple(eaten), False)
