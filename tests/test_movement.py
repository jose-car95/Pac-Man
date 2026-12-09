"""Tests for the movement along the corridors of a small maze.

Every test uses a speed of 1 cell per second and times that are binary
fractions (0.5, 0.25...), so the progress is exact.
"""

import pytest

from pacman.game.movement import GridMover
from pacman.maze.board import GridBoard
from pacman.shared.types import Direction, Point, Position

# 3x3 with walls only on the border.
OPEN_3X3 = GridBoard([
    [9, 1, 3],
    [8, 0, 2],
    [12, 4, 6],
])

# 3x5 with walls only on the border.
OPEN_3X5 = GridBoard([
    [9, 1, 1, 1, 3],
    [8, 0, 0, 0, 2],
    [12, 4, 4, 4, 6],
])

# 3x3 with a wall between (1, 0) and (1, 1).
WALL_BETWEEN = GridBoard([
    [9, 1, 3],
    [10, 8, 2],
    [12, 4, 6],
])

# 3x3 with a wall between (0, 0) and (0, 1).
WALL_ON_TOP = GridBoard([
    [11, 9, 3],
    [8, 0, 2],
    [12, 4, 6],
])

# 3x3 with a closed cell in the middle.
CLOSED_CENTRE = GridBoard([
    [9, 5, 3],
    [10, 15, 10],
    [12, 5, 6],
])


def state(mover: GridMover) -> tuple[Position, Direction | None, float]:
    """Read the cell, direction and progress of a mover together.

    Args:
        mover: The mover to read.

    Returns:
        A tuple that is easy to compare in one assert.
    """
    return (mover.cell, mover.direction, mover.progress)


def test_mover_starts_stopped_on_its_cell() -> None:
    """Nothing moves until a direction is asked for."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    assert mover.update(1.0, None) == []
    assert state(mover) == (Position(1, 0), None, 0.0)


def test_progress_grows_between_two_cells() -> None:
    """Half a second at 1 cell per second is half the way."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    assert mover.update(0.5, Direction.RIGHT) == []
    assert state(mover) == (Position(1, 0), Direction.RIGHT, 0.5)


def test_speed_sets_how_many_cells_per_second() -> None:
    """With a speed of 2, half a second is a whole cell."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 2.0)
    assert mover.update(0.5, Direction.RIGHT) == [Position(1, 1)]


def test_reaching_a_cell_is_reported_and_the_mover_goes_on() -> None:
    """Without new requests the mover keeps going in a straight line."""
    mover = GridMover(OPEN_3X5, Position(1, 0), 1.0)
    assert mover.update(1.0, Direction.RIGHT) == [Position(1, 1)]
    assert state(mover) == (Position(1, 1), Direction.RIGHT, 0.0)
    assert mover.update(1.0, None) == [Position(1, 2)]


def test_big_delta_time_crosses_several_cells_in_order() -> None:
    """A long frame does not skip any cell."""
    mover = GridMover(OPEN_3X5, Position(1, 0), 1.0)
    assert mover.update(3.0, Direction.RIGHT) == [
        Position(1, 1),
        Position(1, 2),
        Position(1, 3),
    ]
    assert state(mover) == (Position(1, 3), Direction.RIGHT, 0.0)


def test_mover_stops_facing_a_wall() -> None:
    """At the end of the corridor it stops, with no progress."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    assert mover.update(10.0, Direction.RIGHT) == [
        Position(1, 1),
        Position(1, 2),
    ]
    assert state(mover) == (Position(1, 2), None, 0.0)


def test_mover_never_goes_through_a_wall_inside_the_maze() -> None:
    """A wall between two cells stops the step before it starts."""
    mover = GridMover(WALL_BETWEEN, Position(1, 0), 1.0)
    assert mover.update(5.0, Direction.RIGHT) == []
    assert state(mover) == (Position(1, 0), None, 0.0)


