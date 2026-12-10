"""Tests for the art of the end screens: a background and a big title."""

import struct
from pathlib import Path

import pytest
from fakes import FakeFactory, FakeNavigator, RecordingRenderer

from pacman.ui.backend.renderer import Image
from pacman.ui.layout import WINDOW_WIDTH
from pacman.ui.scenes.message import MessageScene
from pacman.ui.scenes.name_entry import NameEntryScene
from pacman.ui.views.end_screen import (
    BOX_TOP,
    TITLE_WIDTHS,
    TITLE_Y,
    draw_end_art,
)
from pacman.ui.views.sprite_names import end_art_names
from pacman.ui.views.sprites import SPRITES_DIR, SpriteSheet

ENDINGS = [
    ("GAME OVER", "end_background_gameover", "title_game_over"),
    ("VICTORY", "end_background_victory", "title_victory"),
]
"""Each way to end a game, with its background and its title."""


class ImageRenderer(RecordingRenderer):
    """Remembers the name and the place of every image drawn."""

    def __init__(self) -> None:
        """Start with nothing drawn."""
        super().__init__()
        self.images: list[tuple[str, int, int]] = []

    def load_image(self, path: Path) -> Image:
        """Give an image that remembers the name of its file."""
        return Image(path.stem)

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Record the image and its place."""
        self.images.append((str(image), x, y))


def png_width(name: str) -> int:
    """Read the width of a sprite from the header of its file.

    Args:
        name: Name of the sprite, without ``.png``.

    Returns:
        The width in pixels.
    """
    content = (SPRITES_DIR / f"{name}.png").read_bytes()
    return int(struct.unpack(">I", content[16:20])[0])


@pytest.mark.parametrize(("title", "background", "big"), ENDINGS)
def test_each_ending_has_its_own_images(
    title: str, background: str, big: str
) -> None:
    """Winning and losing do not share a background or a title."""
    assert end_art_names(title) == (background, big)


def test_a_text_that_is_not_an_ending_has_no_images() -> None:
    """The screens of text, such as the highscores, keep their look."""
    assert end_art_names("HIGHSCORES") is None


@pytest.mark.parametrize(("title", "background", "big"), ENDINGS)
def test_the_background_goes_first_and_the_title_is_centred(
    title: str, background: str, big: str
) -> None:
    """The background covers the window; the title is under no other image."""
    renderer = ImageRenderer()
    assert draw_end_art(renderer, SpriteSheet(), title) is True
    title_x = (WINDOW_WIDTH - png_width(big)) // 2
    assert renderer.images == [
        (background, 0, 0),
        (big, title_x, TITLE_Y),
    ]


def test_no_images_are_drawn_for_another_text() -> None:
    """The function says so and leaves the window as it was."""
    renderer = ImageRenderer()
    assert draw_end_art(renderer, SpriteSheet(), "HIGHSCORES") is False
    assert renderer.images == []


def test_the_widths_in_the_code_are_the_widths_of_the_files() -> None:
    """The title is centred with these numbers, so they must be right."""
    for name, width in TITLE_WIDTHS.items():
        assert png_width(name) == width


@pytest.mark.parametrize(("title", "background", "big"), ENDINGS)
def test_the_name_screen_draws_the_art_before_the_box(
    title: str, background: str, big: str
) -> None:
    """The images come first, then the box in the quiet area."""
    scene = NameEntryScene(FakeNavigator(), FakeFactory(), title, 10)
    renderer = ImageRenderer()
    scene.draw(renderer)
    assert [name for name, _, _ in renderer.images[:2]] == [background, big]
    boxes = [y for _, _, y in renderer.images[2:]]
    assert min(boxes) == BOX_TOP


def test_the_screen_of_a_cheated_game_has_the_art_too() -> None:
    """The message of a game with cheats shows the same images."""
    lines = ["VICTORY", "SCORE 0", "CHEATS USED: THE SCORE IS NOT SAVED"]
    scene = MessageScene(FakeNavigator(), FakeFactory(), lines)
    renderer = ImageRenderer()
    scene.draw(renderer)
    assert [name for name, _, _ in renderer.images[:2]] == [
        "end_background_victory",
        "title_victory",
    ]
    assert "VICTORY" not in renderer.texts
