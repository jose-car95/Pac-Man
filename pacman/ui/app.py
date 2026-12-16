"""Starts the game: it builds every piece and connects them.

This is the composition root of the UI: the only place that creates the
concrete objects and wires them together.
"""

from pathlib import Path

from pacman.config.models import GameConfig
from pacman.highscore.store import load_scores
from pacman.maze.contracts import MazeProvider
from pacman.ui.backend.renderer import Renderer
from pacman.ui.game_loop import GameLoop
from pacman.ui.layout import WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.scenes.factory import GameSceneFactory
from pacman.ui.scenes.manager import SceneManager
from pacman.ui.views.sprites import SpriteSheet

WINDOW_TITLE = "Pac-Man"
"""Text shown in the title bar of the window."""


def run(
    config: GameConfig, renderer: Renderer, provider: MazeProvider
) -> None:
    """Open the window and play until the player closes the game.

    The highscores are loaded from their file before the menu opens. The
    window is closed at the end, even if something goes wrong.

    Args:
        config: The settings of the game.
        renderer: The graphics backend to draw with.
        provider: Where the mazes come from.
    """
    manager = SceneManager()
    scores = load_scores(Path(config.highscore_filename))
    sprites = SpriteSheet()
    factory = GameSceneFactory(config, provider, manager, sprites, scores)
    manager.start(factory.menu())
    loop = GameLoop(manager, renderer, sprites)
    try:
        renderer.open_window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
        renderer.on_key_down(loop.on_key)
        renderer.on_quit(loop.on_quit)
        renderer.on_frame(loop.on_frame)
        renderer.run()
    finally:
        renderer.close_window()