def test_mover_can_leave_after_stopping() -> None:
    """A stopped mover moves again when a possible direction is asked."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    mover.update(10.0, Direction.RIGHT)
    assert mover.update(1.0, Direction.LEFT) == [Position(1, 1)]


def test_turn_is_taken_at_the_first_opening() -> None:
    """A direction asked for in advance is taken at the next cell."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    mover.update(0.5, Direction.RIGHT)
    assert mover.update(0.5, Direction.DOWN) == [Position(1, 1)]
    assert state(mover) == (Position(1, 1), Direction.DOWN, 0.0)


def test_direction_is_remembered_until_it_is_possible() -> None:
    """The turn is asked once and happens later, when the wall ends."""
    mover = GridMover(WALL_ON_TOP, Position(0, 0), 1.0)
    mover.update(0.5, Direction.DOWN)
    mover.update(0.25, Direction.RIGHT)
    assert state(mover) == (Position(0, 0), Direction.DOWN, 0.75)
    assert mover.update(0.25, None) == [Position(1, 0)]
    assert state(mover) == (Position(1, 0), Direction.RIGHT, 0.0)


def test_a_direction_that_is_never_possible_does_not_stop_the_mover() -> None:
    """The mover goes straight on while the asked direction is a wall."""
    mover = GridMover(OPEN_3X5, Position(0, 0), 1.0)
    assert mover.update(1.0, Direction.RIGHT) == [Position(0, 1)]
    mover.update(0.0, Direction.UP)
    assert mover.update(1.0, None) == [Position(0, 2)]
    assert state(mover) == (Position(0, 2), Direction.RIGHT, 0.0)


def test_opposite_direction_turns_back_at_once() -> None:
    """Going back half way keeps the place and uses what was left."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    mover.update(0.5, Direction.RIGHT)
    assert mover.update(0.125, Direction.LEFT) == []
    assert state(mover) == (Position(1, 1), Direction.LEFT, 0.625)
    assert mover.update(0.375, None) == [Position(1, 0)]
    assert state(mover) == (Position(1, 0), None, 0.0)


def test_opposite_direction_is_ignored_if_it_is_blocked() -> None:
    """The mover does not turn back into a wall."""
    mover = GridMover(WALL_ON_TOP, Position(0, 0), 1.0)
    mover.update(0.5, Direction.DOWN)
    mover.update(0.25, Direction.RIGHT)
    mover.update(0.25, None)
    assert state(mover) == (Position(1, 0), Direction.RIGHT, 0.0)
    mover.update(0.0, Direction.LEFT)
    assert state(mover) == (Position(1, 0), Direction.RIGHT, 0.0)


def test_zero_time_does_not_move_the_mover() -> None:
    """With no time passed, nothing changes but the direction is kept."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    assert mover.update(0.0, Direction.RIGHT) == []
    assert state(mover) == (Position(1, 0), Direction.RIGHT, 0.0)


def test_negative_time_is_rejected() -> None:
    """Time cannot go backwards."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    with pytest.raises(ValueError, match="dt cannot be negative"):
        mover.update(-0.1, None)


@pytest.mark.parametrize("speed", [0.0, -1.0])
def test_speed_must_be_above_zero(speed: float) -> None:
    """A mover that cannot move is a mistake."""
    with pytest.raises(ValueError, match="speed must be above 0"):
        GridMover(OPEN_3X3, Position(1, 0), speed)


@pytest.mark.parametrize("start", [Position(1, 1), Position(5, 5)])
def test_start_must_be_a_walkable_cell(start: Position) -> None:
    """A closed cell or a cell outside the maze cannot be a start."""
    with pytest.raises(ValueError, match="not a walkable cell"):
        GridMover(CLOSED_CENTRE, start, 1.0)


def test_point_of_a_stopped_mover_is_the_centre_of_its_cell() -> None:
    """With no direction the exact place is the cell itself."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    assert mover.point == Point(1.0, 0.0)


