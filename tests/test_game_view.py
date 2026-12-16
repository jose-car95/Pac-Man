"""Tests for the drawing of the game: the maze, its things and the HUD."""

from dataclasses import replace
from pathlib import Path

from fakes import FakeFactory, FakeNavigator, RecordingRenderer

from pacman.config.models import GameConfig
from pacman.game.contracts import Cheat, GameSnapshot, GhostState, GhostView
from pacman.game.session import Session
from pacman.maze.board import GridBoard
from pacman.maze.provider import MazeGeneratorProvider
from pacman.shared.types import Direction, Point, Position
from pacman.ui.backend.renderer import Color, Image
from pacman.ui.layout import (
    HUD_HEIGHT,
    WINDOW_HEIGHT,
    cell_to_pixels,
    maze_origin,
)
from pacman.ui.scenes.pause import PauseScene
from pacman.ui.scenes.playing import PlayingScene
from pacman.ui.views.game_view import GameView
from pacman.ui.views.hud import draw_hud, hud_line
from pacman.ui.views.panels import SMALL_PANEL
from pacman.ui.views.sprites import SpriteSheet

OPEN_3X3 = GridBoard([[9, 1, 3], [8, 0, 2], [12, 4, 6]])
ORIGIN = maze_origin(OPEN_3X3)


class DrawingRenderer(RecordingRenderer):
    """Remembers which sprites and texts were drawn, and where."""

    def __init__(self) -> None:
        """Start with nothing drawn."""
        super().__init__()
        self.drawn: list[tuple[str, int, int]] = []
        self.written: list[tuple[str, int]] = []

    def load_image(self, path: Path) -> Image:
        """Give an image that remembers the name of its file."""
        return Image(path.stem)

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Record the sprite and its place."""
        self.drawn.append((str(image), x, y))

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Record the text and its height on the screen."""
        super().draw_text(text, x, y, color)
        self.written.append((text, y))

    def names(self) -> list[str]:
        """Return the names of the sprites, in the order they were drawn."""
        return [name for name, _, _ in self.drawn]


def make_snapshot(
    player_direction: Direction | None = None, progress: float = 0.0
) -> GameSnapshot:
    """Build the photo of a small game.

    Args:
        player_direction: Direction the player moves in, or None.
        progress: How far the player is towards the next cell.

    Returns:
        A game on the open 3x3 maze, with two dots and two ghosts.
    """
    row_step, col_step = (0, 0)
    if player_direction is not None:
        row_step, col_step = player_direction.value
    return GameSnapshot(
        board=OPEN_3X3,
        player=Position(1, 1),
        player_direction=player_direction,
        player_progress=progress,
        player_point=Point(1 + row_step * progress, 1 + col_step * progress),
        ghosts=(
            GhostView(Point(0.0, 0.0), GhostState.CHASING, Direction.DOWN),
            GhostView(Point(0.0, 1.5), GhostState.EDIBLE, Direction.UP),
        ),
        pacgums=frozenset({Position(1, 0)}),
        super_pacgums=frozenset({Position(2, 2)}),
        score=120,
        lives=2,
        level=3,
        time_left=41.2,
        paused=False,
    )


def draw(snapshot: GameSnapshot, view: GameView) -> DrawingRenderer:
    """Draw one frame and return what was drawn.

    Args:
        snapshot: The game to draw.
        view: The view that draws it.

    Returns:
        The renderer with the record of the frame.
    """
    renderer = DrawingRenderer()
    view.draw(renderer, snapshot)
    return renderer


def place(name: str, row: float, col: float) -> tuple[str, int, int]:
    """Say where a sprite is expected on the 3x3 maze.

    Args:
        name: The sprite.
        row: Its row in the maze.
        col: Its column in the maze.

    Returns:
        The name with the expected pixels.
    """
    return (name, *cell_to_pixels(ORIGIN, row, col))


def test_everything_is_drawn_in_order() -> None:
    """Shadow, walls, then the dots, the player and the ghosts on top."""
    names = draw(make_snapshot(), GameView(SpriteSheet())).names()
    shadow, walls, rest = names[:7], names[7:16], names[16:]
    assert all(name.startswith("shadow_") for name in shadow)
    assert all(name.startswith("wall_") for name in walls)
    assert rest == [
        "pacgum",
        "super_pacgum",
        "player_left_0",
        "ghost_red_down",
        "ghost_edible",
    ]


def test_the_shadow_goes_along_the_right_and_bottom_sides() -> None:
    """One piece per cell just outside a 3x3 maze, and one in the corner."""
    renderer = draw(make_snapshot(), GameView(SpriteSheet()))
    shadow = [
        item for item in renderer.drawn if item[0].startswith("shadow_")
    ]
    assert shadow == [
        place("shadow_right_top", 0, 3),
        place("shadow_right", 1, 3),
        place("shadow_right", 2, 3),
        place("shadow_bottom_left", 3, 0),
        place("shadow_bottom", 3, 1),
        place("shadow_bottom", 3, 2),
        place("shadow_corner", 3, 3),
    ]


def test_each_thing_is_drawn_on_its_place() -> None:
    """Cells, and places between two cells, become pixels in the maze."""
    renderer = draw(make_snapshot(), GameView(SpriteSheet()))
    assert place("wall_09", 0, 0) in renderer.drawn
    assert place("pacgum", 1, 0) in renderer.drawn
    assert place("super_pacgum", 2, 2) in renderer.drawn
    assert place("ghost_edible", 0.0, 1.5) in renderer.drawn


