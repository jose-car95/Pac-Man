"""Tests for the game session, played without graphics."""

import logging
import random
from dataclasses import replace

import pytest

from pacman.config.models import GameConfig, LevelConfig
from pacman.config.validator import build_config
from pacman.game.contracts import ChaseContext, Cheat, GameSession, GhostState
from pacman.game.events import (
    GameEvent,
    GameOver,
    GhostEaten,
    LevelWon,
    LifeLost,
    PacgumEaten,
    SuperPacgumEaten,
    Victory,
)
from pacman.game.ghosts import FIRST_CHASE_SPEED
from pacman.game.session import FAST_FACTOR, MAX_DT, PLAYER_SPEED, Session
from pacman.maze.board import GridBoard
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Position


class SealedBoard:
    """A 3x5 board: a corridor in the middle row, and four sealed corners.

    The corners are walkable, so the ghosts start there, but no step leads
    out of them. The ghosts stay in their corners and never reach the
    player. The real GridBoard refuses a maze with sealed cells, so this
    fake board is used instead.
    """

    rows = 3
    cols = 5
    start_cell = Position(1, 2)

    def __init__(self) -> None:
        """Build the cells of the board."""
        self._walkable = frozenset(
            [Position(1, 1), Position(1, 2), Position(1, 3)]
            + list(self.corners())
        )

    def can_move(self, position: Position, direction: Direction) -> bool:
        """Allow a step only into another walkable cell next to it."""
        return position.moved(direction) in self._walkable

    def walkable_cells(self) -> frozenset[Position]:
        """Return the corridor and the four corners."""
        return self._walkable

    def corners(self) -> tuple[Position, Position, Position, Position]:
        """Return the four corners."""
        return (
            Position(0, 0),
            Position(0, 4),
            Position(2, 0),
            Position(2, 4),
        )


SEALED_START = Position(1, 2)

# A 1x7 corridor: the ghosts start at the two ends and walk into the player.
CORRIDOR = [[13, 5, 5, 5, 5, 5, 7]]
CORRIDOR_START = Position(0, 3)

# A 3x3 maze with a wall between its start cell (1, 1) and (1, 0).
WALLED = [[9, 1, 3], [10, 8, 2], [12, 4, 6]]

CONFIG = GameConfig(levels=(LevelConfig(5, 3),))
STEP = 0.05

# Time for the player to cross one cell, and then two, with a small margin
# for the rounding to whole steps.
ONE_CELL = 1.25 / PLAYER_SPEED
TWO_CELLS = 2.25 / PLAYER_SPEED

# Time for a ghost of the first level to reach the player in CORRIDOR,
# which is three cells away, but not to hit the player a second time.
GHOST_ARRIVAL = 3.0 / FIRST_CHASE_SPEED


class FixedProvider:
    """A provider that always gives the same board and keeps the calls."""

    def __init__(self, board: Board) -> None:
        """Start with no calls.

        Args:
            board: The board to give.
        """
        self.board = board
        self.calls: list[tuple[int, int, int]] = []

    def generate(self, rows: int, cols: int, seed: int) -> Board:
        """Give the board and remember what was asked."""
        self.calls.append((rows, cols, seed))
        return self.board


def make_session(
    config: GameConfig = CONFIG, board: Board | None = None
) -> tuple[Session, FixedProvider]:
    """Build a session on a board.

    Args:
        config: Settings of the game.
        board: The board to play on. The sealed board when None.

    Returns:
        The session and the provider that gave its mazes.
    """
    provider = FixedProvider(board or SealedBoard())
    return Session(config, provider), provider


def play(
    session: Session, action: Direction | None, seconds: float
) -> list[GameEvent]:
    """Update the session in small steps and gather the events.

    Args:
        session: The game to play.
        action: Direction asked for in every step.
        seconds: How long to play.

    Returns:
        All the events, in order.
    """
    events: list[GameEvent] = []
    for _ in range(round(seconds / STEP)):
        events.extend(session.update(STEP, action))
    return events


