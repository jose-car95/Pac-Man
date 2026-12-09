"""Tests for the states and the movement of the ghosts."""

import random
from collections.abc import Callable

import pytest

from pacman.game.collisions import COLLISION_RADIUS
from pacman.game.contracts import GhostBody, GhostState
from pacman.game.ghosts import (
    EDIBLE_SPEED,
    FIRST_CHASE_SPEED,
    START_FACING,
    TOP_CHASE_SPEED,
    TOP_SPEED_LEVEL,
    Ghost,
)
from pacman.game.session import FAST_FACTOR, MAX_DT, PLAYER_SPEED
from pacman.maze.board import GridBoard
from pacman.maze.contracts import Board
from pacman.maze.provider import MazeGeneratorProvider
from pacman.shared.types import Direction, Position

CORRIDOR = GridBoard([[13, 5, 5, 5, 7]])
OPEN_3X3 = GridBoard([[9, 1, 3], [8, 0, 2], [12, 4, 6]])
STEP = 0.05
FAR = Position(0, 4)


def make_ghost(
    board: Board = CORRIDOR,
    corner: Position = Position(0, 0),
    respawn_time: float = 5.0,
    seed: int = 1,
    level_index: int = 0,
) -> Ghost:
    """Build a ghost with its own random generator.

    Args:
        board: The maze to move on.
        corner: Where the ghost starts.
        respawn_time: Seconds an eaten ghost waits.
        seed: Seed of the random generator of the ghost.
        level_index: Position of the level, 0 for the first one.

    Returns:
        The new ghost.
    """
    return Ghost(
        board, corner, respawn_time, random.Random(seed), level_index
    )


def advance(
    ghost: Ghost,
    seconds: float,
    target: Position = FAR,
    player: Position = FAR,
    frightened: bool = False,
) -> None:
    """Update a ghost in small steps.

    Args:
        ghost: The ghost to move.
        seconds: How long to play.
        target: Cell the ghost chases.
        player: Cell of the player.
        frightened: Whether the frightened mode is on.
    """
    for _ in range(round(seconds / STEP)):
        ghost.update(STEP, target, player, frightened)


def first_cell_reached(
    ghost: Ghost, target: Position, player: Position, frightened: bool
) -> Position:
    """Move a ghost until it leaves its start cell.

    Args:
        ghost: The ghost to move.
        target: Cell the ghost chases.
        player: Cell of the player.
        frightened: Whether the frightened mode is on.

    Returns:
        The first cell the ghost reached.
    """
    start = ghost.cell
    for _ in range(200):
        ghost.update(STEP, target, player, frightened)
        if ghost.cell != start:
            return ghost.cell
    raise AssertionError("the ghost never moved")


def test_ghost_follows_the_ghost_body_contract() -> None:
    """The game can use it wherever a GhostBody is expected."""
    body: GhostBody = make_ghost()
    assert body.in_play
    assert not body.edible


def test_a_new_ghost_is_chasing_and_stopped_in_its_corner() -> None:
    """The start of a level."""
    ghost = make_ghost()
    assert ghost.state is GhostState.CHASING
    assert ghost.cell == Position(0, 0)
    assert (ghost.point.row, ghost.point.col) == (0.0, 0.0)
    assert ghost.in_play
    assert not ghost.edible


def test_negative_dt_is_rejected() -> None:
    """A negative period is a mistake of the caller."""
    with pytest.raises(ValueError, match="negative"):
        make_ghost().update(-0.1, FAR, FAR, False)


def test_ghost_must_start_on_a_walkable_cell() -> None:
    """The mover does not accept a place outside the maze."""
    with pytest.raises(ValueError, match="walkable"):
        make_ghost(corner=Position(5, 5))


def test_chasing_ghost_goes_towards_the_target() -> None:
    """From the corner of an open maze it takes the closest way."""
    ghost = make_ghost(OPEN_3X3)
    reached = first_cell_reached(ghost, Position(0, 2), Position(2, 2), False)
    assert reached == Position(0, 1)


def test_edible_ghost_runs_away_from_the_player() -> None:
    """It takes the way that is furthest from the player."""
    ghost = make_ghost(OPEN_3X3)
    reached = first_cell_reached(ghost, Position(2, 2), Position(0, 1), True)
    assert reached == Position(1, 0)


def test_equal_ways_are_decided_with_the_random_generator() -> None:
    """Two equally good ways: the seed decides, and both can happen."""
    chosen = set()
    for seed in range(20):
        ghost = make_ghost(OPEN_3X3, seed=seed)
        chosen.add(
            first_cell_reached(ghost, Position(2, 2), Position(2, 2), False)
        )
    assert chosen == {Position(0, 1), Position(1, 0)}


