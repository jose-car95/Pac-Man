"""Writing lines of text on the screen, one under the other."""

from collections.abc import Sequence

from pacman.ui.backend.renderer import Color, Renderer
from pacman.ui.layout import WINDOW_HEIGHT

TEXT_COLOR: Color = (255, 255, 255)
"""Color of the text of the simple screens."""

MARGIN = 20
"""Pixels between the edges of the window and the text."""

LINE_HEIGHT = 40
"""Pixels from the top of one line of text to the top of the next."""

HELP_Y = WINDOW_HEIGHT - MARGIN - LINE_HEIGHT
"""Pixels from the top edge to the line of help, the last of the window."""

CHARACTER_WIDTH = 11
"""Approximate width of one character, in pixels.

MLX cannot measure a text, so its width is guessed: number of characters
times this. Measured on the default font at its size, a capital letter
takes 10.7 pixels on average, so a centred title is off by a few pixels
at most.
"""


def centered_x(text: str, left: int, width: int) -> int:
    """Find where a text must start to be centred in a space.

    Args:
        text: The text to centre.
        left: Pixels from the left edge of the window to the space.
        width: Width of the space, in pixels.

    Returns:
        Pixels from the left edge of the window to the start of the text.
    """
    text_width = len(text) * CHARACTER_WIDTH
    return left + (width - text_width) // 2


def block_x(lines: Sequence[str], left: int, width: int) -> int:
    """Find where a block of lines must start to be centred in a space.

    The longest line is centred and the others start in the same column,
    so the block keeps its left edge straight.

    Args:
        lines: The texts of the block. There must be at least one.
        left: Pixels from the left edge of the window to the space.
        width: Width of the space, in pixels.

    Returns:
        Pixels from the left edge of the window to the start of every line.
    """
    return centered_x(max(lines, key=len), left, width)


def draw_lines(
    renderer: Renderer,
    lines: Sequence[str],
    first_line: int = 0,
    x: int = MARGIN,
) -> None:
    """Write lines of text, one under the other, from the top.

    Args:
        renderer: The renderer to draw with.
        lines: The texts to write, from top to bottom.
        first_line: Number of the line where the first text goes, to write
            below other text that is already on the screen.
        x: Pixels from the left edge to the start of every line. By default
            the lines start on the left margin.
    """
    for number, line in enumerate(lines, start=first_line):
        y = MARGIN + number * LINE_HEIGHT
        renderer.draw_text(line, x, y, TEXT_COLOR)


def draw_help(renderer: Renderer, text: str) -> None:
    """Write a line of help, such as the keys of a screen, at the bottom left.

    Args:
        renderer: The renderer to draw with.
        text: The help to write.
    """
    renderer.draw_text(text, MARGIN, HELP_Y, TEXT_COLOR)
