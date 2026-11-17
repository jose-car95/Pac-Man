"""Adapter that builds a Board with the external mazegenerator package.

This is the only module of the project that imports ``mazegenerator``.
"""

import contextlib
import io
import logging

from mazegenerator import MazeGenerator

from pacman.maze.board import GridBoard
from pacman.maze.contracts import Board
from pacman.maze.errors import MazeProviderError

logger = logging.getLogger(__name__)

DEFAULT_ATTEMPTS = 3


class MazeGeneratorProvider:
    """Build mazes with ``mazegenerator``, checking what it returns.

    If a maze is not valid, it tries again with the next seed, so the
    result is still reproducible from the first seed.
    """

    def __init__(self, attempts: int = DEFAULT_ATTEMPTS) -> None:
        """Create the provider.

        Args:
            attempts: How many seeds to try before giving up.

        Raises:
            ValueError: If ``attempts`` is less than 1.
        """
        if attempts < 1:
            raise ValueError("attempts must be at least 1")
        self._attempts = attempts

    def generate(self, rows: int, cols: int, seed: int) -> Board:
        """Build a maze.

        Args:
            rows: Number of rows of the grid.
            cols: Number of columns of the grid.
            seed: Seed of the first attempt. The next ones use ``seed + 1``,
                ``seed + 2`` and so on.

        Returns:
            The generated board.

        Raises:
            MazeProviderError: If no attempt gives a valid maze.
        """
        last_error: MazeProviderError | None = None
        for attempt in range(self._attempts):
            current_seed = seed + attempt
            try:
                return self._generate_once(rows, cols, current_seed)
            except MazeProviderError as error:
                logger.warning(
                    "Maze attempt %d of %d failed with seed %d: %s",
                    attempt + 1, self._attempts, current_seed, error
                )
                last_error = error
        raise MazeProviderError(
            f"Could not build a maze of {rows} rows and {cols} columns "
            f"after {self._attempts} attempts: {last_error}"
        ) from last_error

    def _generate_once(self, rows: int, cols: int, seed: int) -> Board:
        """Call the generator once and check its result.

        Args:
            rows: Number of rows of the grid.
            cols: Number of columns of the grid.
            seed: Seed for the generator.

        Returns:
            The generated board.

        Raises:
            MazeProviderError: If the generator fails or the maze is not
                valid or does not have the requested size.
        """
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                generator = MazeGenerator(
                    size=(cols, rows), perfect=False, seed=seed
                )
                walls = generator.maze
            board = GridBoard(walls)
        except MazeProviderError:
            raise
        except Exception as error:
            raise MazeProviderError(
                f"The maze generator failed: {error!r}"
            ) from error
        finally:
            self._log_output(output.getvalue())
        if board.rows != rows or board.cols != cols:
            raise MazeProviderError(
                f"The generator gave {board.rows} rows and {board.cols} "
                f"columns instead of {rows} and {cols}"
            )
        return board

    @staticmethod
    def _log_output(text: str) -> None:
        """Send what the generator printed to the logger.

        Args:
            text: The captured text.
        """
        for line in text.splitlines():
            logger.warning("mazegenerator: %s", line)