def test_the_same_seed_gives_the_same_path() -> None:
    """The movement can be reproduced."""
    paths = []
    for _ in range(2):
        ghost = make_ghost(OPEN_3X3, seed=5)
        path = []
        for _ in range(100):
            ghost.update(STEP, Position(2, 2), Position(2, 2), False)
            path.append(ghost.point)
        paths.append(path)
    assert paths[0] == paths[1]


def test_the_global_random_module_is_not_used() -> None:
    """Only the generator of the ghost is used."""
    random.seed(123)
    before = random.getstate()
    advance(make_ghost(OPEN_3X3), 5.0, Position(2, 2), Position(2, 2))
    assert random.getstate() == before


def test_chasing_ghost_moves_at_its_speed() -> None:
    """On the first level it goes at the first chase speed."""
    ghost = make_ghost()
    advance(ghost, 0.6)
    assert ghost.point.col == pytest.approx(0.6 * FIRST_CHASE_SPEED)


def test_ghost_turns_back_in_a_dead_end() -> None:
    """At the end of the corridor it comes back, and never leaves the maze."""
    ghost = make_ghost()
    columns = []
    for _ in range(200):
        ghost.update(STEP, FAR, FAR, False)
        columns.append(ghost.point.col)
    assert all(0.0 <= col <= 4.0 for col in columns)
    assert max(columns) == pytest.approx(4.0)
    after_the_end = columns[columns.index(max(columns)):]
    assert min(after_the_end) < 3.0


def test_frightened_mode_makes_a_chasing_ghost_edible() -> None:
    """When the mode starts, the ghost can be eaten and goes slower."""
    ghost = make_ghost()
    ghost.update(STEP, FAR, FAR, True)
    assert ghost.state is GhostState.EDIBLE
    assert ghost.edible
    advance(ghost, 0.6, frightened=True)
    assert ghost.point.col < 0.6 * FIRST_CHASE_SPEED
    assert EDIBLE_SPEED < FIRST_CHASE_SPEED


def test_the_end_of_the_frightened_mode_makes_it_chase_again() -> None:
    """The ghost is not edible after the mode."""
    ghost = make_ghost()
    ghost.update(STEP, FAR, FAR, True)
    ghost.update(STEP, FAR, FAR, False)
    assert ghost.state is GhostState.CHASING
    assert not ghost.edible


def test_eaten_ghost_goes_to_its_corner_and_leaves_the_game() -> None:
    """It cannot touch the player and nobody can eat it again."""
    ghost = make_ghost()
    advance(ghost, 0.5, frightened=True)
    ghost.eat()
    assert ghost.state is GhostState.EATEN
    assert not ghost.in_play
    assert not ghost.edible
    assert ghost.cell == Position(0, 0)
    assert (ghost.point.row, ghost.point.col) == (0.0, 0.0)


def test_eaten_ghost_does_not_move_while_it_waits() -> None:
    """It stays in its corner until its time is over."""
    ghost = make_ghost(respawn_time=2.0)
    ghost.eat()
    advance(ghost, 1.5, frightened=True)
    assert ghost.state is GhostState.EATEN
    assert ghost.cell == Position(0, 0)
    assert ghost.point.col == 0.0


def test_eaten_ghost_comes_back_after_the_respawn_time() -> None:
    """It chases again and can touch the player."""
    ghost = make_ghost(respawn_time=2.0)
    ghost.eat()
    advance(ghost, 2.1)
    assert ghost.state is GhostState.CHASING
    assert ghost.in_play
    advance(ghost, 0.5)
    assert ghost.point.col > 0.0


def test_ghost_that_comes_back_during_the_mode_is_not_edible() -> None:
    """It waits for the next super-pacgum to become edible."""
    ghost = make_ghost(respawn_time=1.0)
    ghost.update(STEP, FAR, FAR, True)
    ghost.eat()
    advance(ghost, 1.5, frightened=True)
    assert ghost.state is GhostState.CHASING
    ghost.update(STEP, FAR, FAR, False)
    ghost.update(STEP, FAR, FAR, True)
    assert ghost.edible


def test_reset_puts_the_ghost_back_as_at_the_start() -> None:
    """After losing a life every ghost starts again."""
    ghost = make_ghost()
    advance(ghost, 1.0, frightened=True)
    ghost.reset()
    assert ghost.state is GhostState.CHASING
    assert ghost.cell == Position(0, 0)
    assert ghost.point.col == 0.0
    advance(ghost, 0.6)
    assert ghost.point.col == pytest.approx(0.6 * FIRST_CHASE_SPEED)


