"""The lives of the player."""

from pacman.game.events import GameEvent, GameOver, LifeLost


class Lives:
    """Lives that the player has left."""

    def __init__(self, count: int) -> None:
        """Create the lives.

        Args:
            count: Lives the player starts with. It must be at least 1.

        Raises:
            ValueError: If ``count`` is less than 1.
        """
        if count < 1:
            raise ValueError("count must be at least 1")
        self._remaining = count

    @property
    def remaining(self) -> int:
        """Lives the player has left."""
        return self._remaining

    def add(self) -> None:
        """Give the player one more life."""
        self._remaining += 1

    def lose(self) -> list[GameEvent]:
        """Take one life away.

        Returns:
            ``LifeLost`` with the lives left. When there are none left,
            ``GameOver`` comes after it.

        Raises:
            ValueError: If there were no lives left already.
        """
        if self._remaining == 0:
            raise ValueError("there are no lives left")
        self._remaining -= 1
        events: list[GameEvent] = [LifeLost(self._remaining)]
        if self._remaining == 0:
            events.append(GameOver())
        return events
