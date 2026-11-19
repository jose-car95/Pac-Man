"""Tests for the placement and the eating of pacgums and super-pacgums."""

import random

from pacman.game.events import PacgumEaten, SuperPacgumEaten
from pacman.game.pacgums import PacgumField, place_pacgums
from pacman.maze.board import GridBoard
from pacman.shared.types import Position

# 3x3 with walls only on the border. The start cell is (1, 1).
OPEN_3X3 = GridBoard([
    [9, 1, 3],
    [8, 0, 2],
    [12, 4, 6],
])

# 3x5 with walls only on the border. The start cell is (1, 2).
OPEN_3X5 = GridBoard([
    [9, 1, 1, 1, 3],
    [8, 0, 0, 0, 2],
    [12, 4, 4, 4, 6],
])

# 3x3 with a closed cell in the middle. The start cell is (0, 1).
CLOSED_CENTRE = GridBoard([
    [9, 5, 3],
    [10, 15, 10],
    [12, 5, 6],
])

CORNERS_3X3 = {Position(0, 0), Position(0, 2), Position(2, 0), Position(2, 2)}


def test_every_corridor_gets_a_pacgum_without_a_count() -> None:
    """Without a count, all cells but corners and start have one."""
    placed = place_pacgums(OPEN_3X3, None, random.Random(1))
    assert placed == {
        Position(0, 1),
        Position(1, 0),
        Position(1, 2),
        Position(2, 1),
    }


def test_corners_and_start_cell_never_get_a_pacgum() -> None:
    """The corners are for super-pacgums and the start is for the player."""
    placed = place_pacgums(OPEN_3X5, 8, random.Random(1))
    assert placed.isdisjoint(OPEN_3X5.corners())
    assert OPEN_3X5.start_cell not in placed


def test_closed_cells_never_get_a_pacgum() -> None:
    """Only the three walkable cells that are left get one."""
    placed = place_pacgums(CLOSED_CENTRE, None, random.Random(1))
    assert placed == {Position(1, 0), Position(1, 2), Position(2, 1)}


def test_a_count_places_exactly_that_many_pacgums() -> None:
    """The cells are chosen among the ones available."""
    placed = place_pacgums(OPEN_3X5, 3, random.Random(1))
    assert len(placed) == 3
    assert placed <= OPEN_3X5.walkable_cells()


def test_a_count_above_the_available_cells_fills_them_all() -> None:
    """There cannot be more pacgums than free cells."""
    placed = place_pacgums(OPEN_3X3, 100, random.Random(1))
    assert len(placed) == 4


def test_same_seed_gives_the_same_pacgums() -> None:
    """The place of the pacgums can be reproduced."""
    first = place_pacgums(OPEN_3X5, 3, random.Random(7))
    second = place_pacgums(OPEN_3X5, 3, random.Random(7))
    assert first == second


def test_different_seeds_give_different_pacgums() -> None:
    """The seed really changes the place of the pacgums."""
    first = place_pacgums(OPEN_3X5, 3, random.Random(1))
    second = place_pacgums(OPEN_3X5, 3, random.Random(2))
    assert first != second


def test_placing_pacgums_does_not_touch_the_global_random() -> None:
    """Only the generator that is given is used."""
    random.seed(5)
    state = random.getstate()
    place_pacgums(OPEN_3X5, 3, random.Random(1))
    assert random.getstate() == state


def test_super_pacgums_are_in_the_four_corners() -> None:
    """The field starts with one super-pacgum per corner."""
    field = PacgumField(OPEN_3X3, None, random.Random(1))
    assert field.super_pacgums == CORNERS_3X3
    assert isinstance(field.super_pacgums, frozenset)
    assert isinstance(field.pacgums, frozenset)


def test_eating_a_pacgum_removes_it() -> None:
    """The event tells where it was and it cannot be eaten again."""
    field = PacgumField(OPEN_3X3, None, random.Random(1))
    assert field.eat(Position(0, 1)) == PacgumEaten(Position(0, 1))
    assert Position(0, 1) not in field.pacgums
    assert field.eat(Position(0, 1)) is None


def test_eating_a_super_pacgum_removes_it() -> None:
    """A corner gives the event of a super-pacgum, once."""
    field = PacgumField(OPEN_3X3, None, random.Random(1))
    assert field.eat(Position(0, 0)) == SuperPacgumEaten(Position(0, 0))
    assert Position(0, 0) not in field.super_pacgums
    assert field.eat(Position(0, 0)) is None


def test_a_cell_with_nothing_gives_no_event() -> None:
    """The start cell has no pacgum and a closed cell has nothing at all."""
    field = PacgumField(CLOSED_CENTRE, None, random.Random(1))
    assert field.eat(CLOSED_CENTRE.start_cell) is None
    assert field.eat(Position(1, 1)) is None
    assert field.eat(Position(9, 9)) is None


def test_level_is_cleared_when_the_last_pacgum_is_eaten() -> None:
    """The super-pacgums are not needed to clear the level."""
    field = PacgumField(OPEN_3X3, None, random.Random(1))
    for cell in (Position(0, 1), Position(1, 0), Position(1, 2)):
        field.eat(cell)
        assert not field.cleared
    field.eat(Position(2, 1))
    assert field.cleared
    assert len(field.super_pacgums) == 4


def test_field_without_free_cells_is_cleared_at_once() -> None:
    """A maze with nothing to eat has no pacgum left."""
    field = PacgumField(OPEN_3X3, 0, random.Random(1))
    assert field.cleared
