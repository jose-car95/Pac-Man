"""Contracts of the maze layer: what the rest of the game can ask for."""

from typing import Protocol

from pacman.shared.types import Direction, Position


class Board(Protocol):
    """A read-only maze grid.

    Every cell has a position (row, col). Some cells cannot be walked on,
    for example the ones that draw the "42" pattern of the generator.
    """

    @property
    def rows(self) -> int:
        """Number of rows of the grid."""
        ...

    @property
    def cols(self) -> int:
        """Number of columns of the grid."""
        ...

    @property
    def start_cell(self) -> Position:
        """Cell where the player starts."""
        ...

    def can_move(self, position: Position, direction: Direction) -> bool:
        """Tell whether a step from a cell is allowed.

        Args:
            position: The cell the step starts from.
            direction: The direction of the step.

        Returns:
            True if there is no wall in that direction and the next cell
            is inside the grid and walkable. False otherwise.
        """
        ...

    def walkable_cells(self) -> frozenset[Position]:
        """Return every cell that can be walked on.

        Returns:
            The cells that are not closed on all four sides.
        """
        ...

    def corners(self) -> tuple[Position, Position, Position, Position]:
        """Return the four corners of the grid.

        Returns:
            The corners in this order: top-left, top-right, bottom-left
            and bottom-right.
        """
        ...


class MazeProvider(Protocol):
    """Something able to build a Board for a level."""

    def generate(self, rows: int, cols: int, seed: int) -> Board:
        """Build a maze.

        Args:
            rows: Number of rows of the grid.
            cols: Number of columns of the grid.
            seed: Seed that makes the maze reproducible.

        Returns:
            The generated board.

        Raises:
            MazeProviderError: If the generator fails or its result is
                not a valid maze.
        """
        ...
