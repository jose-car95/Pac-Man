"""Tests for the unpredictable ghost: it reflects Blinky across a pivot."""

from pacman.game.ai.unpredictable import UnpredictableChase
from pacman.game.contracts import ChaseContext, ChaseStrategy
from pacman.maze.board import GridBoard
from pacman.shared.types import Direction, Position

OPEN_5X5 = GridBoard(
    [
        [9, 1, 1, 1, 3],
        [8, 0, 0, 0, 2],
        [8, 0, 0, 0, 2],
        [8, 0, 0, 0, 2],
        [12, 4, 4, 4, 6],
    ]
)
BLINKY = Position(0, 0)
OTHER = Position(4, 4)
INKY = Position(2, 0)


def make_context(
    player: Position,
    direction: Direction | None,
    blinky: Position = BLINKY,
) -> ChaseContext:
    """Build what the ghost knows, on the open 5x5 board.

    Args:
        player: Cell of the player.
        direction: Direction the player is moving in, or None.
        blinky: Cell of Blinky, the first ghost of the context.

    Returns:
        The context of the game.
    """
    return ChaseContext(
        board=OPEN_5X5,
        player=player,
        player_direction=direction,
        ghosts=(blinky, OTHER),
    )


def test_unpredictable_follows_the_chase_strategy_contract() -> None:
    """The game can use it wherever a ChaseStrategy is expected."""
    strategy: ChaseStrategy = UnpredictableChase()
    context = make_context(Position(2, 2), None)
    assert strategy.target(INKY, context) == Position(4, 4)


def test_stopped_player_reflects_blinky_across_the_player() -> None:
    """With no direction the pivot is the player's cell."""
    context = make_context(Position(2, 2), None)
    assert UnpredictableChase().target(INKY, context) == Position(4, 4)


def test_reflects_blinky_across_the_pivot_ahead() -> None:
    """Moving right from (2, 1): the pivot is (2, 3), Blinky at (2, 0)."""
    context = make_context(Position(2, 1), Direction.RIGHT, Position(2, 0))
    assert UnpredictableChase().target(INKY, context) == Position(2, 4)


def test_target_is_the_pivot_when_blinky_is_on_it() -> None:
    """A point reflected across itself does not move."""
    context = make_context(Position(2, 1), Direction.RIGHT, Position(2, 3))
    assert UnpredictableChase().target(INKY, context) == Position(2, 3)


def test_only_blinky_matters_not_the_other_ghosts() -> None:
    """The second ghost is not used by this strategy."""
    near = make_context(Position(2, 2), None, Position(1, 1))
    far = ChaseContext(
        board=OPEN_5X5,
        player=Position(2, 2),
        player_direction=None,
        ghosts=(Position(1, 1), Position(0, 4)),
    )
    strategy = UnpredictableChase()
    assert strategy.target(INKY, near) == strategy.target(INKY, far)


def test_target_outside_the_maze_goes_to_the_edge() -> None:
    """The reflection can land outside: the nearest edge cell is used."""
    context = make_context(Position(1, 4), Direction.RIGHT, Position(4, 0))
    assert UnpredictableChase().target(INKY, context) == Position(0, 4)


def test_target_is_always_a_cell_of_the_maze() -> None:
    """Whatever the player and Blinky do, the target is inside the grid."""
    strategy = UnpredictableChase()
    for row in range(5):
        for col in range(5):
            for direction in Direction:
                context = make_context(
                    Position(row, col), direction, Position(4 - row, col)
                )
                target = strategy.target(INKY, context)
                assert 0 <= target.row < 5
                assert 0 <= target.col < 5