def frighten(session: Session) -> None:
    """Start the frightened mode, as eating a super-pacgum would.

    In the test boards the player cannot reach a corner without meeting a
    ghost first, so the mode is started directly. The link between eating
    a super-pacgum and the mode is tested on its own, below.

    Args:
        session: The game whose ghosts become edible.
    """
    session._frightened.start()


def test_session_follows_the_game_session_contract() -> None:
    """The UI can use it wherever a GameSession is expected."""
    session: GameSession = make_session()[0]
    assert session.snapshot().level == 1


def test_game_starts_with_the_values_of_the_config() -> None:
    """The first snapshot shows a fresh level, with four ghosts in corners."""
    config = replace(CONFIG, lives=5, level_max_time=30)
    session, provider = make_session(config)
    snapshot = session.snapshot()
    assert snapshot.player == SEALED_START
    assert snapshot.player_direction is None
    assert snapshot.pacgums == {Position(1, 1), Position(1, 3)}
    assert snapshot.super_pacgums == {
        Position(0, 0),
        Position(0, 4),
        Position(2, 0),
        Position(2, 4),
    }
    assert (snapshot.score, snapshot.lives, snapshot.level) == (0, 5, 1)
    assert snapshot.time_left == 30
    assert not snapshot.paused
    rows = sorted(g.point.row for g in snapshot.ghosts)
    assert rows == [0.0, 0.0, 2.0, 2.0]
    assert all(g.state is GhostState.CHASING for g in snapshot.ghosts)
    assert all(g.facing is Direction.UP for g in snapshot.ghosts)
    assert provider.calls == [(3, 5, config.seed)]


def test_the_first_level_uses_the_seed_of_the_config() -> None:
    """The maze of level 1 can be reproduced from the config."""
    config = replace(CONFIG, seed=7)
    assert make_session(config)[1].calls == [(3, 5, 7)]


def test_negative_dt_is_rejected() -> None:
    """A negative period is a mistake of the caller."""
    with pytest.raises(ValueError, match="negative"):
        make_session()[0].update(-0.1, None)


def test_eating_a_pacgum_gives_points() -> None:
    """The player reaches a pacgum and the score goes up."""
    session = make_session()[0]
    events = play(session, Direction.LEFT, ONE_CELL)
    assert events == [PacgumEaten(Position(1, 1))]
    assert session.snapshot().score == 10
    assert Position(1, 1) not in session.snapshot().pacgums


def test_eating_a_super_pacgum_starts_the_frightened_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The first cell the player reaches gives a super-pacgum."""
    session = make_session()[0]

    def super_pacgum(cell: Position) -> SuperPacgumEaten:
        return SuperPacgumEaten(cell)

    monkeypatch.setattr(session._pacgums, "eat", super_pacgum)
    events = play(session, Direction.LEFT, ONE_CELL)
    assert SuperPacgumEaten(Position(1, 1)) in events
    assert all(g.state is GhostState.EDIBLE for g in session.snapshot().ghosts)


def test_the_frightened_mode_makes_every_ghost_edible() -> None:
    """When the mode starts, the ghosts become edible on the next step."""
    session = make_session()[0]
    frighten(session)
    session.update(STEP, None)
    assert all(g.state is GhostState.EDIBLE for g in session.snapshot().ghosts)


def test_frightened_mode_runs_out_and_ghosts_chase_again() -> None:
    """The mode ends after the time of the config."""
    config = replace(CONFIG, frightened_time=1, level_max_time=100)
    session = make_session(config)[0]
    frighten(session)
    play(session, None, 0.5)
    ghosts = session.snapshot().ghosts
    assert all(g.state is GhostState.EDIBLE for g in ghosts)
    play(session, None, 1.0)
    ghosts = session.snapshot().ghosts
    assert all(g.state is GhostState.CHASING for g in ghosts)


def test_snapshot_tells_where_the_player_is_between_two_cells() -> None:
    """Direction and progress allow a smooth drawing."""
    session = make_session()[0]
    play(session, Direction.LEFT, 0.05)
    snapshot = session.snapshot()
    assert snapshot.player == SEALED_START
    assert snapshot.player_direction is Direction.LEFT
    assert snapshot.player_progress == pytest.approx(0.05 * PLAYER_SPEED)


def test_a_long_dt_is_cut() -> None:
    """One update never moves the player more than MAX_DT worth."""
    session = make_session()[0]
    session.update(10.0, Direction.LEFT)
    progress = session.snapshot().player_progress
    assert progress == pytest.approx(MAX_DT * PLAYER_SPEED)


def test_a_normal_ghost_takes_a_life_and_sends_the_player_back() -> None:
    """A ghost that reaches the player costs a life, and the start is back."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    events = play(session, None, GHOST_ARRIVAL)
    assert events[0] == LifeLost(2)
    snapshot = session.snapshot()
    assert snapshot.lives == 2
    assert snapshot.player == CORRIDOR_START
    assert all(g.state is GhostState.CHASING for g in snapshot.ghosts)


