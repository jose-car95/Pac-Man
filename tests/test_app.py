"""Tests for the start of the game: window, first scene and closing."""

from fakes import RecordingRenderer

from pacman.config.models import GameConfig
from pacman.maze.provider import MazeGeneratorProvider
from pacman.ui.app import WINDOW_TITLE, run
from pacman.ui.layout import WINDOW_HEIGHT, WINDOW_WIDTH


def test_the_game_opens_the_window_and_shows_the_menu() -> None:
    """The window has the title asked for, and the menu is drawn."""
    renderer = RecordingRenderer(frames=2)
    run(GameConfig(), renderer, MazeGeneratorProvider())
    assert renderer.opened == (WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    assert "PAC-MAN" in renderer.texts


def test_the_window_is_closed_when_the_game_ends() -> None:
    """Closing happens once, after the loop returns."""
    renderer = RecordingRenderer(frames=3)
    run(GameConfig(), renderer, MazeGeneratorProvider())
    assert renderer.closed == 1
    assert renderer.presents == 3


def test_the_window_is_closed_even_if_the_loop_fails() -> None:
    """An error in the renderer still releases the window."""

    class Broken(RecordingRenderer):
        def run(self) -> None:
            raise RuntimeError("loop broke")

    renderer = Broken()
    try:
        run(GameConfig(), renderer, MazeGeneratorProvider())
    except RuntimeError:
        pass
    assert renderer.closed == 1
