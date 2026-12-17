"""Contracts of the game layer.

They say what the UI sees of the game and what the game needs from its
pieces.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from pacman.game.events import GameEvent
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Point, Position


class GhostState(Enum):
    """What a ghost is doing."""

    CHASING = "chasing"
    EDIBLE = "edible"
    EATEN = "eaten"


class Cheat(Enum):
    """A trick that helps to test the game."""

    INVINCIBLE = "invincible"
    SKIP_LEVEL = "skip level"
    FREEZE = "freeze"
    EXTRA_LIFE = "extra life"
    FAST = "fast"
    THROUGH_WALLS = "through walls"


class GhostBody(Protocol):
    """What the game needs to know about a ghost."""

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

    @property
    def in_play(self) -> bool:
        """Whether the ghost is in the maze and can touch the player."""
        ...


@dataclass(frozen=True)
class GhostView:
    """What the UI draws of one ghost.

    Attributes:
        point: Exact place of the ghost, with decimals between two cells.
        state: What the ghost is doing: chasing, edible or eaten.
        facing: Where the ghost looks, to choose its image.
    """

    point: Point
    state: GhostState
    facing: Direction


@dataclass(frozen=True)
class GameSnapshot:
    """Read-only photo of the game at one moment, used to draw a frame.

    Attributes:
        board: The maze of the current level.
        player: Cell of the player.
        player_direction: Direction the player is moving in, or None if it
            is stopped. Together with ``player_progress`` it says where
            between two cells the player is.
        player_progress: How far the player is from ``player`` to the next
            cell, from 0 to below 1.
        player_point: Exact place of the player, between two cells.
        ghosts: The ghosts, with their exact place and state.
        pacgums: Cells that still have a pacgum.
        super_pacgums: Cells that still have a super-pacgum.
        score: Points of the player.
        lives: Lives the player has left.
        level: Number of the current level.
        time_left: Seconds left to clear the level.
        cheats: The tricks that are on now. Skipping a level and getting
            a life are done once, so they never stay on.
        cheated: True once any trick has been used in this game, even if
            it was turned off later.
    """

    board: Board
    player: Position
    player_direction: Direction | None
    player_progress: float
    player_point: Point
    ghosts: tuple[GhostView, ...]
    pacgums: frozenset[Position]
    super_pacgums: frozenset[Position]
    score: int
    lives: int
    level: int
    time_left: float
    cheats: frozenset[Cheat] = frozenset()
    cheated: bool = False


@dataclass(frozen=True)
class ChaseContext:
    """What a ghost can know about the game to choose where to go.

    Attributes:
        board: The maze of the current level.
        player: Cell of the player.
        player_direction: Direction the player is moving in, or None if it
            is stopped.
        ghosts: Cells of all the ghosts.
    """

    board: Board
    player: Position
    player_direction: Direction | None
    ghosts: tuple[Position, ...]


class ChaseStrategy(Protocol):
    """The way of chasing of a ghost: it only says where to go."""

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Choose the cell that the ghost goes towards while it chases.

        Args:
            ghost: Cell of the ghost that is choosing.
            context: What the ghost can know about the game.

        Returns:
            The target cell. The ghost finds the way there by itself.
        """
        ...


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

    def pause(self) -> None:
        """Stop the game and the level timer until ``resume`` is called."""
        ...

    def resume(self) -> None:
        """Continue a paused game."""
        ...

    def use_cheat(self, cheat: Cheat) -> None:
        """Use a trick of the cheat mode.

        The tricks that stay on are turned on, or off if they were on. The
        others happen once: a level is skipped on the next update, and a
        life is given at once. After the game has ended, nothing happens.

        Args:
            cheat: The trick to use.
        """
        ...

    def snapshot(self) -> GameSnapshot:
        """Return the current state of the game, for drawing.

        Returns:
            A read-only copy of the state: changing it does not change the
            game.
        """
        ...
