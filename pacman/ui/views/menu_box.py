"""The panel that menus are written in, centred in the window.

The main menu, the pause and the name entry draw their lines inside it. The
box is a grid of tiles made from 9 pieces (``panel_tile``): corners, edges
and centre. Its look comes from those images only, so it can be retouched
without changing this code.

The width is fixed: ten tiles, unless a screen asks for more. The title is
centred on its own and the options as one block, with an approximate width
of the text; a line longer than the box would come out of its right edge.
"""

import math
from collections.abc import Sequence

from pacman.ui.backend.renderer import Renderer
from pacman.ui.layout import CELL, WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.views.sprite_names import panel_tile
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.text import (
    LINE_HEIGHT,
    TEXT_COLOR,
    block_x,
    centered_x,
)

BOX_COLUMNS = 10
"""Width of the box, in tiles. Enough for the longest option of a menu."""

PADDING = CELL
"""Pixels between the top and bottom edges of the box and its text."""


def draw_menu_box(
    renderer: Renderer,
    sprites: SpriteSheet,
    lines: Sequence[str],
    top: int | None = None,
    columns: int = BOX_COLUMNS,
) -> None:
    """Draw the box in the middle of the window, with lines inside it.

    The box is as tall as the lines need, rounded up to whole tiles. The
    tiles are drawn first, so the text stays on top of them. The first line
    is the title and is centred on its own. The other lines are centred as
    one block, so they all start in the same column.

    Args:
        renderer: The renderer to draw with.
        sprites: Where the pieces of the box come from.
        lines: The texts to write in the box, from top to bottom: a title
            and at least one more line.
        top: Pixels from the top edge of the window to the box. By default
            the box is centred vertically.
        columns: Width of the box, in tiles. It is centred horizontally.
    """
    box_height = 2 * PADDING + len(lines) * LINE_HEIGHT
    rows = math.ceil(box_height / CELL)
    box_width = columns * CELL
    left = (WINDOW_WIDTH - box_width) // 2
    if top is None:
        top = (WINDOW_HEIGHT - rows * CELL) // 2
    for row in range(rows):
        for column in range(columns):
            name = panel_tile(row, column, rows, columns)
            tile = sprites.image(renderer, name)
            renderer.draw_image(tile, left + column * CELL, top + row * CELL)
    options_x = block_x(lines[1:], left, box_width)
    for number, line in enumerate(lines):
        y = top + PADDING + number * LINE_HEIGHT
        if number == 0:
            x = centered_x(line, left, box_width)
        else:
            x = options_x
        renderer.draw_text(line, x, y, TEXT_COLOR)


def menu_lines(
    title: str, options: Sequence[str], selected: int
) -> list[str]:
    """Write the lines of a menu: its title, then one line per option.

    The selected option starts with "> " and the others with two spaces, so
    every option starts in the same column.

    Args:
        title: The first line, such as "PAUSED".
        options: The texts of the options, in the order they are shown.
        selected: The index of the selected option in ``options``.

    Returns:
        The lines to give to ``draw_menu_box``.
    """
    lines = [title]
    for number, text in enumerate(options):
        line = "> " + text if number == selected else "  " + text
        lines.append(line)
    return lines
