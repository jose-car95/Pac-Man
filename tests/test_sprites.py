"""Tests for the sprites of the game and for the tool kept for reference.

The sprites of the game (``assets/sprites``) can be edited and exported
again at any time, so the tests check what the code relies on: names, size,
transparency and the geometry of the walls.
"""

import struct
import zlib
from pathlib import Path

import pygame
import pytest

from pacman.maze.board import CLOSED, Wall
from pacman.ui.backend.pygame_backend import PygameRenderer
from tools.generate_sprites import SIZE, generate
from tools.png import SIGNATURE, Pixel, encode_png

ROOT = Path(__file__).resolve().parent.parent
SPRITES = ROOT / "assets" / "sprites"
SCRIPT_SPRITES = ROOT / "docs" / "pacman_imagen" / "png_script"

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
)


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


def read_rows(content: bytes) -> bytes:
    """Take the uncompressed rows out of a PNG written by our tool.

    The compressed bytes can differ between versions of zlib, so the tests
    compare the pixels and not the files.

    Args:
        content: The bytes of the file.

    Returns:
        The rows, each with its filter byte before the pixels.
    """
    start = content.index(b"IDAT")
    length = struct.unpack(">I", content[start - 4:start])[0]
    return zlib.decompress(content[start + 4:start + 4 + length])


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
    """The 48 images of the game are there, and nothing else."""
    names = sorted(path.stem for path in SPRITES.glob("*.png"))
    assert len(EXPECTED) == 48
    assert names == EXPECTED


@pytest.mark.parametrize("name", EXPECTED)
def test_every_sprite_is_one_cell_with_transparency(name: str) -> None:
    """Each file is a 24x24 PNG with an alpha channel."""
    content = (SPRITES / f"{name}.png").read_bytes()
    assert read_header(content) == (SIZE, SIZE, 8, 6)


def test_the_renderer_can_load_every_sprite() -> None:
    """The game's backend accepts all the files."""
    renderer = PygameRenderer()
    renderer.open_window(100, 100, "Sprites")
    try:
        for name in EXPECTED:
            renderer.load_image(SPRITES / f"{name}.png")
    finally:
        renderer.close_window()


@pytest.mark.parametrize("walls", range(CLOSED))
def test_a_wall_tile_has_a_line_on_each_closed_side(walls: int) -> None:
    """The middle of a side is painted only if that side has a wall."""
    pixels = load_pixels(f"wall_{walls:02d}")
    middle = SIZE // 2
    sides = {
        Wall.NORTH: (middle, 0),
        Wall.EAST: (SIZE - 1, middle),
        Wall.SOUTH: (middle, SIZE - 1),
        Wall.WEST: (0, middle),
    }
    for side, (column, row) in sides.items():
        expected = 255 if walls & side else 0
        assert pixels[row][column][3] == expected, side


def test_a_closed_cell_is_filled() -> None:
    """The cells of the "42" pattern are not see-through."""
    pixels = load_pixels(f"wall_{int(CLOSED):02d}")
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
        assert pixels[SIZE - 1][SIZE - 1][3] == 0, name


def test_the_reference_sprites_are_the_ones_the_tool_draws(
    tmp_path: Path,
) -> None:
    """A change in the tool must be followed by new files, and vice versa."""
    assert generate(tmp_path) == len(EXPECTED)
    for name in EXPECTED:
        committed = (SCRIPT_SPRITES / f"{name}.png").read_bytes()
        fresh = (tmp_path / f"{name}.png").read_bytes()
        assert read_rows(committed) == read_rows(fresh), name


@pytest.mark.parametrize(
    "pixels", [[], [[]], [[(0, 0, 0, 0)], []]]
)
def test_the_png_writer_rejects_a_broken_image(
    pixels: list[list[Pixel]],
) -> None:
    """An empty image or rows of different length are a clear error."""
    with pytest.raises(ValueError):
        encode_png(pixels)
