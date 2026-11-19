"""The time the ghosts stay edible after a super-pacgum."""


class FrightenedTimer:
    """Counts down the time of the frightened mode of the ghosts.

    The ghosts are edible while ``active`` is true.
    """

    def __init__(self, duration: float) -> None:
        """Create a timer that is not running.

        Args:
            duration: Seconds that the mode lasts. It must be above 0.

        Raises:
            ValueError: If ``duration`` is not above 0.
        """
        if duration <= 0:
            raise ValueError("duration must be above 0")
        self._duration = duration
        self._time_left = 0.0

    @property
    def active(self) -> bool:
        """Whether the ghosts are edible now."""
        return self._time_left > 0

    @property
    def time_left(self) -> float:
        """Seconds left of the mode, or 0 if it is not running."""
        return self._time_left

    def start(self) -> None:
        """Start the mode, or start it again if it was already running."""
        self._time_left = self._duration

    def stop(self) -> None:
        """End the mode at once."""
        self._time_left = 0.0

    def update(self, dt: float) -> None:
        """Let some time pass.

        Args:
            dt: Delta time, the seconds elapsed since the previous update.

        Raises:
            ValueError: If ``dt`` is negative.
        """
        if dt < 0:
            raise ValueError("dt cannot be negative")
        self._time_left = max(0.0, self._time_left - dt)
