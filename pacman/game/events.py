"""Events reported by the game rules.

An event says that something has just happened. The UI reads them to react
(change screen, update the HUD) without asking the game all the time.
"""

from dataclasses import dataclass

from pacman.shared.types import Position


@dataclass(frozen=True)
class PacgumEaten:
    """The player ate a pacgum.

    Attributes:
        position: Cell where the pacgum was.
    """

    position: Position


@dataclass(frozen=True)
class SuperPacgumEaten:
    """The player ate a super-pacgum.

    Attributes:
        position: Cell where the super-pacgum was.
    """

    position: Position


@dataclass(frozen=True)
class GhostEaten:
    """The player ate a frightened ghost.

    Attributes:
        position: Cell where the ghost was eaten.
    """

    position: Position


@dataclass(frozen=True)
class LifeLost:
    """The player lost a life.

    Attributes:
        lives_left: Lives the player still has.
    """

    lives_left: int


@dataclass(frozen=True)
class LevelWon:
    """The player cleared a level.

    Attributes:
        level: Number of the level that was cleared.
    """

    level: int


@dataclass(frozen=True)
class GameOver:
    """The player has no lives left."""


@dataclass(frozen=True)
class Victory:
    """The player cleared the last level."""


GameEvent = (
    PacgumEaten
    | SuperPacgumEaten
    | GhostEaten
    | LifeLost
    | LevelWon
    | GameOver
    | Victory
)
