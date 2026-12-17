"""A running game: the pieces of the rules working together."""

import logging
import random

from pacman.config.models import GameConfig
from pacman.config.validator import MAX_SEED
from pacman.game.ai.roster import chase_strategies
from pacman.game.collisions import check_collisions
from pacman.game.contracts import (
    ChaseContext,
    ChaseStrategy,
    Cheat,
    GameSnapshot,
    GhostView
)
from pacman.game.events import GameEvent, LevelWon, SuperPacgumEaten, Victory
from pacman.game.frightened import FrightenedTimer
from pacman.game.ghosts import Ghost
from pacman.game.lives import Lives
from pacman.game.movement import GridMover
from pacman.game.pacgums import PacgumField
from pacman.game.scoring import ScoreCounter
from pacman.maze.contracts import Board, MazeProvider
from pacman.shared.types import Direction, Position

logger = logging.getLogger(__name__)

PLAYER_SPEED = 4.0
"""Cells that the player crosses in one second."""

FAST_FACTOR = 1.5
"""How many times faster the player is with the ``FAST`` cheat."""

MAX_DT = 0.05
"""Longest period, in seconds, that one update moves the game forward."""


class Session:
    """A game from the first level to its end.

    It builds each level, moves the player, and connects the pieces of the
    rules: the pacgums, the score, the frightened mode, the collisions and
    the lives. The game ends with ``GameOver`` when the lives run out, or
    with ``Victory`` when the last level is cleared. After that, ``update``
    does nothing.

    The first level uses the maze seed of the config. The next ones use a
    random seed, and every level writes its seed in the log.
    """

    def __init__(
        self,
        config: GameConfig,
        provider: MazeProvider,
        level_seeds: random.Random | None = None
    ) -> None:
        """Start a game on its first level.

        Args:
            config: The settings of the game.
            provider: Where the mazes come from.
            level_seeds: Source of the maze seeds after the first level.
                When None, a new one that is different in each game.
        """
        self._config = config
        self._provider = provider
        self._chasers: tuple[ChaseStrategy, ...] = chase_strategies()
        # Filled by _load_level at the start of each level.
        self._board: Board
        self._player: GridMover
        self._pacgums: PacgumField
        self._seed: int
        self._time_left: float
        self._ghosts: list[Ghost]
        self._rng = random.Random(config.seed)
        if level_seeds is None:
            level_seeds = random.Random()
        self._level_seeds = level_seeds
        self._score = ScoreCounter(config)
        self._lives = Lives(config.lives)
        self._frightened = FrightenedTimer(config.frightened_time)
        self._index = 0
        self._paused = False
        self._finished = False
        self._cheats: set[Cheat] = set()
        self._cheated = False
        self._skip_requested = False
        self._load_level(config.seed)

    def update(self, dt: float, action: Direction | None) -> list[GameEvent]:
        """Advance the game and report what happened.

        Args:
            dt: Delta time, the seconds elapsed since the previous update.
                A long one is cut to ``MAX_DT``, so that nobody goes
                through another one between two checks.
            action: Direction the player asks for, or None if the player
                is not pressing any direction.

        Returns:
            The events that happened during this update, in order. It is
            empty while the game is paused or after it has ended.

        Raises:
            ValueError: If ``dt`` is negative.
        """
        if dt < 0:
            raise ValueError("dt cannot be negative")
        if self._paused or self._finished:
            return []
        if self._skip_requested:
            self._skip_requested = False
            return self._finish_level()
        dt = min(dt, MAX_DT)
        events = self._move_player(dt, action)
        self._frightened.update(dt)
        if Cheat.FREEZE not in self._cheats:
            self._move_ghosts(dt)
        result = check_collisions(self._player.point, self._ghosts)
        for ghost_eaten in result.eaten:
            self._eat_ghost_at(ghost_eaten.position)
        events.extend(result.eaten)
        events.extend(self._end_of_step(dt, result.player_hit))
        for event in events:
            self._score.apply(event)
        return events

    def pause(self) -> None:
        """Stop the game and the level timer until ``resume`` is called."""
        self._paused = True

    def resume(self) -> None:
        """Continue a paused game."""
        self._paused = False

    def use_cheat(self, cheat: Cheat) -> None:
        """Use a trick of the cheat mode.

        The tricks that stay on are turned on, or off if they were on. A
        level is skipped on the next update, and a life is given at once.
        Once any trick has been used, the game counts as cheated for good.
        After the game has ended, nothing happens.

        Args:
            cheat: The trick to use.
        """
        if self._finished:
            return
        self._cheated = True
        if cheat is Cheat.EXTRA_LIFE:
            self._lives.add()
        elif cheat is Cheat.SKIP_LEVEL:
            self._skip_requested = True
        elif cheat in self._cheats:
            self._cheats.remove(cheat)
        else:
            self._cheats.add(cheat)
        self._apply_cheats_to_player()

    def snapshot(self) -> GameSnapshot:
        """Return the current state of the game, for drawing.

        Returns:
            A read-only copy of the state: changing it does not change the
            game.
        """
        return GameSnapshot(
            board=self._board,
            player=self._player.cell,
            player_direction=self._player.direction,
            player_progress=self._player.progress,
            player_point=self._player.point,
            ghosts=tuple(
                GhostView(ghost.point, ghost.state, ghost.facing)
                for ghost in self._ghosts
            ),
            pacgums=self._pacgums.pacgums,
            super_pacgums=self._pacgums.super_pacgums,
            score=self._score.value,
            lives=self._lives.remaining,
            level=self._index + 1,
            time_left=self._time_left,
            cheats=frozenset(self._cheats),
            cheated=self._cheated
        )

    def _load_level(self, seed: int) -> None:
        """Build the maze, the pacgums and the player of the current level.

        Args:
            seed: Seed of the maze.
        """
        level = self._config.levels[self._index]
        self._seed = seed
        logger.info(
            "level %d: maze seed %d, size %dx%d",
            self._index + 1, seed, level.width, level.height
        )
        self._board = self._provider.generate(level.height, level.width, seed)
        self._pacgums = PacgumField(
            self._board, self._config.pacgum, self._rng
        )
        self._player = GridMover(
            self._board, self._board.start_cell, PLAYER_SPEED
        )
        self._apply_cheats_to_player()
        self._frightened.stop()
        self._time_left = float(self._config.level_max_time)
        self._ghosts = [
            Ghost(
                self._board,
                corner,
                float(self._config.ghost_respawn_time),
                random.Random(self._rng.randrange(1, MAX_SEED)),
                self._index
            )
            for corner in self._board.corners()
        ]

    def _apply_cheats_to_player(self) -> None:
        """Give the player the speed and the walls of the cheats that are on.

        A new level builds a new player, so this is called again for it.
        """
        if Cheat.FAST in self._cheats:
            self._player.speed = PLAYER_SPEED * FAST_FACTOR
        else:
            self._player.speed = PLAYER_SPEED
        self._player.through_walls = Cheat.THROUGH_WALLS in self._cheats

    def _move_player(
        self, dt: float, action: Direction | None
    ) -> list[GameEvent]:
        """Move the player and eat the pacgums on its way.

        A super-pacgum makes the ghosts edible.

        Args:
            dt: Seconds of game time in this step.
            action: Direction the player asks for, or None.

        Returns:
            One event for each pacgum eaten, in order.
        """
        events: list[GameEvent] = []
        for cell in self._player.update(dt, action):
            eaten = self._pacgums.eat(cell)
            if eaten is not None:
                events.append(eaten)
                if isinstance(eaten, SuperPacgumEaten):
                    self._frightened.start()
        return events

    def _end_of_step(self, dt: float, player_hit: bool) -> list[GameEvent]:
        """Decide how the step ends: a life lost, a level won, or time.

        Being caught by a ghost is checked first, then the end of the
        pacgums, and only then the clock runs.

        Args:
            dt: Seconds of game time in this step.
            player_hit: Whether a ghost caught the player in this step.

        Returns:
            The events of a life lost or of the end of the level, or an
            empty list when the game just goes on.
        """
        if player_hit and Cheat.INVINCIBLE not in self._cheats:
            return self._lose_life(restart_level=False)
        if self._pacgums.cleared:
            return self._finish_level()
        self._time_left -= dt
        if self._time_left <= 0:
            return self._lose_life(restart_level=True)
        return []

    def _move_ghosts(self, dt: float) -> None:
        """Move every ghost towards its target, or away from the player.

        Args:
            dt: Delta time, the seconds elapsed since the previous update.
        """
        context = ChaseContext(
            board=self._board,
            player=self._player.cell,
            player_direction=self._player.direction,
            ghosts=tuple(ghost.cell for ghost in self._ghosts)
        )
        frightened = self._frightened.active
        for ghost, chaser in zip(self._ghosts, self._chasers):
            target = chaser.target(ghost.cell, context)
            ghost.update(dt, target, self._player.cell, frightened)

    def _eat_ghost_at(self, cell: Position) -> None:
        """Send to its corner the first edible ghost standing on a cell.

        Args:
            cell: Cell where the eaten ghost was, from the collision event.
        """
        for ghost in self._ghosts:
            if ghost.edible and ghost.cell == cell:
                ghost.eat()
                return

    def _lose_life(self, restart_level: bool) -> list[GameEvent]:
        """Take a life from the player and start again.

        Args:
            restart_level: True to build the level again (when the time ran
                out), False to only send the player to the start cell (when
                a ghost hit the player).

        Returns:
            ``LifeLost``, followed by ``GameOver`` if no lives are left.
        """
        events = self._lives.lose()
        if self._lives.remaining == 0:
            self._finished = True
        elif restart_level:
            self._load_level(self._seed)
        else:
            self._player.place(self._board.start_cell)
            self._frightened.stop()
            for ghost in self._ghosts:
                ghost.reset()
        return events

    def _finish_level(self) -> list[GameEvent]:
        """Go on to the next level, or win the game after the last one.

        Returns:
            ``LevelWon``, followed by ``Victory`` after the last level.
        """
        events: list[GameEvent] = [LevelWon(self._index + 1)]
        if self._index + 1 == len(self._config.levels):
            events.append(Victory())
            self._finished = True
        else:
            self._index += 1
            self._load_level(self._level_seeds.randrange(1, MAX_SEED))
        return events
