"""Tests for the game session, played without graphics."""

from dataclasses import dataclass, replace

import pytest

from pacman.config.models import GameConfig, LevelConfig
from pacman.game.contracts import GameSession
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
from pacman.game.movement import Point
from pacman.game.session import MAX_DT, Session
from pacman.maze.board import GridBoard
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Position

CORRIDOR = [[13, 5, 5, 5, 7]]
START = Position(0, 2)
LEFT_END = Position(0, 0)
CONFIG = GameConfig(levels=(LevelConfig(5, 1),))
STEP = 0.05


@dataclass(frozen=True)
class FakeGhost:
    """A ghost that stays where it is."""

    point: Point
    cell: Position
    edible: bool = False
    in_play: bool = True


class FixedProvider:
    """A provider that always gives the same corridor and keeps the calls."""

    def __init__(self) -> None:
        """Start with no calls."""
        self.calls: list[tuple[int, int, int]] = []

    def generate(self, rows: int, cols: int, seed: int) -> Board:
        """Give the corridor and remember what was asked."""
        self.calls.append((rows, cols, seed))
        return GridBoard(CORRIDOR)


def make_session(
    config: GameConfig = CONFIG, *ghosts: FakeGhost
) -> tuple[Session, FixedProvider]:
    """Build a session on the corridor.

    Args:
        config: Settings of the game.
        ghosts: Ghosts that stay in place.

    Returns:
        The session and the provider that gave its mazes.
    """
    provider = FixedProvider()
    return Session(config, provider, ghosts), provider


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


def clear_the_level(session: Session) -> list[GameEvent]:
    """Eat every pacgum of the corridor, going left and then right.

    Args:
        session: A game just started on the corridor.

    Returns:
        All the events, in order, up to the moment the level is cleared.
    """
    events = play(session, Direction.LEFT, 0.5)
    for _ in range(40):
        events.extend(session.update(STEP, Direction.RIGHT))
        if LevelWon in map(type, events):
            break
    return events


def test_session_follows_the_game_session_contract() -> None:
    """The UI can use it wherever a GameSession is expected."""
    session: GameSession = make_session()[0]
    assert session.snapshot().level == 1


def test_game_starts_with_the_values_of_the_config() -> None:
    """The first snapshot shows a fresh level."""
    config = replace(CONFIG, lives=5, level_max_time=30)
    session, provider = make_session(config)
    snapshot = session.snapshot()
    assert snapshot.player == START
    assert snapshot.player_direction is None
    assert snapshot.pacgums == {Position(0, 1), Position(0, 3)}
    assert snapshot.super_pacgums == {LEFT_END, Position(0, 4)}
    assert (snapshot.score, snapshot.lives, snapshot.level) == (0, 5, 1)
    assert snapshot.time_left == 30
    assert not snapshot.paused
    assert provider.calls == [(1, 5, config.seed)]


def test_the_first_level_uses_the_seed_of_the_config() -> None:
    """The maze of level 1 can be reproduced from the config."""
    config = replace(CONFIG, seed=7)
    assert make_session(config)[1].calls == [(1, 5, 7)]


def test_negative_dt_is_rejected() -> None:
    """A negative period is a mistake of the caller."""
    with pytest.raises(ValueError, match="negative"):
        make_session()[0].update(-0.1, None)


def test_eating_a_pacgum_gives_points() -> None:
    """The player reaches a pacgum and the score goes up."""
    session = make_session()[0]
    events = play(session, Direction.LEFT, 0.25)
    assert events == [PacgumEaten(Position(0, 1))]
    assert session.snapshot().score == 10
    assert Position(0, 1) not in session.snapshot().pacgums


def test_eating_a_super_pacgum_starts_the_frightened_mode() -> None:
    """The corner gives more points and the ghosts become edible."""
    session = make_session()[0]
    events = play(session, Direction.LEFT, 0.5)
    assert events == [
        PacgumEaten(Position(0, 1)),
        SuperPacgumEaten(LEFT_END),
    ]
    assert session.snapshot().score == 60
    assert session.frightened.active


def test_frightened_mode_runs_out() -> None:
    """The mode ends after the time of the config."""
    config = replace(CONFIG, frightened_time=1, level_max_time=100)
    session = make_session(config)[0]
    play(session, Direction.LEFT, 0.5)
    assert session.frightened.active
    play(session, None, 1.0)
    assert not session.frightened.active


def test_snapshot_tells_where_the_player_is_between_two_cells() -> None:
    """Direction and progress allow a smooth drawing."""
    session = make_session()[0]
    play(session, Direction.LEFT, 0.05)
    snapshot = session.snapshot()
    assert snapshot.player == START
    assert snapshot.player_direction is Direction.LEFT
    assert snapshot.player_progress == pytest.approx(0.3)


def test_a_long_dt_is_cut() -> None:
    """One update never moves the player more than MAX_DT worth."""
    session = make_session()[0]
    session.update(10.0, Direction.LEFT)
    assert session.snapshot().player_progress == pytest.approx(
        MAX_DT * 6.0
    )


