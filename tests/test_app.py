"""Tests for the start of the game: window, first scene and closing."""

import json
from pathlib import Path

import pytest
from fakes import RecordingRenderer

from pacman.config.models import GameConfig
from pacman.ui.backend.renderer import Key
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


class MenuPicker(RecordingRenderer):
    """Chooses View Highscores in the menu before the frames start."""

    def run(self) -> None:
        """Press DOWN and ENTER, then deliver the frames."""
        assert self.key_down is not None
        self.key_down(Key.DOWN)
        self.key_down(Key.ENTER)
        super().run()


def test_the_scores_are_loaded_from_the_file_at_the_start(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The file is read from the folder the game is run in."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "highscores.json").write_text(
        json.dumps([{"name": "ANA", "points": 300}]), encoding="utf-8"
    )
    renderer = MenuPicker(frames=1)
    run(GameConfig(), renderer, MazeGeneratorProvider())
    assert " 1. ANA  300" in renderer.texts