def test_a_player_that_walks_into_an_edible_ghost_eats_it() -> None:
    """The player keeps the life and gets the points of the ghost."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    frighten(session)
    events = play(session, Direction.LEFT, 0.5)
    assert any(isinstance(event, GhostEaten) for event in events)
    assert LifeLost(2) not in events
    assert session.snapshot().score >= 200
    assert session.snapshot().lives == 3
    assert any(g.state is GhostState.EATEN for g in session.snapshot().ghosts)


def test_losing_the_last_life_is_game_over() -> None:
    """The game ends and nothing moves after that."""
    config = replace(CONFIG, lives=1)
    session = make_session(config, GridBoard(CORRIDOR))[0]
    events = play(session, None, GHOST_ARRIVAL)
    assert events == [LifeLost(0), GameOver()]
    assert session.update(STEP, Direction.LEFT) == []
    assert session.snapshot().lives == 0


def test_running_out_of_time_costs_a_life_and_restarts_the_level() -> None:
    """The maze is the same, the pacgums come back and the score stays."""
    config = replace(CONFIG, level_max_time=1)
    session, provider = make_session(config)
    play(session, Direction.LEFT, ONE_CELL)
    events = play(session, None, 1.0)
    assert events == [LifeLost(2)]
    snapshot = session.snapshot()
    assert snapshot.lives == 2
    assert snapshot.score == 10
    assert snapshot.player == SEALED_START
    assert snapshot.pacgums == {Position(1, 1), Position(1, 3)}
    played_before = round(ONE_CELL / STEP) * STEP
    assert snapshot.time_left == pytest.approx(1.0 - played_before)
    assert provider.calls == [(3, 5, config.seed)] * 2


def test_running_out_of_time_with_one_life_is_game_over() -> None:
    """The last life can also be lost by the clock."""
    config = replace(CONFIG, lives=1, level_max_time=1)
    session = make_session(config)[0]
    assert play(session, None, 1.2) == [LifeLost(0), GameOver()]


def test_the_timer_goes_down_while_playing() -> None:
    """The snapshot shows the time that is left."""
    config = replace(CONFIG, level_max_time=10)
    session = make_session(config)[0]
    play(session, None, 1.0)
    assert session.snapshot().time_left == pytest.approx(9.0)


def test_pause_stops_the_game_and_the_timer() -> None:
    """Nothing changes while paused, and it goes on after resuming."""
    session = make_session()[0]
    play(session, Direction.LEFT, 0.05)
    before = session.snapshot()
    session.pause()
    assert session.snapshot().paused
    assert play(session, Direction.LEFT, 1.0) == []
    assert replace(session.snapshot(), paused=False) == before
    session.resume()
    assert not session.snapshot().paused
    play(session, Direction.LEFT, 0.05)
    assert session.snapshot().player_progress > before.player_progress


def test_clearing_a_level_goes_on_to_the_next_one() -> None:
    """Score and lives are kept, and the new maze has a drawn seed."""
    config = replace(CONFIG, levels=(LevelConfig(5, 3), LevelConfig(5, 3)))
    session, provider = make_session(config)
    events = play(session, Direction.LEFT, ONE_CELL)
    events += play(session, Direction.RIGHT, TWO_CELLS)
    assert LevelWon(1) in events
    snapshot = session.snapshot()
    assert snapshot.level == 2
    assert snapshot.score == 20
    assert snapshot.lives == 3
    assert snapshot.player == SEALED_START
    assert snapshot.time_left == pytest.approx(config.level_max_time, abs=0.1)
    assert len(snapshot.pacgums) == 2
    assert len(provider.calls) == 2
    assert provider.calls[1][2] not in (0, config.seed)


def test_clearing_the_last_level_is_victory() -> None:
    """The game ends and nothing moves after that."""
    session = make_session()[0]
    events = play(session, Direction.LEFT, ONE_CELL)
    events += play(session, Direction.RIGHT, TWO_CELLS)
    assert events[-2:] == [LevelWon(1), Victory()]
    assert session.update(STEP, Direction.RIGHT) == []


TWO_LEVELS = replace(CONFIG, levels=(LevelConfig(5, 3),) * 2)


def maze_seeds(level_seeds: random.Random | None = None) -> list[int]:
    """Clear the first of two levels and give the maze seeds asked for.

    Args:
        level_seeds: Source of the seeds after the first level, or None to
            let the session choose its own.

    Returns:
        The seed of each of the two levels.
    """
    provider = FixedProvider(SealedBoard())
    session = Session(TWO_LEVELS, provider, level_seeds)
    play(session, Direction.LEFT, ONE_CELL)
    play(session, Direction.RIGHT, TWO_CELLS)
    assert session.snapshot().level == 2
    return [seed for _, _, seed in provider.calls]


def test_the_later_levels_are_different_in_each_game() -> None:
    """Only the first maze is the same in two games with one config."""
    first, second = maze_seeds(), maze_seeds()
    assert first[0] == second[0] == CONFIG.seed
    assert first[1] != second[1]


def test_the_source_of_the_level_seeds_can_be_given() -> None:
    """With the same source, the seeds are the same."""
    assert maze_seeds(random.Random(5)) == maze_seeds(random.Random(5))


def test_a_seed_of_the_log_is_a_valid_seed_for_the_config() -> None:
    """Writing it as ``seed`` gives back that maze, not the default one."""
    for number in range(200):
        seed = maze_seeds(random.Random(number))[1]
        assert build_config({"seed": seed}).seed == seed


def test_each_level_writes_its_maze_seed_and_size_in_the_log(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The log is enough to build the same maze again."""
    with caplog.at_level(logging.INFO, logger="pacman"):
        seeds = maze_seeds()
    assert f"level 1: maze seed {seeds[0]}, size 5x3" in caplog.messages
    assert f"level 2: maze seed {seeds[1]}, size 5x3" in caplog.messages


