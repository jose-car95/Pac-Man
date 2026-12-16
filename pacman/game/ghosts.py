"""The ghosts: their states and the way they move through the maze."""

import random

from pacman.game.contracts import GhostState
from pacman.game.geometry import squared_distance
from pacman.game.movement import OPPOSITE, GridMover
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Point, Position

FIRST_CHASE_SPEED = 2.5
"""Cells per second of a chasing ghost on the first level."""

TOP_CHASE_SPEED = 3.5
"""Cells per second of a chasing ghost from ``TOP_SPEED_LEVEL`` on."""

TOP_SPEED_LEVEL = 10
"""Number of the first level where the ghosts reach their top speed."""

EDIBLE_SPEED = 2.0
"""Cells per second of a ghost that can be eaten, on every level."""

START_FACING = Direction.UP
"""Where a ghost looks before its first step."""


def _chase_speed_of(level_index: int) -> float:
    """Say how fast the ghosts chase on a level.

    The speed grows by the same amount on each level, from the first one
    up to ``TOP_SPEED_LEVEL``, and then it stays at the top.

    Args:
        level_index: Position of the level, 0 for the first one.

    Returns:
        The speed in cells per second.
    """
    share = min(level_index / (TOP_SPEED_LEVEL - 1), 1.0)
    return FIRST_CHASE_SPEED + share * (TOP_CHASE_SPEED - FIRST_CHASE_SPEED)


