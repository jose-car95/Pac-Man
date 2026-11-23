"""Tests for the shy ghost: it chases from afar and goes home when close."""

from pacman.game.ai.shy import SHY_DISTANCE, ShyChase
from pacman.game.contracts import ChaseContext, ChaseStrategy
from pacman.maze.board import GridBoard
from pacman.shared.types import Direction, Position

ROWS = 10
COLS = 10
BOTTOM_LEFT = Position(ROWS - 1, 0)
BOARD = GridBoard(
    [[9] + [1] * (COLS - 2) + [3]]
    + [[8] + [0] * (COLS - 2) + [2] for _ in range(ROWS - 2)]
    + [[12] + [4] * (COLS - 2) + [6]]
)
GHOST = Position(0, 0)


def make_context(player: Position) -> ChaseContext:
    """Build what the ghost knows, on the open 10x10 board.

    Args:
        player: Cell of the player.

    Returns:
        The context of the game.
    """
    return ChaseContext(
        board=BOARD,
        player=player,
        player_direction=Direction.RIGHT,
        ghosts=(GHOST,),
    )


def test_shy_follows_the_chase_strategy_contract() -> None:
    """The game can use it wherever a ChaseStrategy is expected."""
    strategy: ChaseStrategy = ShyChase()
    assert strategy.target(GHOST, make_context(Position(0, 9))) == (
        Position(0, 9)
    )


def test_far_player_is_chased() -> None:
    """More than SHY_DISTANCE cells away: the target is the player."""
    player = Position(0, SHY_DISTANCE + 1)
    assert ShyChase().target(GHOST, make_context(player)) == player


def test_player_at_exactly_the_distance_makes_it_go_home() -> None:
    """At SHY_DISTANCE the ghost is already shy: it goes to its corner."""
    player = Position(0, SHY_DISTANCE)
    target = ShyChase().target(GHOST, make_context(player))
    assert target == BOTTOM_LEFT


def test_close_player_makes_it_go_home() -> None:
    """Near the player the target is the corner, not the player."""
    target = ShyChase().target(GHOST, make_context(Position(0, 2)))
    assert target == BOTTOM_LEFT


def test_diagonal_distance_counts_in_a_straight_line() -> None:
    """Distance is straight-line: (6, 6) is far, (5, 5) is close."""
    strategy = ShyChase()
    far = Position(6, 6)
    close = Position(5, 5)
    assert strategy.target(GHOST, make_context(far)) == far
    assert strategy.target(GHOST, make_context(close)) == BOTTOM_LEFT


def test_the_distance_is_measured_from_the_ghost() -> None:
    """The same player is far from one ghost and close to another."""
    player = Position(0, 9)
    far_ghost = Position(0, 0)
    close_ghost = Position(0, 5)
    strategy = ShyChase()
    assert strategy.target(far_ghost, make_context(player)) == player
    assert strategy.target(close_ghost, make_context(player)) == BOTTOM_LEFT
