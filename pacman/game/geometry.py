"""Small calculations with cells, shared by the ghosts and their strategies."""

from pacman.maze.contracts import Board
from pacman.shared.types import Position


def squared_distance(first: Position, second: Position) -> int:
    """Measure how far two cells are, without the square root.

    The square root does not change which cell is closer, and leaving it
    out keeps the numbers whole, so two distances can be compared exactly.

    Args:
        first: One cell.
        second: The other cell.

    Returns:
        The square of the straight-line distance, in cells.
    """
    return (first.row - second.row) ** 2 + (first.col - second.col) ** 2


def clamp_to_board(board: Board, row: int, col: int) -> Position:
    """Move a place outside the maze to the nearest cell of its edge.

    Args:
        board: The maze that gives the limits.
        row: Row of the place, maybe outside the grid.
        col: Column of the place, maybe outside the grid.

    Returns:
        The same cell if it is inside the grid, or the nearest edge cell.
    """
    return Position(
        min(max(row, 0), board.rows - 1),
        min(max(col, 0), board.cols - 1)
    )
