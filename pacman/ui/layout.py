"""Sizes and places on the screen, kept in one place.

The window has a strip of text at the top (the HUD) and the maze below
it, centred in the space that is left.
"""

from pacman.maze.contracts import Board

CELL = 36
"""Width and height of one maze cell, and of every sprite, in pixels."""

WINDOW_WIDTH = 1480
"""Width of the window, in pixels. The widest maze (40 cells) takes 1440."""

WINDOW_HEIGHT = 900
"""Height of the window, in pixels. The tallest maze (22 cells) takes 792."""

HUD_HEIGHT = 96
"""Height of the strip above the maze, with room for two lines of text."""


def maze_origin(board: Board) -> tuple[int, int]:
    """Find where the top left corner of the maze is drawn.

    Args:
        board: The maze to draw.

    Returns:
        The pixel (x, y) of the top left corner, so that the maze is
        centred in the space below the HUD.
    """
    x = (WINDOW_WIDTH - board.cols * CELL) // 2
    y = HUD_HEIGHT + (WINDOW_HEIGHT - HUD_HEIGHT - board.rows * CELL) // 2
    return x, y


def cell_to_pixels(
    origin: tuple[int, int], row: float, col: float
) -> tuple[int, int]:
    """Turn a place in the maze into the pixel of its top left corner.

    Args:
        origin: The pixel of the top left corner of the maze.
        row: Row of the place. It can have decimals, between two cells.
        col: Column of the place. It can have decimals, between two cells.

    Returns:
        The pixel (x, y) where the sprite of that place is drawn.
    """
    origin_x, origin_y = origin
    return origin_x + round(col * CELL), origin_y + round(row * CELL)
