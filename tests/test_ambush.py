"""Tests for the ambush: the ghost that aims ahead of the player."""

from pacman.game.ai.ambush import AHEAD, AmbushChase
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
GHOST = Position(0, 0)


def make_context(
    player: Position, direction: Direction | None
) -> ChaseContext:
    """Build what the ghost knows, on the open 5x5 board.

    Args:
        player: Cell of the player.
        direction: Direction the player is moving in, or None.

    Returns:
        The context of the game.
    """
    return ChaseContext(
        board=OPEN_5X5,
        player=player,
        player_direction=direction,
        ghosts=(GHOST,),
    )


def test_ambush_follows_the_chase_strategy_contract() -> None:
    """The game can use it wherever a ChaseStrategy is expected."""
    strategy: ChaseStrategy = AmbushChase()
    context = make_context(Position(2, 2), Direction.RIGHT)
    assert strategy.target(GHOST, context) == Position(2, 4)


def test_stopped_player_is_the_target() -> None:
    """Without a direction there is no ahead: aim at the player."""
    context = make_context(Position(2, 1), None)
    assert AmbushChase().target(GHOST, context) == Position(2, 1)


def test_aims_ahead_of_the_player_when_there_is_room() -> None:
    """Moving down from the top: the target is AHEAD cells below."""
    context = make_context(Position(0, 2), Direction.DOWN)
    assert AmbushChase().target(GHOST, context) == Position(AHEAD, 2)


def test_aims_left_and_up_too() -> None:
    """The direction of the player decides where the ambush aims."""
    strategy = AmbushChase()
    assert strategy.target(
        GHOST, make_context(Position(4, 4), Direction.LEFT)
    ) == Position(4, 0)
    assert strategy.target(
        GHOST, make_context(Position(4, 4), Direction.UP)
    ) == Position(0, 4)


def test_target_outside_the_maze_goes_to_the_edge() -> None:
    """Four cells ahead of the wall is outside: the nearest edge cell."""
    context = make_context(Position(2, 2), Direction.UP)
    assert AmbushChase().target(GHOST, context) == Position(0, 2)
    context = make_context(Position(2, 3), Direction.RIGHT)
    assert AmbushChase().target(GHOST, context) == Position(2, 4)


def test_target_is_always_a_cell_of_the_maze() -> None:
    """Whatever the player does, the target is inside the grid."""
    strategy = AmbushChase()
    for row in range(5):
        for col in range(5):
            for direction in Direction:
                target = strategy.target(
                    GHOST, make_context(Position(row, col), direction)
                )
                assert 0 <= target.row < 5
                assert 0 <= target.col < 5
