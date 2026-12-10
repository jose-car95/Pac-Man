"""Tests for the plain box that menus are drawn in.

They check what the screens rely on, not exact pixels, so the look of the
box (its size, a border, a shadow) can change without breaking them.
"""

import importlib
from pathlib import Path
from types import ModuleType

from fakes import RecordingRenderer

from pacman.ui.backend.renderer import Color, Image
from pacman.ui.layout import CELL, HUD_HEIGHT, WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.views.sprites import SpriteSheet

PAUSE = ["PAUSED", "> Resume", "  Main menu"]
"""The lines of the pause menu."""

MAIN_MENU = [
    "PAC-MAN",
    "> Start Game",
    "  View Highscores",
    "  Instructions",
    "  Exit",
]
"""The longest menu the box has to hold (#18)."""


class BoxRenderer(RecordingRenderer):
    """Remembers every tile and text, where it went and in which order."""

    def __init__(self) -> None:
        """Start with nothing drawn."""
        super().__init__()
        self.tiles: list[tuple[int, int]] = []
        self.pieces: dict[tuple[int, int], str] = {}
        self.lines: list[tuple[str, int, int]] = []
        self.order: list[str] = []

    def load_image(self, path: Path) -> Image:
        """Give an image that remembers the name of its file."""
        return Image(path.stem)

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Record a tile of the box, its place and which piece it is."""
        self.tiles.append((x, y))
        self.pieces[(x, y)] = str(image)
        self.order.append("tile")

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Record a text and its place."""
        super().draw_text(text, x, y, color)
        self.lines.append((text, x, y))
        self.order.append("text")


def load_menu_box() -> ModuleType:
    """Import the module of the box.

    It is imported inside each test, so a missing module fails each test
    on its own instead of stopping the whole file.

    Returns:
        The ``pacman.ui.views.menu_box`` module.
    """
    return importlib.import_module("pacman.ui.views.menu_box")


def draw(lines: list[str]) -> BoxRenderer:
    """Draw a box with some lines and return what was drawn.

    Args:
        lines: The texts to write in the box.

    Returns:
        The renderer, with the tiles and texts it was given.
    """
    renderer = BoxRenderer()
    load_menu_box().draw_menu_box(renderer, SpriteSheet(), lines)
    return renderer


def bounds(tiles: list[tuple[int, int]]) -> tuple[int, int, int, int]:
    """Find the rectangle covered by some tiles.

    Args:
        tiles: The top left pixel of each tile.

    Returns:
        Left, top, right and bottom edges, in pixels.
    """
    left = min(x for x, _ in tiles)
    top = min(y for _, y in tiles)
    right = max(x for x, _ in tiles) + CELL
    bottom = max(y for _, y in tiles) + CELL
    return left, top, right, bottom


def test_the_tiles_fill_a_whole_rectangle() -> None:
    """No gaps and no tile twice: one tile per cell of the rectangle."""
    tiles = draw(PAUSE).tiles
    left, top, right, bottom = bounds(tiles)
    expected = {
        (x, y)
        for x in range(left, right, CELL)
        for y in range(top, bottom, CELL)
    }
    assert sorted(tiles) == sorted(expected)


def test_the_box_is_centred_in_the_window() -> None:
    """The same room is left on both sides, and above and below."""
    left, top, right, bottom = bounds(draw(PAUSE).tiles)
    assert abs(left - (WINDOW_WIDTH - right)) <= 1
    assert abs(top - (WINDOW_HEIGHT - bottom)) <= 1


def test_the_lines_are_written_one_under_the_other() -> None:
    """Top to bottom, in the order given; the options share one column."""
    lines = draw(PAUSE).lines
    assert [text for text, _, _ in lines] == PAUSE
    assert len({x for _, x, _ in lines[1:]}) == 1
    heights = [y for _, _, y in lines]
    assert heights == sorted(heights)
    assert len(set(heights)) == len(heights)


