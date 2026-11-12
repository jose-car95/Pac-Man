"""Contracts of the game layer: how the UI talks to the game rules."""

from dataclasses import dataclass
from typing import Protocol

from pacman.game.events import GameEvent
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Position


@dataclass(frozen=True)
class GameSnapshot:
    """Read-only photo of the game at one moment, used to draw a frame.

    Attributes:
        board: The maze of the current level.
        player: Cell of the player.
        ghosts: Cells of the ghosts.
        pacgums: Cells that still have a pacgum.
        super_pacgums: Cells that still have a super-pacgum.
        score: Points of the player.
        lives: Lives the player has left.
        level: Number of the current level.
        time_left: Seconds left to clear the level.
    """

    board: Board
    player: Position
    ghosts: tuple[Position, ...]
    pacgums: frozenset[Position]
    super_pacgums: frozenset[Position]
    score: int
    lives: int
    level: int
    time_left: float


class GameSession(Protocol):
    """A running game: the rules, seen from the UI."""

    def update(
        self, dt: float, action: Direction | None
    ) -> list[GameEvent]:
        """Advance the game and report what happened.

        Args:
            dt: Delta time, the seconds elapsed since the previous update.
            action: Direction the player asks for, or None if the player
                is not pressing any direction.

        Returns:
            The events that happened during this update, in order.
        """
        ...

    def snapshot(self) -> GameSnapshot:
        """Return the current state of the game, for drawing."""
        ...