def test_a_normal_ghost_takes_a_life_and_sends_the_player_back() -> None:
    """After the hit the player is on the start cell again."""
    ghost = FakeGhost(Point(0.0, 2.0), Position(0, 2))
    session = make_session(CONFIG, ghost)[0]
    events = session.update(STEP, Direction.LEFT)
    assert events == [LifeLost(2)]
    snapshot = session.snapshot()
    assert snapshot.lives == 2
    assert snapshot.player == START
    assert snapshot.player_direction is None


def test_the_hit_stops_the_frightened_mode() -> None:
    """A new try does not start with edible ghosts."""
    session, _ = make_session(
        CONFIG, FakeGhost(Point(0.0, 2.0), Position(0, 2))
    )
    session.frightened.start()
    session.update(STEP, None)
    assert not session.frightened.active


def test_an_edible_ghost_is_eaten_for_points() -> None:
    """The player keeps the life and gets the points of the ghost."""
    ghost = FakeGhost(Point(0.0, 2.0), Position(0, 2), edible=True)
    session = make_session(CONFIG, ghost)[0]
    events = session.update(STEP, None)
    assert events == [GhostEaten(START)]
    snapshot = session.snapshot()
    assert snapshot.score == 200
    assert snapshot.lives == 3


def test_losing_the_last_life_is_game_over() -> None:
    """The game ends and nothing moves after that."""
    config = replace(CONFIG, lives=1)
    ghost = FakeGhost(Point(0.0, 2.0), Position(0, 2))
    session = make_session(config, ghost)[0]
    assert session.update(STEP, Direction.LEFT) == [LifeLost(0), GameOver()]
    assert session.update(STEP, Direction.LEFT) == []
    assert session.snapshot().lives == 0


def test_running_out_of_time_costs_a_life_and_restarts_the_level() -> None:
    """The maze is the same, the pacgums come back and the score stays."""
    config = replace(CONFIG, level_max_time=1)
    session, provider = make_session(config)
    play(session, Direction.LEFT, 0.5)
    events = play(session, None, 0.6)
    assert events == [LifeLost(2)]
    snapshot = session.snapshot()
    assert snapshot.lives == 2
    assert snapshot.score == 60
    assert snapshot.player == START
    assert snapshot.pacgums == {Position(0, 1), Position(0, 3)}
    assert snapshot.time_left > 0.8
    assert provider.calls == [(1, 5, config.seed)] * 2


def test_running_out_of_time_with_one_life_is_game_over() -> None:
    """The last life can also be lost by the clock."""
    config = replace(CONFIG, lives=1, level_max_time=1)
    session = make_session(config)[0]
    events = play(session, None, 1.2)
    assert events == [LifeLost(0), GameOver()]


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
    paused = session.snapshot()
    assert replace(paused, paused=False) == before
    session.resume()
    assert not session.snapshot().paused
    play(session, Direction.LEFT, 0.05)
    assert session.snapshot().player_progress > before.player_progress


def test_clearing_a_level_goes_on_to_the_next_one() -> None:
    """Score and lives are kept, and the new maze has a drawn seed."""
    config = replace(
        CONFIG, levels=(LevelConfig(5, 1), LevelConfig(5, 1))
    )
    session, provider = make_session(config)
    events = clear_the_level(session)
    assert events[-1] == LevelWon(1)
    snapshot = session.snapshot()
    assert snapshot.level == 2
    assert snapshot.score == 70
    assert snapshot.lives == 3
    assert snapshot.player == START
    assert snapshot.time_left == config.level_max_time
    assert len(snapshot.pacgums) == 2
    assert len(provider.calls) == 2
    assert provider.calls[1][2] not in (0, config.seed)


def test_clearing_the_last_level_is_victory() -> None:
    """The game ends and nothing moves after that."""
    session = make_session()[0]
    events = clear_the_level(session)
    assert events[-2:] == [LevelWon(1), Victory()]
    assert session.update(STEP, Direction.RIGHT) == []


def test_the_same_seed_gives_the_same_game() -> None:
    """The seeds of the later levels can be reproduced."""
    config = replace(
        CONFIG, levels=(LevelConfig(5, 1),) * 3
    )
    first = make_session(config)
    second = make_session(config)
    for session, _ in (first, second):
        clear_the_level(session)
        clear_the_level(session)
    assert first[1].calls == second[1].calls
    assert len(first[1].calls) == 3


def test_a_hit_and_the_last_pacgum_in_the_same_moment_is_a_hit() -> None:
    """The ghost wins: the level is not cleared while the player dies."""
    ghost = FakeGhost(Point(0.0, 3.0), Position(0, 3))
    session = make_session(CONFIG, ghost)[0]
    events = play(session, Direction.RIGHT, 0.5)
    assert LifeLost(2) in events
    assert LevelWon(1) not in events
