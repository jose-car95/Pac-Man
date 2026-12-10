"""The images that text is written on: panels and whole screens.

A panel is one image, with its border and its shadow already drawn, centred
in the window. There are two: the small one for the menus and the large one
for the instructions. The end screens and the highscores are images as big
as the window, with their title already drawn and a frame for the text.

The text is centred with an approximate width; a line longer than its panel
would come out of its sides.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from pacman.ui.backend.renderer import Renderer
from pacman.ui.layout import WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.text import (
    LINE_HEIGHT,
    TEXT_COLOR,
    block_x,
    centered_x
)


class Align(Enum):
    """How the lines of a panel are placed from left to right."""

    TITLE_AND_BLOCK = "title and block"
    """The first line centred on its own, the others as one block."""

    BLOCK = "block"
    """All the lines start in the same column."""

    CENTRED = "centred"
    """Each line centred on its own."""


@dataclass(frozen=True)
class Panel:
    """One of the images that text is written on.

    Attributes:
        name: File of ``assets/sprites``, without ``.png``.
        width: Width of the image in pixels, shadow included.
        height: Height of the image in pixels, shadow included.
        text_middle: Pixels from the top of the image to the middle of the
            place left free for the text.
        align: How the lines are placed from left to right.
    """

    name: str
    width: int
    height: int
    text_middle: int
    align: Align = Align.TITLE_AND_BLOCK


SMALL_PANEL = Panel("panel_small", 408, 336, text_middle=168)
"""For a menu: a title and a few options."""

LARGE_PANEL = Panel("panel_large", 848, 708, text_middle=354)
"""For a screen of text, up to 14 lines."""

VICTORY_SCREEN = Panel(
    "screen_victory", WINDOW_WIDTH, WINDOW_HEIGHT, 690, Align.CENTRED
)
"""The end of a won game. Its frame is 520x220 pixels at (480, 580)."""

GAME_OVER_SCREEN = Panel(
    "screen_game_over", WINDOW_WIDTH, WINDOW_HEIGHT, 690, Align.CENTRED
)
"""The end of a lost game. Its frame is 520x220 pixels at (480, 580)."""

HIGHSCORES_SCREEN = Panel(
    "screen_highscores", WINDOW_WIDTH, WINDOW_HEIGHT, 455, Align.BLOCK
)
"""The best scores. Its frame is 560x470 pixels at (460, 220)."""

END_SCREENS = {"VICTORY": VICTORY_SCREEN, "GAME OVER": GAME_OVER_SCREEN}
"""The screen of each way a game can end, by its title."""


def draw_menu_box(
    renderer: Renderer,
    sprites: SpriteSheet,
    lines: Sequence[str],
    panel: Panel = SMALL_PANEL
) -> None:
    """Draw a panel in the middle of the window, with lines inside it.

    The panel is drawn first, so the text stays on top of it. The lines are
    centred from top to bottom around the ``text_middle`` of the panel, and
    placed from left to right as its ``align`` says.

    Args:
        renderer: The renderer to draw with.
        sprites: Where the image of the panel comes from.
        lines: The texts to write, from top to bottom. There must be at
            least one.
        panel: The panel to write them in.
    """
    panel_top = (WINDOW_HEIGHT - panel.height) // 2
    renderer.draw_image(
        sprites.image(renderer, panel.name),
        (WINDOW_WIDTH - panel.width) // 2,
        panel_top
    )
    top = panel_top + panel.text_middle - len(lines) * LINE_HEIGHT // 2
    for number, (line, x) in enumerate(zip(lines, _columns(lines, panel))):
        renderer.draw_text(line, x, top + number * LINE_HEIGHT, TEXT_COLOR)


def _columns(lines: Sequence[str], panel: Panel) -> list[int]:
    """Find where each line starts, from left to right.

    Args:
        lines: The texts to write. There must be at least one.
        panel: The panel they are written in.

    Returns:
        The pixels from the left edge of the window, one for each line.
    """
    if panel.align is Align.CENTRED:
        return [centered_x(line, 0, WINDOW_WIDTH) for line in lines]
    if panel.align is Align.BLOCK:
        return [block_x(lines, 0, WINDOW_WIDTH)] * len(lines)
    title = centered_x(lines[0], 0, WINDOW_WIDTH)
    if len(lines) == 1:
        return [title]
    body = block_x(lines[1:], 0, WINDOW_WIDTH)
    return [title] + [body] * (len(lines) - 1)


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
