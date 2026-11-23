"""Tests for the meetings between the player and the ghosts."""

from dataclasses import dataclass

from pacman.game.collisions import CollisionResult, check_collisions
from pacman.game.events import GhostEaten
from pacman.game.movement import Point
from pacman.shared.types import Position

PLAYER = Point(2.0, 2.0)


@dataclass(frozen=True)
class FakeGhost:
    """A ghost with the three things the collisions read."""

    point: Point
    cell: Position
    edible: bool = False
    in_play: bool = True


def test_no_ghosts_means_no_meeting() -> None:
    """Nobody is there to touch the player."""
    assert check_collisions(PLAYER, []) == CollisionResult((), False)


def test_far_ghost_does_not_touch_the_player() -> None:
    """A ghost more than half a cell away is not a meeting."""
    ghost = FakeGhost(Point(2.0, 4.0), Position(2, 4))
    assert check_collisions(PLAYER, [ghost]) == CollisionResult((), False)


def test_ghost_on_the_same_place_hits_the_player() -> None:
    """A normal ghost on the player takes a life."""
    ghost = FakeGhost(Point(2.0, 2.0), Position(2, 2))
    assert check_collisions(PLAYER, [ghost]) == CollisionResult((), True)


def test_ghost_in_the_next_cell_but_far_does_not_hit() -> None:
    """Being in a neighbour cell is not enough: the distance counts."""
    ghost = FakeGhost(Point(2.0, 3.0), Position(2, 3))
    assert not check_collisions(PLAYER, [ghost]).player_hit


def test_player_and_ghost_that_cross_in_a_corridor_hit() -> None:
    """They never stand on the same cell, but they pass through each other."""
    player = Point(1.0, 1.4)
    ghost = FakeGhost(Point(1.0, 1.6), Position(1, 2))
    assert check_collisions(player, [ghost]).player_hit


def test_the_radius_can_be_changed() -> None:
    """A bigger radius makes ghosts that were too far touch the player."""
    ghost = FakeGhost(Point(2.0, 2.75), Position(2, 3))
    assert not check_collisions(PLAYER, [ghost]).player_hit
    assert check_collisions(PLAYER, [ghost], radius=1.0).player_hit


def test_distance_is_measured_in_a_straight_line() -> None:
    """A ghost on the diagonal is closer than the sum of its two offsets."""
    ghost = FakeGhost(Point(2.3, 2.3), Position(2, 2))
    assert check_collisions(PLAYER, [ghost]).player_hit


def test_ghost_exactly_at_the_radius_does_not_touch() -> None:
    """The distance must be under the radius, not equal to it."""
    ghost = FakeGhost(Point(2.0, 2.5), Position(2, 2))
    assert not check_collisions(PLAYER, [ghost]).player_hit


def test_edible_ghost_is_eaten_where_it_was() -> None:
    """The player is not hit and the event says the ghost cell."""
    ghost = FakeGhost(Point(2.0, 2.25), Position(2, 2), edible=True)
    assert check_collisions(PLAYER, [ghost]) == CollisionResult(
        (GhostEaten(Position(2, 2)),), False
    )


def test_several_edible_ghosts_can_be_eaten_at_once() -> None:
    """Each one gives its own event, in order."""
    first = FakeGhost(Point(2.0, 2.0), Position(2, 2), edible=True)
    second = FakeGhost(Point(2.25, 2.0), Position(2, 2), edible=True)
    assert check_collisions(PLAYER, [first, second]).eaten == (
        GhostEaten(Position(2, 2)),
        GhostEaten(Position(2, 2)),
    )


def test_an_edible_ghost_before_a_normal_one_is_still_eaten() -> None:
    """The ghosts are checked in order, so the first one counts."""
    edible = FakeGhost(Point(2.0, 2.0), Position(2, 2), edible=True)
    normal = FakeGhost(Point(2.0, 2.0), Position(2, 2))
    assert check_collisions(PLAYER, [edible, normal]) == CollisionResult(
        (GhostEaten(Position(2, 2)),), True
    )


def test_a_normal_ghost_stops_the_check() -> None:
    """After the player is hit, the ghosts behind it are not checked."""
    normal = FakeGhost(Point(2.0, 2.0), Position(2, 2))
    edible = FakeGhost(Point(2.0, 2.0), Position(2, 2), edible=True)
    assert check_collisions(PLAYER, [normal, edible]) == CollisionResult(
        (), True
    )


def test_ghost_out_of_play_does_not_hit_the_player() -> None:
    """A ghost that waits to come back cannot touch anybody."""
    ghost = FakeGhost(PLAYER, Position(2, 2), in_play=False)
    assert check_collisions(PLAYER, [ghost]) == CollisionResult((), False)


def test_edible_ghost_out_of_play_is_not_eaten_again() -> None:
    """The points of a ghost are given only once."""
    ghost = FakeGhost(PLAYER, Position(2, 2), edible=True, in_play=False)
    assert check_collisions(PLAYER, [ghost]) == CollisionResult((), False)


def test_ghost_out_of_play_does_not_hide_the_ones_after_it() -> None:
    """The check goes on with the next ghost."""
    away = FakeGhost(PLAYER, Position(2, 2), in_play=False)
    near = FakeGhost(PLAYER, Position(2, 2))
    assert check_collisions(PLAYER, [away, near]) == CollisionResult((), True)