class RecordingChaser:
    """A strategy that always aims at one cell and records who asked."""

    def __init__(self, aim: Position) -> None:
        """Remember the cell to aim at.

        Args:
            aim: The cell this strategy always returns.
        """
        self.aim = aim
        self.asked: list[Position] = []

    def target(self, ghost: Position, context: ChaseContext) -> Position:
        """Record the ghost that asked, and return the aim."""
        self.asked.append(ghost)
        return self.aim


def test_each_ghost_uses_the_strategy_of_its_corner() -> None:
    """Top-left, top-right, bottom-left and bottom-right, in that order."""
    session = make_session()[0]
    recorders = [RecordingChaser(Position(1, 2)) for _ in range(4)]
    session._chasers = tuple(recorders)
    session.update(STEP, None)
    corners = SealedBoard().corners()
    for recorder, corner in zip(recorders, corners):
        assert recorder.asked == [corner]


def test_the_ghosts_of_a_later_level_are_faster() -> None:
    """The session gives each ghost the number of its level."""
    config = replace(CONFIG, levels=(LevelConfig(5, 3),) * 2)
    session = make_session(config)[0]
    first = {ghost._chase_speed for ghost in session._ghosts}
    play(session, Direction.LEFT, ONE_CELL)
    play(session, Direction.RIGHT, TWO_CELLS)
    assert session.snapshot().level == 2
    second = {ghost._chase_speed for ghost in session._ghosts}
    assert len(first) == len(second) == 1
    assert second.pop() > first.pop()


