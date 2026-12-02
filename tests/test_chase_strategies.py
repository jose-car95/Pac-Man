"""Tests for the ways of chasing of the ghosts."""

from pacman.game.ai.ambush import AmbushChase
from pacman.game.ai.direct import DirectChase
from pacman.game.ai.roster import chase_strategies
from pacman.game.ai.shy import ShyChase
from pacman.game.ai.unpredictable import UnpredictableChase
from pacman.game.contracts import ChaseContext, ChaseStrategy
from pacman.maze.board import GridBoard
from pacman.shared.types import Direction, Position

BOARD = GridBoard([[9, 1, 3], [8, 0, 2], [12, 4, 6]])


def make_context(
    player: Position, direction: Direction | None = None
) -> ChaseContext:
    """Build what a ghost knows, on a small open maze.

    Args:
        player: Cell of the player.
        direction: Direction the player is moving in.

    Returns:
        The context, with two ghosts in the corners.
    """
    return ChaseContext(
        board=BOARD,
        player=player,
        player_direction=direction,
        ghosts=(Position(0, 0), Position(2, 2)),
    )


def test_direct_chase_follows_the_chase_strategy_contract() -> None:
    """The game can use it wherever a ChaseStrategy is expected."""
    strategy: ChaseStrategy = DirectChase()
    target = strategy.target(Position(0, 0), make_context(Position(1, 1)))
    assert target == Position(1, 1)


def test_direct_chase_targets_the_player_wherever_it_is() -> None:
    """The target is the cell of the player, for every ghost."""
    strategy = DirectChase()
    for player in (Position(0, 2), Position(2, 0)):
        context = make_context(player, Direction.UP)
        assert strategy.target(Position(0, 0), context) == player
        assert strategy.target(Position(2, 2), context) == player


def test_the_roster_gives_one_strategy_per_corner_in_order() -> None:
    """Blinky, Pinky, Clyde and Inky, one per corner in this order."""
    strategies = chase_strategies()
    assert [type(s) for s in strategies] == [
        DirectChase,
        AmbushChase,
        ShyChase,
        UnpredictableChase,
    ]


def test_the_roster_gives_new_strategies_each_time() -> None:
    """Two games never share a strategy object."""
    first = chase_strategies()
    second = chase_strategies()
    assert all(a is not b for a, b in zip(first, second))