def test_a_moving_player_is_drawn_between_two_cells() -> None:
    """Halfway to the right of (1, 1), with its mouth open."""
    snapshot = make_snapshot(Direction.RIGHT, 0.5)
    renderer = draw(snapshot, GameView(SpriteSheet()))
    assert place("player_right_2", 1.0, 1.5) in renderer.drawn


def test_a_stopped_player_keeps_looking_where_it_looked() -> None:
    """After walking up and stopping, it still looks up."""
    view = GameView(SpriteSheet())
    draw(make_snapshot(Direction.UP, 0.3), view)
    renderer = draw(make_snapshot(None, 0.0), view)
    assert place("player_up_0", 1, 1) in renderer.drawn


def test_the_walls_are_asked_to_the_board_once_per_maze() -> None:
    """The second frame of a level reuses the tiles of the first one."""
    asked: list[Position] = []

    class CountingBoard(GridBoard):
        def can_move(self, position: Position, direction: Direction) -> bool:
            asked.append(position)
            return super().can_move(position, direction)

    board = CountingBoard([[9, 1, 3], [8, 0, 2], [12, 4, 6]])
    asked.clear()
    snapshot = replace(make_snapshot(), board=board)
    view = GameView(SpriteSheet())
    draw(snapshot, view)
    first = len(asked)
    draw(snapshot, view)
    assert first > 0
    assert len(asked) == first
    draw(make_snapshot(), view)
    assert "wall_09" in draw(snapshot, view).names()
    assert len(asked) > first


def test_the_hud_shows_score_lives_level_and_time() -> None:
    """The time is rounded up: 41.2 seconds show as 42."""
    assert hud_line(make_snapshot()) == (
        "SCORE 120   LIVES 2   LEVEL 3   TIME 42"
    )


def test_the_hud_names_the_cheats_that_are_on() -> None:
    """In the order of the cheats, after the time."""
    snapshot = replace(
        make_snapshot(),
        cheats=frozenset({Cheat.THROUGH_WALLS, Cheat.INVINCIBLE}),
        cheated=True,
    )
    assert hud_line(snapshot) == (
        "SCORE 120   LIVES 2   LEVEL 3   TIME 42"
        "   CHEATS: INVINCIBLE, THROUGH WALLS"
    )


def test_the_hud_reminds_that_a_cheat_was_used() -> None:
    """With every trick off, the player still knows the score is lost."""
    snapshot = replace(make_snapshot(), cheated=True)
    assert hud_line(snapshot).endswith("TIME 42   CHEATS USED")


INSTRUCTIONS = "ARROWS or WASD: move   ESC: pause / resume"
"""The keys of the game, as the HUD shows them under the score."""


def test_the_hud_shows_the_instructions_under_the_score() -> None:
    """Two lines: the score line first, then the keys of the game."""
    renderer = DrawingRenderer()
    snapshot = make_snapshot()
    draw_hud(renderer, snapshot)
    assert renderer.texts == [hud_line(snapshot), INSTRUCTIONS]


def test_both_lines_of_the_hud_fit_in_its_strip() -> None:
    """No line of the HUD reaches the maze below it."""
    renderer = DrawingRenderer()
    draw_hud(renderer, make_snapshot())
    line_height = 24
    assert all(y + line_height <= HUD_HEIGHT for _, y in renderer.written)


def test_the_playing_screen_draws_a_real_game() -> None:
    """A real session gives a maze with four ghosts and the HUD above."""
    session = Session(GameConfig(), MazeGeneratorProvider())
    scene = PlayingScene(
        FakeNavigator(),
        FakeFactory(),
        SpriteSheet(),
        session,
        GameView(SpriteSheet())
    )
    renderer = DrawingRenderer()
    scene.draw(renderer)
    names = renderer.names()
    assert "player_left_0" in names
    assert sum(name.startswith("ghost_") for name in names) == 4
    assert min(y for _, _, y in renderer.drawn) >= HUD_HEIGHT
    assert renderer.written[0][0].startswith("SCORE 0")


def test_the_pause_text_is_in_the_hud_or_inside_its_box() -> None:
    """On the biggest level too, no loose text is written over the maze.

    The pause menu is drawn in a panel centred over the board: each text
    is either in the HUD or inside that panel, and the panel is below the
    HUD and inside the window.
    """
    config = GameConfig()
    session = Session(config, MazeGeneratorProvider())
    game = PlayingScene(
        FakeNavigator(),
        FakeFactory(),
        SpriteSheet(),
        session,
        GameView(SpriteSheet())
    )
    pause = PauseScene(
        FakeNavigator(),
        FakeFactory(),
        SpriteSheet(),
        game,
        session
    )
    renderer = DrawingRenderer()
    pause.draw(renderer)
    assert "PAUSED" in [text for text, _ in renderer.written]
    [top] = [y for name, _, y in renderer.drawn if name == SMALL_PANEL.name]
    bottom = top + SMALL_PANEL.height
    assert top >= HUD_HEIGHT
    assert bottom <= WINDOW_HEIGHT
    line_height = 24
    for _, y in renderer.written:
        in_hud = y + line_height <= HUD_HEIGHT
        in_box = top <= y and y + line_height <= bottom
        assert in_hud or in_box