@pytest.mark.parametrize("frightened", [False, True])
def test_ghost_follows_the_rules_of_movement_on_a_real_maze(
    frightened: bool,
) -> None:
    """Never crosses a wall, and only turns back in a dead end."""
    board = MazeGeneratorProvider().generate(15, 15, 42)
    cells = sorted(board.walkable_cells(), key=lambda c: (c.row, c.col))
    chooser = random.Random(9)
    ghost = make_ghost(board, board.corners()[0], seed=3)
    target = chooser.choice(cells)
    path = [ghost.cell]
    for step in range(3000):
        if step % 100 == 0:
            target = chooser.choice(cells)
        ghost.update(STEP, target, chooser.choice(cells), frightened)
        if ghost.cell != path[-1]:
            path.append(ghost.cell)
    speed = EDIBLE_SPEED if frightened else FIRST_CHASE_SPEED
    assert len(path) > 0.9 * 3000 * STEP * speed
    for before, after in zip(path, path[1:]):
        assert any(
            before.moved(direction) == after
            and board.can_move(before, direction)
            for direction in Direction
        )
    turns_back = 0
    for first, middle, last in zip(path, path[1:], path[2:]):
        if first == last:
            turns_back += 1
            exits = [d for d in Direction if board.can_move(middle, d)]
            assert len(exits) == 1
    # This maze has only two dead ends in 207 cells: a ghost that runs
    # away may never walk into one, so only the chase is asked to. The
    # corridor test checks that a ghost does turn back.
    if not frightened:
        assert turns_back > 0


def test_a_new_ghost_looks_up() -> None:
    """Before its first step a ghost has a direction to draw."""
    assert make_ghost().facing is START_FACING


def test_the_ghost_looks_where_it_moves() -> None:
    """In the corridor it walks right, towards the far end."""
    ghost = make_ghost()
    advance(ghost, 0.3)
    assert ghost.facing is Direction.RIGHT


@pytest.mark.parametrize("restart", [Ghost.eat, Ghost.reset])
def test_an_eaten_or_reset_ghost_looks_up_again(
    restart: Callable[[Ghost], None],
) -> None:
    """Back in its corner it forgets where it was looking."""
    ghost = make_ghost()
    advance(ghost, 0.3)
    restart(ghost)
    assert ghost.facing is START_FACING


def chase_speed(level_index: int) -> float:
    """Measure how fast a ghost chases on a level.

    Args:
        level_index: Position of the level, 0 for the first one.

    Returns:
        Cells that the ghost crosses in one second.
    """
    ghost = make_ghost(level_index=level_index)
    advance(ghost, 0.4)
    return ghost.point.col / 0.4


@pytest.mark.parametrize(
    ("level_index", "speed"),
    [
        (0, FIRST_CHASE_SPEED),
        (TOP_SPEED_LEVEL - 1, TOP_CHASE_SPEED),
        (TOP_SPEED_LEVEL + 20, TOP_CHASE_SPEED),
    ],
)
def test_the_chase_speed_goes_from_the_first_to_the_top(
    level_index: int, speed: float
) -> None:
    """Slow at first, top speed on level 10 and never above it."""
    assert chase_speed(level_index) == pytest.approx(speed)


def test_the_ghosts_get_faster_on_each_level_until_the_top() -> None:
    """Every level up to the tenth is faster than the one before."""
    speeds = [chase_speed(index) for index in range(TOP_SPEED_LEVEL)]
    assert all(a < b for a, b in zip(speeds, speeds[1:]))


def test_a_ghost_keeps_the_speed_of_its_level_after_being_edible() -> None:
    """After the frightened mode it goes back to its own speed."""
    ghost = make_ghost(level_index=TOP_SPEED_LEVEL - 1)
    ghost.update(STEP, FAR, FAR, True)
    ghost.update(STEP, FAR, FAR, False)
    ghost.reset()
    advance(ghost, 0.4)
    assert ghost.point.col == pytest.approx(0.4 * TOP_CHASE_SPEED)


def test_two_entities_cannot_cross_between_two_checks() -> None:
    """The fastest ghost and player cannot jump over a collision."""
    closing = (PLAYER_SPEED * FAST_FACTOR + TOP_CHASE_SPEED) * MAX_DT
    assert closing < 2 * COLLISION_RADIUS
