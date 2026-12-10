"""Tests for the sprites of the game and for the PNG writer of the tools.

The sprites of the game (``assets/sprites``) can be edited and exported
again at any time, so the tests check what the code relies on: names, size,
transparency and the geometry of the walls.
"""

import struct
from pathlib import Path

import pygame
import pytest

from pacman.maze.board import CLOSED, Wall
from pacman.ui.backend.pygame_backend import PygameRenderer
from pacman.ui.layout import CELL, WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.views.menu_box import (
    GAME_OVER_SCREEN,
    HIGHSCORES_SCREEN,
    LARGE_PANEL,
    SMALL_PANEL,
    VICTORY_SCREEN,
)
from tools.png import SIGNATURE, Pixel, encode_png

ROOT = Path(__file__).resolve().parent.parent
SPRITES = ROOT / "assets" / "sprites"

WALL_COLOR = (45, 95, 235, 255)
FLOOR_COLOR = (10, 15, 44, 255)

WAYS = ("up", "down", "left", "right")
EXPECTED = sorted(
    [f"wall_{walls:02d}" for walls in range(16)]
    + [f"player_{way}_{frame}" for way in WAYS for frame in range(3)]
    + [
        f"ghost_{color}_{way}"
        for color in ("red", "pink", "cyan", "orange")
        for way in WAYS
    ]
    + ["ghost_edible", "ghost_eyes", "pacgum", "super_pacgum"]
    + [
        f"shadow_{side}"
        for side in (
            "right_top", "right", "bottom_left", "bottom", "corner"
        )
    ]
)
"""The images of one maze cell: the sprites and the shadow of the maze."""

LARGE_IMAGES = {
    "background": (WINDOW_WIDTH, WINDOW_HEIGHT),
    SMALL_PANEL.name: (SMALL_PANEL.width, SMALL_PANEL.height),
    LARGE_PANEL.name: (LARGE_PANEL.width, LARGE_PANEL.height),
}
"""The bigger images with transparency, and the size of each one."""

SCREENS = [
    screen.name
    for screen in (VICTORY_SCREEN, GAME_OVER_SCREEN, HIGHSCORES_SCREEN)
]
"""The images of a whole screen. They cover the window, so they may be opaque.
"""


def read_header(content: bytes) -> tuple[int, int, int, int]:
    """Read the size and the kind of image of a PNG file.

    Args:
        content: The bytes of the file.

    Returns:
        Width, height, bits per channel and color type.
    """
    assert content.startswith(SIGNATURE)
    assert content[12:16] == b"IHDR"
    width, height, depth, color_type = struct.unpack(">IIBB", content[16:26])
    return width, height, depth, color_type


def load_pixels(name: str) -> list[list[tuple[int, ...]]]:
    """Read the pixels of a sprite of the game.

    Args:
        name: File name of the sprite, without ``.png``.

    Returns:
        The pixels, indexed ``pixels[row][column]``.
    """
    image = pygame.image.load(str(SPRITES / f"{name}.png"))
    return [
        [
            tuple(image.get_at((column, row)))
            for column in range(image.get_width())
        ]
        for row in range(image.get_height())
    ]


def test_there_is_one_file_for_every_sprite() -> None:
    """The 53 cells and the large images are there, and nothing else."""
    names = sorted(path.stem for path in SPRITES.glob("*.png"))
    assert len(EXPECTED) == 53
    assert names == sorted(EXPECTED + list(LARGE_IMAGES) + SCREENS)


@pytest.mark.parametrize(("name", "size"), LARGE_IMAGES.items())
def test_a_large_image_has_the_size_the_code_expects(
    name: str, size: tuple[int, int]
) -> None:
    """Nothing is scaled, so the file must have the exact size."""
    content = (SPRITES / f"{name}.png").read_bytes()
    assert read_header(content) == (*size, 8, 6)


@pytest.mark.parametrize("name", SCREENS)
def test_a_screen_is_as_big_as_the_window(name: str) -> None:
    """A screen of another size would leave a gap or be cut."""
    content = (SPRITES / f"{name}.png").read_bytes()
    assert read_header(content)[:2] == (WINDOW_WIDTH, WINDOW_HEIGHT)


@pytest.mark.parametrize("name", EXPECTED)
def test_every_sprite_is_one_cell_with_transparency(name: str) -> None:
    """Each file is a PNG of one cell with an alpha channel."""
    content = (SPRITES / f"{name}.png").read_bytes()
    assert read_header(content) == (CELL, CELL, 8, 6)


def test_the_renderer_can_load_every_sprite() -> None:
    """The game's backend accepts all the files."""
    renderer = PygameRenderer()
    renderer.open_window(100, 100, "Sprites")
    try:
        for name in EXPECTED + list(LARGE_IMAGES) + SCREENS:
            renderer.load_image(SPRITES / f"{name}.png")
    finally:
        renderer.close_window()


@pytest.mark.parametrize("walls", range(CLOSED))
def test_a_wall_tile_has_a_line_on_each_closed_side(walls: int) -> None:
    """The middle of a side is the wall color only if it has a wall."""
    pixels = load_pixels(f"wall_{walls:02d}")
    middle = CELL // 2
    sides = {
        Wall.NORTH: (middle, 0),
        Wall.EAST: (CELL - 1, middle),
        Wall.SOUTH: (middle, CELL - 1),
        Wall.WEST: (0, middle),
    }
    for side, (column, row) in sides.items():
        expected = WALL_COLOR if walls & side else FLOOR_COLOR
        assert pixels[row][column] == expected, side


@pytest.mark.parametrize("walls", range(CLOSED + 1))
def test_a_wall_tile_hides_the_background(walls: int) -> None:
    """Every pixel of a cell is opaque, so the maze stands out."""
    pixels = load_pixels(f"wall_{walls:02d}")
    assert all(pixel[3] == 255 for row in pixels for pixel in row)


def test_every_sprite_looks_different() -> None:
    """No two files are the same image: none was exported twice."""
    drawn = {str(load_pixels(name)) for name in EXPECTED}
    assert len(drawn) == len(EXPECTED)


def test_corners_of_characters_are_transparent() -> None:
    """Sprites do not paint a black square over what is behind them."""
    for name in ("player_right_1", "ghost_red_up", "pacgum"):
        pixels = load_pixels(name)
        assert pixels[0][0][3] == 0, name
        assert pixels[CELL - 1][CELL - 1][3] == 0, name


@pytest.mark.parametrize(
    "pixels", [[], [[]], [[(0, 0, 0, 0)], []]]
)
def test_the_png_writer_rejects_a_broken_image(
    pixels: list[list[Pixel]],
) -> None:
    """An empty image or rows of different length are a clear error."""
    with pytest.raises(ValueError):
        encode_png(pixels)