@pytest.mark.parametrize(
    ("start", "direction", "expected"),
    [
        (Position(1, 0), Direction.RIGHT, Point(1.0, 0.5)),
        (Position(1, 2), Direction.LEFT, Point(1.0, 1.5)),
        (Position(0, 1), Direction.DOWN, Point(0.5, 1.0)),
        (Position(2, 1), Direction.UP, Point(1.5, 1.0)),
    ],
)
def test_point_is_between_two_cells_while_moving(
    start: Position, direction: Direction, expected: Point
) -> None:
    """Half way, the place is half a cell from where it left."""
    mover = GridMover(OPEN_3X3, start, 1.0)
    mover.update(0.5, direction)
    assert mover.point == expected


def test_place_puts_the_mover_still_on_a_cell() -> None:
    """After placing it, the mover is stopped on that cell."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    mover.update(0.5, Direction.RIGHT)
    mover.place(Position(2, 2))
    assert state(mover) == (Position(2, 2), None, 0.0)
    assert mover.point == Point(2.0, 2.0)


def test_place_forgets_the_direction_that_was_asked() -> None:
    """The mover does not move on its own after being placed."""
    mover = GridMover(OPEN_3X3, Position(1, 0), 1.0)
    mover.update(0.5, Direction.RIGHT)
    mover.place(Position(1, 0))
    assert mover.update(1.0, None) == []
    assert state(mover) == (Position(1, 0), None, 0.0)


@pytest.mark.parametrize("cell", [Position(1, 1), Position(5, 5)])
def test_place_needs_a_walkable_cell(cell: Position) -> None:
    """A closed cell or a cell outside the maze is rejected."""
    mover = GridMover(CLOSED_CENTRE, Position(0, 0), 1.0)
    with pytest.raises(ValueError, match="not a walkable cell"):
        mover.place(cell)


def test_through_walls_the_mover_crosses_a_wall() -> None:
    """The wall between (1, 0) and (1, 1) does not stop it."""
    mover = GridMover(WALL_BETWEEN, Position(1, 0), 1.0)
    mover.through_walls = True
    assert mover.update(1.0, Direction.RIGHT) == [Position(1, 1)]
    assert mover.cell == Position(1, 1)


def test_through_walls_is_off_in_a_new_mover() -> None:
    """Only the cheat turns it on: the wall stops a normal mover."""
    mover = GridMover(WALL_BETWEEN, Position(1, 0), 1.0)
    assert not mover.through_walls
    assert mover.update(1.0, Direction.RIGHT) == []
    assert mover.direction is None


def test_through_walls_the_mover_cannot_leave_the_maze() -> None:
    """The border is not a cell that can be walked on."""
    mover = GridMover(OPEN_3X3, Position(0, 0), 1.0)
    mover.through_walls = True
    assert mover.update(2.0, Direction.UP) == []
    assert state(mover) == (Position(0, 0), None, 0.0)
    assert mover.update(2.0, Direction.LEFT) == []
    assert mover.cell == Position(0, 0)


def test_through_walls_the_mover_cannot_enter_a_closed_cell() -> None:
    """The closed cells of the "42" are not walkable."""
    mover = GridMover(CLOSED_CENTRE, Position(0, 1), 1.0)
    mover.through_walls = True
    assert mover.update(1.0, Direction.DOWN) == []
    assert mover.cell == Position(0, 1)


def test_the_step_in_progress_ends_on_a_cell_when_it_is_turned_off() -> None:
    """It is never left inside a wall, and it cannot go back through it."""
    mover = GridMover(WALL_BETWEEN, Position(1, 0), 1.0)
    mover.through_walls = True
    mover.update(0.5, Direction.RIGHT)
    mover.through_walls = False
    assert mover.update(0.5, None) == [Position(1, 1)]
    assert Position(1, 0) not in mover.update(2.0, Direction.LEFT)


def test_through_walls_the_mover_can_turn_back_through_a_wall() -> None:
    """Going back at once also ignores the walls."""
    mover = GridMover(WALL_BETWEEN, Position(1, 1), 1.0)
    mover.through_walls = True
    mover.update(0.5, Direction.LEFT)
    mover.update(0.25, Direction.RIGHT)
    assert mover.direction is Direction.RIGHT
