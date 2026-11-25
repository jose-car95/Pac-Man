"""Writing lines of text on the screen, one under the other."""

from collections.abc import Sequence

from pacman.ui.backend.renderer import Color, Renderer

TEXT_COLOR: Color = (255, 255, 255)
"""Color of the text of the simple screens."""

MARGIN = 20
"""Pixels between the edges of the window and the text."""

LINE_HEIGHT = 40
"""Pixels from the top of one line of text to the top of the next."""


def draw_lines(
    renderer: Renderer, lines: Sequence[str], first_line: int = 0
) -> None:
    """Write lines of text, one under the other, from the top left.

    Args:
        renderer: The renderer to draw with.
        lines: The texts to write, from top to bottom.
        first_line: Number of the line where the first text goes, to write
            below other text that is already on the screen.
    """
    for number, line in enumerate(lines, start=first_line):
        y = MARGIN + number * LINE_HEIGHT
        renderer.draw_text(line, MARGIN, y, TEXT_COLOR)