def test_a_new_game_has_no_cheats() -> None:
    """Nothing is on, and the game is not cheated."""
    snapshot = make_session()[0].snapshot()
    assert snapshot.cheats == frozenset()
    assert not snapshot.cheated


@pytest.mark.parametrize(
    "cheat", [Cheat.INVINCIBLE, Cheat.FREEZE, Cheat.FAST]
)
def test_using_a_cheat_twice_turns_it_on_and_off(cheat: Cheat) -> None:
    """The game stays cheated, even after the trick is off."""
    session = make_session()[0]
    session.use_cheat(cheat)
    assert session.snapshot().cheats == {cheat}
    session.use_cheat(cheat)
    assert session.snapshot().cheats == frozenset()
    assert session.snapshot().cheated


def test_the_tricks_that_happen_once_never_stay_on() -> None:
    """Skipping a level and a life are not shown as active cheats."""
    session = make_session()[0]
    session.use_cheat(Cheat.EXTRA_LIFE)
    session.use_cheat(Cheat.SKIP_LEVEL)
    snapshot = session.snapshot()
    assert snapshot.cheats == frozenset()
    assert snapshot.cheated


def test_invincible_the_ghosts_do_not_take_a_life() -> None:
    """A ghost that reaches the player does nothing."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    session.use_cheat(Cheat.INVINCIBLE)
    assert play(session, None, GHOST_ARRIVAL) == []
    assert session.snapshot().lives == 3


def test_without_invincibility_the_ghosts_take_a_life_again() -> None:
    """Turning the trick off makes the ghosts dangerous again."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    session.use_cheat(Cheat.INVINCIBLE)
    session.use_cheat(Cheat.INVINCIBLE)
    assert LifeLost(2) in play(session, None, GHOST_ARRIVAL)


def test_invincible_the_player_still_eats_the_edible_ghosts() -> None:
    """The trick only protects against the ghosts that are not edible."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    session.use_cheat(Cheat.INVINCIBLE)
    frighten(session)
    events = play(session, Direction.LEFT, 0.5)
    assert any(isinstance(event, GhostEaten) for event in events)


def test_frozen_ghosts_do_not_move() -> None:
    """They stay where they were, and the player is safe from afar."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    before = session.snapshot().ghosts
    session.use_cheat(Cheat.FREEZE)
    assert play(session, None, GHOST_ARRIVAL) == []
    assert session.snapshot().ghosts == before


