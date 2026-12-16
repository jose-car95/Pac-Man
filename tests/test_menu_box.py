"""Tests for the panels that menus and screens of text are drawn in."""

import importlib
from pathlib import Path

import pytest
from fakes import FakeFactory, FakeNavigator, RecordingRenderer

from pacman.config.models import GameConfig
from pacman.ui.backend.renderer import Color, Image
from pacman.ui.layout import HUD_HEIGHT, WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.scenes.message import MessageScene
from pacman.ui.views.instructions import instruction_lines
from pacman.ui.views.panels import (
    LARGE_PANEL,
    SMALL_PANEL,
    Panel,
    draw_panel,
    menu_lines
)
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
"""The longest menu the small panel has to hold."""

SHADOW_MARGIN = 24
"""Transparent pixels around the box of a panel image, for its shadow."""

TEXT_HEIGHT = 24
"""Height of a line of text, in pixels."""


class BoxRenderer(RecordingRenderer):
    """Remembers every image and text, where it went and in which order."""

    def __init__(self) -> None:
        """Start with nothing drawn."""
        super().__init__()
        self.images: list[tuple[str, int, int]] = []
        self.lines: list[tuple[str, int, int]] = []
        self.order: list[str] = []

    def load_image(self, path: Path) -> Image:
        """Give an image that remembers the name of its file."""
        return Image(path.stem)

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Record an image and its place."""
        self.images.append((str(image), x, y))
        self.order.append("image")

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Record a text and its place."""
        super().draw_text(text, x, y, color)
        self.lines.append((text, x, y))
        self.order.append("text")


def draw(lines: list[str], panel: Panel = SMALL_PANEL) -> BoxRenderer:
    """Draw a panel with some lines and return what was drawn.

    Args:
        lines: The texts to write in the panel.
        panel: The panel to use.

    Returns:
        The renderer, with the images and texts it was given.
    """
    renderer = BoxRenderer()
    draw_panel(renderer, SpriteSheet(), lines, panel)
    return renderer


@pytest.mark.parametrize("panel", [SMALL_PANEL, LARGE_PANEL])
def test_the_panel_is_one_image_centred_in_the_window(panel: Panel) -> None:
    """The same room is left on both sides, and above and below."""
    [(name, x, y)] = draw(PAUSE, panel).images
    assert name == panel.name
    assert abs(x - (WINDOW_WIDTH - x - panel.width)) <= 1
    assert abs(y - (WINDOW_HEIGHT - y - panel.height)) <= 1
    assert y >= HUD_HEIGHT


def test_the_lines_are_written_one_under_the_other() -> None:
    """Top to bottom, in the order given; the options share one column."""
    lines = draw(PAUSE).lines
    assert [text for text, _, _ in lines] == PAUSE
    assert len({x for _, x, _ in lines[1:]}) == 1
    heights = [y for _, _, y in lines]
    assert heights == sorted(heights)
    assert len(set(heights)) == len(heights)


def test_the_title_and_the_options_are_centred() -> None:
    """The title on its own, the options as one block."""
    lines = draw(MAIN_MENU).lines
    text = importlib.import_module("pacman.ui.views.text")
    assert lines[0][1] == text.centered_x(MAIN_MENU[0], 0, WINDOW_WIDTH)
    block = text.block_x(MAIN_MENU[1:], 0, WINDOW_WIDTH)
    assert {x for _, x, _ in lines[1:]} == {block}


@pytest.mark.parametrize(
    ("lines", "panel"),
    [
        (MAIN_MENU, SMALL_PANEL),
        (instruction_lines(GameConfig()), LARGE_PANEL),
    ],
)
def test_every_line_is_inside_its_panel(
    lines: list[str], panel: Panel
) -> None:
    """The longest menu and the longest screen of text both fit."""
    renderer = draw(lines, panel)
    [(_, left, top)] = renderer.images
    text = importlib.import_module("pacman.ui.views.text")
    for line, x, y in renderer.lines:
        assert x >= left + SHADOW_MARGIN
        end = x + len(line.rstrip()) * text.CHARACTER_WIDTH
        assert end <= left + panel.width - SHADOW_MARGIN
        assert y >= top + SHADOW_MARGIN
        assert y + TEXT_HEIGHT <= top + panel.height - SHADOW_MARGIN


def test_the_text_is_drawn_over_the_panel() -> None:
    """The panel first: drawn later, it would hide the text."""
    order = draw(PAUSE).order
    assert order == ["image"] + ["text"] * len(PAUSE)


def test_a_screen_with_only_a_title_is_drawn() -> None:
    """The empty highscores are a single line."""
    renderer = BoxRenderer()
    scene = MessageScene(
        FakeNavigator(),
        FakeFactory(),
        SpriteSheet(),
        ["NO HIGHSCORES"]
    )
    scene.draw(renderer)
    assert "NO HIGHSCORES" in [text for text, _, _ in renderer.lines]


def test_menu_lines_mark_the_selected_option() -> None:
    """A title, then each option with "> " if selected or two spaces."""
    lines = menu_lines("PAUSED", ("Resume", "Main menu"), 1)
    assert lines == ["PAUSED", "  Resume", "> Main menu"]
