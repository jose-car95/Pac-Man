"""The score of the player."""

from pacman.config.models import GameConfig
from pacman.game.events import (
    GameEvent,
    GhostEaten,
    PacgumEaten,
    SuperPacgumEaten
)


class ScoreCounter:
    """Points of the player. They only go up.

    The points of each kind of event come from the configuration.
    """

    def __init__(self, config: GameConfig) -> None:
        """Create a score of 0.

        Args:
            config: The settings that say how many points each thing gives.

        Raises:
            ValueError: If any of the points is negative, because then the
                score could go down.
        """
        points = (
            config.points_per_pacgum,
            config.points_per_super_pacgum,
            config.points_per_ghost
        )
        if min(points) < 0:
            raise ValueError("points cannot be negative")
        self._config = config
        self._value = 0

    @property
    def value(self) -> int:
        """Points of the player."""
        return self._value

    def apply(self, event: GameEvent) -> int:
        """Add the points that an event gives.

        Args:
            event: Something that happened in the game. The events that do
                not give points leave the score as it is.

        Returns:
            The points added.
        """
        if isinstance(event, PacgumEaten):
            points = self._config.points_per_pacgum
        elif isinstance(event, SuperPacgumEaten):
            points = self._config.points_per_super_pacgum
        elif isinstance(event, GhostEaten):
            points = self._config.points_per_ghost
        else:
            points = 0
        self._value += points
        return points