class Ghost:
    """A ghost that chases the player, runs away or waits to come back.

    It decides where to go one cell ahead, each time it starts a step: it
    never goes back the way it came, except in a dead end. While it chases
    it goes towards a target cell and while it is edible it goes away from
    the player. When two ways are equally good it picks one with its own
    random generator. An eaten ghost goes to its corner at once and stays
    out of play until ``respawn_time`` seconds have passed. It chases
    faster on the later levels.
    """

    def __init__(
        self,
        board: Board,
        corner: Position,
        respawn_time: float,
        rng: random.Random,
        level_index: int
    ) -> None:
        """Create a ghost that is chasing, stopped in its corner.

        Args:
            board: The maze to move on.
            corner: The corner where the ghost starts and comes back to.
            respawn_time: Seconds an eaten ghost waits in its corner.
            rng: Source of randomness, only for this ghost.
            level_index: Position of the level, 0 for the first one. It
                gives the chase speed.

        Raises:
            ValueError: If ``corner`` is not a cell that can be walked on.
        """
        self._board = board
        self._corner = corner
        self._respawn_time = respawn_time
        self._rng = rng
        self._chase_speed = _chase_speed_of(level_index)
        self._mover = GridMover(board, corner, self._chase_speed)
        self._state = GhostState.CHASING
        self._wait = 0.0
        self._frightened_seen = False
        self._plan: tuple[Position, Direction | None] | None = None
        self._facing = START_FACING

    @property
    def state(self) -> GhostState:
        """What the ghost is doing."""
        return self._state

    @property
    def point(self) -> Point:
        """Exact place of the ghost."""
        return self._mover.point

    @property
    def cell(self) -> Position:
        """Cell the ghost stands on or is leaving."""
        return self._mover.cell

    @property
    def facing(self) -> Direction:
        """Where the ghost looks: its last direction, also when stopped."""
        return self._facing

    @property
    def edible(self) -> bool:
        """Whether the player can eat the ghost now."""
        return self._state is GhostState.EDIBLE

    @property
    def in_play(self) -> bool:
        """Whether the ghost is in the maze and can touch the player."""
        return self._state is not GhostState.EATEN

    def eat(self) -> None:
        """Send the ghost to its corner, out of play, to wait for its turn."""
        self._state = GhostState.EATEN
        self._wait = self._respawn_time
        self._go_home()

    def reset(self) -> None:
        """Put the ghost back in its corner, chasing, as at the start."""
        self._state = GhostState.CHASING
        self._mover.speed = self._chase_speed
        self._wait = 0.0
        self._frightened_seen = False
        self._go_home()

    def update(
        self,
        dt: float,
        target: Position,
        player: Position,
        frightened: bool
    ) -> None:
        """Let some time pass: change state if needed and move.

        Args:
            dt: Delta time, the seconds elapsed since the previous update.
            target: Cell the ghost goes towards while it chases.
            player: Cell of the player, which the ghost runs away from
                while it is edible.
            frightened: Whether the frightened mode is on. A ghost becomes
                edible when it starts, and chases again when it ends. One
                that comes back from being eaten is not edible until the
                mode starts again.

        Raises:
            ValueError: If ``dt`` is negative.
        """
        if dt < 0:
            raise ValueError("dt cannot be negative")
        self._follow_frightened(frightened)
        if self._state is GhostState.EATEN:
            self._wait -= dt
            if self._wait <= 0:
                self._state = GhostState.CHASING
                self._mover.speed = self._chase_speed
            return
        self._mover.update(dt, self._steer(target, player))
        if self._mover.direction is None:
            # In a dead end the mover stops. Asking again, with no time
            # passing, turns the ghost round in this same step.
            self._mover.update(0.0, self._steer(target, player))
        if self._mover.direction is not None:
            self._facing = self._mover.direction

    def _go_home(self) -> None:
        """Put the ghost in its corner, facing up, with no route planned."""
        self._mover.place(self._corner)
        self._plan = None
        self._facing = START_FACING

    def _follow_frightened(self, frightened: bool) -> None:
        """Change between chasing and edible when the mode starts or ends.

        Args:
            frightened: Whether the frightened mode is on.
        """
        if (
            frightened
            and not self._frightened_seen
            and self._state is GhostState.CHASING
        ):
            self._state = GhostState.EDIBLE
            self._mover.speed = EDIBLE_SPEED
        elif not frightened and self._state is GhostState.EDIBLE:
            self._state = GhostState.CHASING
            self._mover.speed = self._chase_speed
        self._frightened_seen = frightened

    def _steer(self, target: Position, player: Position) -> Direction | None:
        """Choose the direction to ask the mover for.

        The choice is made for the cell where the current step ends, and it
        is kept until the ghost gets there, so the random generator is used
        once for each cell and not once for each update.

        Args:
            target: Cell the ghost goes towards while it chases.
            player: Cell of the player.

        Returns:
            The direction to ask for, or None if nothing must be asked. In
            a dead end nothing is asked: the mover would turn back in the
            middle of the step, and the ghost turns at the end of it.
        """
        heading = self._mover.direction
        ahead = self._mover.cell
        if heading is not None:
            ahead = ahead.moved(heading)
        if self._plan is None or self._plan[0] != ahead:
            self._plan = (ahead, self._choose(ahead, heading, target, player))
        direction = self._plan[1]
        if heading is not None and direction is OPPOSITE[heading]:
            return None
        return direction

    def _choose(
        self,
        cell: Position,
        heading: Direction | None,
        target: Position,
        player: Position
    ) -> Direction | None:
        """Pick the best way out of a cell.

        Args:
            cell: The cell to leave.
            heading: Direction the ghost arrives in, or None if it is
                stopped.
            target: Cell the ghost goes towards while it chases.
            player: Cell of the player.

        Returns:
            The direction that gets closest to the target (chasing) or
            furthest from the player (edible). Going back is only possible
            if there is no other way. None if there is no way at all.
        """
        options = [
            direction
            for direction in Direction
            if self._board.can_move(cell, direction)
        ]
        if heading is not None:
            forward = [
                direction
                for direction in options
                if direction is not OPPOSITE[heading]
            ]
            options = forward or options
        if not options:
            return None
        if self._state is GhostState.EDIBLE:
            scores = {
                direction: -squared_distance(cell.moved(direction), player)
                for direction in options
            }
        else:
            scores = {
                direction: squared_distance(cell.moved(direction), target)
                for direction in options
            }
        best = min(scores.values())
        ties = [
            direction for direction in options if scores[direction] == best
        ]
        if len(ties) == 1:
            return ties[0]
        return self._rng.choice(ties)
