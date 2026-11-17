"""Tests for the adapter of the external maze generator."""

import logging
from typing import Any

import pytest

from pacman.maze.contracts import Board, MazeProvider
from pacman.maze.errors import MazeProviderError
from pacman.maze.provider import MazeGeneratorProvider
from pacman.shared.types import Direction

GOOD_3X3 = [[9, 1, 3], [8, 0, 2], [12, 4, 6]]
GOOD_2X2 = [[9, 3], [12, 6]]
BAD_VALUE = [[9, 16], [12, 6]]


def install_fake_generator(
    monkeypatch: pytest.MonkeyPatch, outcomes: list[Any]
) -> list[int]:
    """Replace the real generator with one that gives fixed outcomes.

    Args:
        monkeypatch: The pytest fixture used to replace the generator.
        outcomes: One item per call. An exception is raised; anything else
            is returned as the maze.

    Returns:
        A list that fills with the seed of every call.
    """
    seeds: list[int] = []

    class FakeGenerator:
        """Stands for ``MazeGenerator``."""

        def __init__(
            self, size: tuple[int, int], perfect: bool, seed: int
        ) -> None:
            """Give the next outcome."""
            seeds.append(seed)
            outcome = outcomes[len(seeds) - 1]
            if isinstance(outcome, Exception):
                raise outcome
            self.maze = outcome

    monkeypatch.setattr("pacman.maze.provider.MazeGenerator", FakeGenerator)
    return seeds


def describe(board: Board) -> set[tuple[int, int, str]]:
    """List every allowed step of a board, to compare two boards.

    Args:
        board: The board to describe.

    Returns:
        A set of ``(row, col, direction name)`` for each allowed step.
    """
    return {
        (cell.row, cell.col, direction.name)
        for cell in board.walkable_cells()
        for direction in Direction
        if board.can_move(cell, direction)
    }


def test_real_generator_gives_a_board_of_the_requested_size() -> None:
    """Several sizes come out with the same rows and columns asked for."""
    provider = MazeGeneratorProvider()
    for rows, cols in [(10, 14), (21, 21), (22, 40)]:
        board = provider.generate(rows, cols, 42)
        assert (board.rows, board.cols) == (rows, cols)


def test_same_seed_gives_the_same_maze() -> None:
    """The maze can be reproduced from its seed."""
    provider = MazeGeneratorProvider()
    first = provider.generate(15, 15, 7)
    second = provider.generate(15, 15, 7)
    assert first.start_cell == second.start_cell
    assert describe(first) == describe(second)


def test_different_seeds_give_different_mazes() -> None:
    """The seed really changes the maze."""
    provider = MazeGeneratorProvider()
    assert describe(provider.generate(15, 15, 1)) != describe(
        provider.generate(15, 15, 2)
    )


def test_provider_follows_the_maze_provider_contract() -> None:
    """The provider can be used wherever a MazeProvider is expected."""
    provider: MazeProvider = MazeGeneratorProvider()
    assert provider.generate(10, 14, 1).rows == 10


def test_generator_output_goes_to_the_log_not_to_the_screen(
    capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    """The warning that the generator prints becomes a log message."""
    MazeGeneratorProvider().generate(10, 10, 42)
    assert capsys.readouterr().out == ""
    assert any("too small" in message for message in caplog.messages)


def test_a_size_that_breaks_the_real_generator_gives_a_clean_error() -> None:
    """The real generator raises IndexError for 0 columns: no traceback."""
    with pytest.raises(MazeProviderError, match="after 3 attempts"):
        MazeGeneratorProvider().generate(5, 0, 42)


def test_exception_of_the_generator_becomes_maze_provider_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Whatever the generator raises is wrapped and keeps its cause."""
    install_fake_generator(monkeypatch, [KeyError("boom")] * 2)
    with pytest.raises(MazeProviderError, match="boom") as info:
        MazeGeneratorProvider(attempts=2).generate(3, 3, 1)
    assert isinstance(info.value.__cause__, MazeProviderError)


def test_result_that_is_not_a_grid_becomes_maze_provider_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A result with no grid in it does not give a traceback either."""
    install_fake_generator(monkeypatch, [None])
    with pytest.raises(MazeProviderError, match="generator failed"):
        MazeGeneratorProvider(attempts=1).generate(3, 3, 1)


def test_wrong_size_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """A valid maze with another size is not what was asked for."""
    install_fake_generator(monkeypatch, [GOOD_2X2])
    with pytest.raises(MazeProviderError, match="instead of 3 and 3"):
        MazeGeneratorProvider(attempts=1).generate(3, 3, 1)


def test_invalid_maze_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    """The checks of the board are used: its error is not hidden."""
    install_fake_generator(monkeypatch, [BAD_VALUE])
    with pytest.raises(MazeProviderError, match="invalid wall value 16"):
        MazeGeneratorProvider(attempts=1).generate(2, 2, 1)


def test_failed_attempt_is_retried_with_the_next_seed(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """A bad first maze is followed by a good one from seed + 1."""
    seeds = install_fake_generator(
        monkeypatch, [BAD_VALUE, GOOD_2X2, GOOD_3X3]
    )
    caplog.set_level(logging.WARNING)
    board = MazeGeneratorProvider().generate(2, 2, 10)
    assert (board.rows, board.cols) == (2, 2)
    assert seeds == [10, 11]
    assert any("attempt 1 of 3" in message for message in caplog.messages)


def test_every_attempt_failing_raises_maze_provider_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """After the last attempt the error says how many were made."""
    seeds = install_fake_generator(monkeypatch, [BAD_VALUE] * 3)
    with pytest.raises(MazeProviderError, match="after 3 attempts"):
        MazeGeneratorProvider().generate(2, 2, 5)
    assert seeds == [5, 6, 7]


def test_attempts_must_be_at_least_one() -> None:
    """A provider that never tries is a programming mistake."""
    with pytest.raises(ValueError, match="at least 1"):
        MazeGeneratorProvider(attempts=0)