def test_the_title_is_centred_over_the_box() -> None:
    """The title leaves the same room on its left and on its right (#70)."""
    renderer = draw(MAIN_MENU)
    left, _, right, _ = bounds(renderer.tiles)
    title, x, _ = renderer.lines[0]
    text = importlib.import_module("pacman.ui.views.text")
    width = len(title) * text.CHARACTER_WIDTH
    assert abs((x - left) - (right - (x + width))) <= 1


def test_every_line_is_inside_the_box() -> None:
    """The text starts inside the box and ends above its bottom edge."""
    renderer = draw(PAUSE)
    left, top, right, bottom = bounds(renderer.tiles)
    text_height = 24
    for _, x, y in renderer.lines:
        assert left < x < right
        assert top < y and y + text_height <= bottom


def test_the_options_are_centred_as_one_block() -> None:
    """All options start where the longest one is centred in the box."""
    renderer = draw(MAIN_MENU)
    left, _, right, _ = bounds(renderer.tiles)
    text = importlib.import_module("pacman.ui.views.text")
    expected = text.block_x(MAIN_MENU[1:], left, right - left)
    assert {x for _, x, _ in renderer.lines[1:]} == {expected}


def test_the_box_is_a_panel_of_nine_pieces() -> None:
    """Corners at the corners, edges along the sides, centre inside (#70)."""
    renderer = draw(PAUSE)
    left, top, right, bottom = bounds(renderer.tiles)
    last_x, last_y = right - CELL, bottom - CELL
    pieces = renderer.pieces
    assert pieces[(left, top)] == "panel_top_left"
    assert pieces[(last_x, top)] == "panel_top_right"
    assert pieces[(left, last_y)] == "panel_bottom_left"
    assert pieces[(last_x, last_y)] == "panel_bottom_right"
    assert pieces[(left + CELL, top)] == "panel_top"
    assert pieces[(left + CELL, last_y)] == "panel_bottom"
    assert pieces[(left, top + CELL)] == "panel_left"
    assert pieces[(last_x, top + CELL)] == "panel_right"
    inside = [
        name
        for (x, y), name in pieces.items()
        if left < x < last_x and top < y < last_y
    ]
    assert inside and set(inside) == {"panel_center"}


def test_the_text_is_drawn_over_the_tiles() -> None:
    """All the tiles first: a tile drawn later would hide a text."""
    order = draw(PAUSE).order
    assert order == sorted(order, key=["tile", "text"].index)


def test_a_longer_menu_makes_a_taller_box_that_still_fits() -> None:
    """The main menu has more lines, and its box stays below the HUD."""
    _, pause_top, _, pause_bottom = bounds(draw(PAUSE).tiles)
    renderer = draw(MAIN_MENU)
    left, top, right, bottom = bounds(renderer.tiles)
    assert bottom - top > pause_bottom - pause_top
    assert left >= 0 and right <= WINDOW_WIDTH
    assert top >= HUD_HEIGHT and bottom <= WINDOW_HEIGHT
    assert [text for text, _, _ in renderer.lines] == MAIN_MENU


def test_menu_lines_mark_the_selected_option() -> None:
    """A title, then each option with "> " if selected or two spaces."""
    lines = load_menu_box().menu_lines("PAUSED", ("Resume", "Main menu"), 1)
    assert lines == ["PAUSED", "  Resume", "> Main menu"]


def test_a_box_can_be_placed_lower_and_made_wider() -> None:
    """With a top and a number of columns, the box goes where it is told."""
    renderer = BoxRenderer()
    load_menu_box().draw_menu_box(
        renderer, SpriteSheet(), PAUSE, top=630, columns=12
    )
    left, top, right, _ = bounds(renderer.tiles)
    assert top == 630
    assert right - left == 12 * CELL
    assert abs(left - (WINDOW_WIDTH - right)) <= 1
