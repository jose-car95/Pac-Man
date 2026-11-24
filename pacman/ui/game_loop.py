"""The main loop: a fixed time step that drives the scene manager."""

from pacman.ui.backend.renderer import Renderer
from pacman.ui.scenes.base import SceneManager

STEP = 1.0 / 60.0
"""Seconds of game time in one step of the loop."""

MAX_FRAME = 0.25
"""Longest frame, in seconds, that is turned into steps."""


class GameLoop:
    """Turns the time of each frame into fixed steps, then draws once."""

    def __init__(self, manager: SceneManager, renderer: Renderer) -> None:
        """Create the loop.

        Args:
            manager: The state machine that holds the current scene.
            renderer: The renderer to draw with.
        """
        self._manager = manager
        self._renderer = renderer
        self._accumulator = 0.0

    def on_frame(self, dt: float) -> None:
        """Run the steps that the frame time allows, then draw the frame.

        Args:
            dt: Seconds since the previous frame.
        """
        self._accumulator += min(dt, MAX_FRAME)
        while self._accumulator >= STEP and self._manager.running:
            self._manager.update(STEP)
            self._accumulator -= STEP
        self._renderer.clear()
        self._manager.draw(self._renderer)
        self._renderer.present()
        if not self._manager.running:
            self._renderer.stop()

    def on_quit(self) -> None:
        """Stop the game when the window is closed."""
        self._manager.quit()
        self._renderer.stop()