def test_ghosts_move_again_when_the_freeze_is_off() -> None:
    """The ghosts go on from where they stopped."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    before = session.snapshot().ghosts
    session.use_cheat(Cheat.FREEZE)
    play(session, None, 0.5)
    session.use_cheat(Cheat.FREEZE)
    play(session, None, 0.5)
    assert session.snapshot().ghosts != before


def test_a_frozen_ghost_can_still_hit_the_player() -> None:
    """Frozen is not harmless: touching one still costs a life."""
    session = make_session(CONFIG, GridBoard(CORRIDOR))[0]
    session.use_cheat(Cheat.FREEZE)
    events = play(session, Direction.LEFT, 2.0)
    assert LifeLost(2) in events


def test_fast_the_player_moves_faster() -> None:
    """The step is FAST_FACTOR times longer."""
    session = make_session()[0]
    session.use_cheat(Cheat.FAST)
    play(session, Direction.LEFT, 0.05)
    progress = session.snapshot().player_progress
    assert progress == pytest.approx(0.05 * PLAYER_SPEED * FAST_FACTOR)


def test_the_player_is_fast_again_on_the_next_level() -> None:
    """A new level builds a new player: it keeps the trick."""
    session = make_session(TWO_LEVELS)[0]
    session.use_cheat(Cheat.FAST)
    play(session, Direction.LEFT, ONE_CELL)
    play(session, Direction.RIGHT, TWO_CELLS)
    assert session.snapshot().level == 2
    play(session, Direction.LEFT, 0.05)
    progress = session.snapshot().player_progress
    assert progress == pytest.approx(0.05 * PLAYER_SPEED * FAST_FACTOR)


def test_an_extra_life_is_given_at_once() -> None:
    """The lives go up by one."""
    session = make_session()[0]
    session.use_cheat(Cheat.EXTRA_LIFE)
    assert session.snapshot().lives == CONFIG.lives + 1
    session.use_cheat(Cheat.EXTRA_LIFE)
    assert session.snapshot().lives == CONFIG.lives + 2


def test_skipping_a_level_wins_it_on_the_next_update() -> None:
    """The next level starts, and the pacgums of the old one do not count."""
    session = make_session(TWO_LEVELS)[0]
    session.use_cheat(Cheat.SKIP_LEVEL)
    assert session.update(STEP, None) == [LevelWon(1)]
    snapshot = session.snapshot()
    assert snapshot.level == 2
    assert snapshot.score == 0
    assert len(snapshot.pacgums) == 2


def test_skipping_the_last_level_is_victory() -> None:
    """The game ends as if the last level had been cleared."""
    session = make_session()[0]
    session.use_cheat(Cheat.SKIP_LEVEL)
    assert session.update(STEP, None) == [LevelWon(1), Victory()]
    assert session.update(STEP, None) == []


def test_a_level_is_skipped_only_once() -> None:
    """The next update plays normally."""
    session = make_session(TWO_LEVELS)[0]
    session.use_cheat(Cheat.SKIP_LEVEL)
    session.update(STEP, None)
    assert session.update(STEP, None) == []
    assert session.snapshot().level == 2


def test_the_cheats_do_nothing_after_the_game_ended() -> None:
    """A finished game cannot be changed."""
    config = replace(CONFIG, lives=1)
    session = make_session(config, GridBoard(CORRIDOR))[0]
    play(session, None, GHOST_ARRIVAL)
    session.use_cheat(Cheat.EXTRA_LIFE)
    snapshot = session.snapshot()
    assert snapshot.lives == 0
    assert not snapshot.cheated


def walled_session() -> Session:
    """Build a session on a maze with a wall left of the start cell.

    The ghosts are frozen, so they cannot reach the player.

    Returns:
        The session, with the freeze cheat on.
    """
    config = replace(CONFIG, levels=(LevelConfig(3, 3),))
    session = make_session(config, GridBoard(WALLED))[0]
    session.use_cheat(Cheat.FREEZE)
    return session


def test_a_wall_stops_the_player() -> None:
    """Without the cheat the player cannot go left from the start."""
    session = walled_session()
    play(session, Direction.LEFT, ONE_CELL)
    assert session.snapshot().player == Position(1, 1)


def test_through_walls_the_player_crosses_the_wall() -> None:
    """With the cheat the player reaches the cell behind the wall."""
    session = walled_session()
    session.use_cheat(Cheat.THROUGH_WALLS)
    assert Cheat.THROUGH_WALLS in session.snapshot().cheats
    play(session, Direction.LEFT, ONE_CELL)
    assert session.snapshot().player == Position(1, 0)


def test_the_player_goes_through_walls_again_on_the_next_level() -> None:
    """A new level builds a new player: it keeps the trick."""
    session = make_session(TWO_LEVELS)[0]
    session.use_cheat(Cheat.THROUGH_WALLS)
    session.use_cheat(Cheat.SKIP_LEVEL)
    session.update(STEP, None)
    assert session.snapshot().level == 2
    assert session._player.through_walls
