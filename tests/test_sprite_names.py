"""Tests for the choice of sprites and for their loading."""

import importlib
from pathlib import Path

import pytest
from fakes import RecordingRenderer

from pacman.game.contracts import GhostState, GhostView
from pacman.maze.board import GridBoard
from pacman.maze.provider import MazeGeneratorProvider
from pacman.shared.types import Direction, Point, Position
from pacman.ui.backend.renderer import Image
from pacman.ui.views.sprite_names import ghost_name, player_name, wall_name
from pacman.ui.views.sprites import SPRITES_DIR, SpriteSheet


def ghost(state: GhostState, facing: Direction = Direction.UP) -> GhostView:
    """Build what the UI knows of a ghost.

    Args:
        state: What the ghost is doing.
        facing: Where it looks.

    Returns:
        The view of the ghost.
    """
    return GhostView(Point(0.0, 0.0), state, facing)


@pytest.mark.parametrize("seed", [1, 42, 99])
def test_wall_tiles_match_the_walls_of_a_real_maze(seed: int) -> None:
    """Asking can_move gives back the wall bits of every cell."""
    board = MazeGeneratorProvider().generate(21, 25, seed)
    assert isinstance(board, GridBoard)
    for row in range(board.rows):
        for col in range(board.cols):
            expected = f"wall_{board._walls[row][col]:02d}"
            assert wall_name(board, Position(row, col)) == expected


@pytest.mark.parametrize(
    ("progress", "frame"), [(0.0, 0), (0.3, 1), (0.6, 2), (0.9, 1)]
)
def test_the_mouth_opens_and_closes_along_a_step(
    progress: float, frame: int
) -> None:
    """Closed, half, open and half again."""
    expected = f"player_left_{frame}"
    assert player_name(Direction.LEFT, progress) == expected


def test_each_ghost_has_the_color_of_its_corner() -> None:
    """Red, pink, orange and cyan, in the order of the corners."""
    chasing = ghost(GhostState.CHASING, Direction.DOWN)
    assert [ghost_name(index, chasing) for index in range(4)] == [
        "ghost_red_down",
        "ghost_pink_down",
        "ghost_orange_down",
        "ghost_cyan_down",
    ]


def test_edible_and_eaten_ghosts_look_different() -> None:
    """Their color does not matter then."""
    assert ghost_name(0, ghost(GhostState.EDIBLE)) == "ghost_edible"
    assert ghost_name(3, ghost(GhostState.EATEN)) == "ghost_eyes"


def test_every_name_that_can_be_chosen_has_a_file() -> None:
    """No name leads to a missing image."""
    names = {
        player_name(way, step / 10)
        for way in Direction
        for step in range(10)
    }
    names |= {
        ghost_name(index, ghost(state, way))
        for index in range(4)
        for state in GhostState
        for way in Direction
    }
    missing = [
        name for name in names
        if not (SPRITES_DIR / f"{name}.png").is_file()
    ]
    assert missing == []


class CountingRenderer(RecordingRenderer):
    """Remembers the files it was asked to load."""

    def __init__(self) -> None:
        """Start with no files."""
        super().__init__()
        self.loaded: list[Path] = []

    def load_image(self, path: Path) -> Image:
        """Record the file and give a new image."""
        self.loaded.append(path)
        return Image(object())


def test_each_sprite_is_loaded_only_once() -> None:
    """The second time the same image comes from memory."""
    renderer = CountingRenderer()
    sheet = SpriteSheet()
    first = sheet.image(renderer, "pacgum")
    again = sheet.image(renderer, "pacgum")
    other = sheet.image(renderer, "ghost_eyes")
    assert first is again
    assert other is not first
    assert renderer.loaded == [
        SPRITES_DIR / "pacgum.png",
        SPRITES_DIR / "ghost_eyes.png",
    ]


@pytest.mark.parametrize(
    ("row", "column", "piece"),
    [
        (0, 0, "panel_top_left"),
        (0, 4, "panel_top"),
        (0, 9, "panel_top_right"),
        (3, 0, "panel_left"),
        (3, 4, "panel_center"),
        (3, 9, "panel_right"),
        (6, 0, "panel_bottom_left"),
        (6, 4, "panel_bottom"),
        (6, 9, "panel_bottom_right"),
    ],
)
def test_each_tile_of_a_panel_is_one_of_nine_pieces(
    row: int, column: int, piece: str
) -> None:
    """Corners, edges and centre of a panel of 7 rows and 10 columns (#70)."""
    names = importlib.import_module("pacman.ui.views.sprite_names")
    assert names.panel_tile(row, column, 7, 10) == piece
