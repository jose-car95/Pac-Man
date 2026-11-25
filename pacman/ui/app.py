"""Starts the game: it builds every piece and connects them.

This is the composition root of the UI: the only place that creates the
concrete objects and wires them together.
"""

from pacman.config.models import GameConfig
from pacman.maze.contracts import MazeProvider
from pacman.ui.backend.renderer import Renderer
from pacman.ui.game_loop import GameLoop
from pacman.ui.scenes.factory import GameSceneFactory
from pacman.ui.scenes.manager import SceneManager


WINDOW_WIDTH = 800
"""Width of the window, in pixels."""

WINDOW_HEIGHT = 600
"""Height of the window, in pixels."""

WINDOW_TITLE = "Pac-Man"
"""Text shown in the title bar of the window."""


def run(
    config: GameConfig, renderer: Renderer, provider: MazeProvider
) -> None:
    """Open the window and play until the player closes the game.

    The window is closed at the end, even if something goes wrong.

    Args:
        config: The settings of the game.
        renderer: The graphics backend to draw with.
        provider: Where the mazes come from.
    """
    manager = SceneManager()
    factory = GameSceneFactory(config, provider, manager)
    manager.start(factory.menu())
    loop = GameLoop(manager, renderer)
    try:
        renderer.open_window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
        renderer.on_key_down(loop.on_key)
        renderer.on_quit(loop.on_quit)
        renderer.on_frame(loop.on_frame)
        renderer.run()
    finally:
        renderer.close_window()
