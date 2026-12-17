"""The main loop: it turns what the window reports into game steps.

The renderer calls ``on_frame``, ``on_key`` and ``on_quit``. Nothing else
connects the window to the scenes.
"""

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.manager import SceneManager
from pacman.ui.views.background import draw_background
from pacman.ui.views.sprites import SpriteSheet

STEP = 1.0 / 60.0
"""Seconds of game time in one step of the loop."""

MAX_FRAME = 0.25
"""Longest frame, in seconds, that is turned into steps."""


class GameLoop:
    """Turns the time of each frame into fixed steps, then draws once.

    Every frame starts with the background, and the current scene draws
    over it.
    """

    def __init__(
        self,
        manager: SceneManager,
        renderer: Renderer,
        sprites: SpriteSheet
    ) -> None:
        """Create the loop.

        Args:
            manager: The state machine that holds the current scene.
            renderer: The renderer to draw with.
            sprites: The images of the game, shared by every screen.
        """
        self._manager = manager
        self._renderer = renderer
        self._sprites = sprites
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
        # Outside the protection of the scenes on purpose: without the
        # background not even the error screen can be drawn. A missing
        # image raises BackendError, which pac-man.py prints as a message.
        draw_background(self._renderer, self._sprites)
        self._manager.draw(self._renderer)
        self._renderer.present()
        if not self._manager.running:
            self._renderer.stop()

    def on_key(self, key: Key) -> None:
        """Send a pressed key to the current scene.

        Args:
            key: The key that was pressed.
        """
        self._manager.handle_key(key)

    def on_quit(self) -> None:
        """Stop the game when the window is closed."""
        self._manager.quit()
        self._renderer.stop()
