"""The state machine that keeps the current scene and switches between them."""

import logging
from collections.abc import Callable

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Scene
from pacman.ui.scenes.error import ErrorScene

logger = logging.getLogger(__name__)


class SceneManager:
    """Keeps the current scene and switches when a scene asks for it.

    An error raised by a scene never reaches the loop. It is logged as one
    line, with the traceback only at the DEBUG level, and it is shown on an
    ``ErrorScene``.
    """

    def __init__(self) -> None:
        """Create a manager with no scene yet."""
        self._current: Scene | None = None
        self._pending: Scene | None = None
        self._running = True

    @property
    def running(self) -> bool:
        """Whether the game is still running."""
        return self._running

    def start(self, scene: Scene) -> None:
        """Show the first scene of the game.

        Args:
            scene: The scene to show first.
        """
        self._current = scene

    def go_to(self, scene: Scene) -> None:
        """Show ``scene`` from the next step on.

        Args:
            scene: The screen to show next.
        """
        self._pending = scene

    def quit(self) -> None:
        """Stop the game."""
        self._running = False

    def update(self, dt: float) -> None:
        """Update the current scene, then switch if it asked to.

        Args:
            dt: Seconds of game time in this step.
        """
        if self._current is not None:
            self._guard(self._current.update, dt)
        self._apply_pending()

    def handle_key(self, key: Key) -> None:
        """Send a key to the current scene, then switch if it asked to.

        Args:
            key: The key that was pressed.
        """
        if self._current is not None:
            self._guard(self._current.handle_key, key)
        self._apply_pending()

    def draw(self, renderer: Renderer) -> None:
        """Draw the current scene.

        Args:
            renderer: The renderer to draw with.
        """
        if self._current is not None:
            self._guard(self._current.draw, renderer)

    def _guard(self, action: Callable[..., None], *args: object) -> None:
        """Call a method of the scene, and handle any error it raises.

        Args:
            action: The method of the current scene to call.
            *args: The arguments for the method.
        """
        try:
            action(*args)
        except Exception as error:
            self._fail(error)

    def _fail(self, error: Exception) -> None:
        """Log an error and show it, or close if the error screen failed.

        Args:
            error: The exception raised by a scene.
        """
        message = str(error) or type(error).__name__
        logger.error("unexpected error: %s", message)
        logger.debug("details of the error", exc_info=error)
        if isinstance(self._current, ErrorScene):
            self._running = False
            return
        self._pending = ErrorScene(self, message)

    def _apply_pending(self) -> None:
        """Make the pending scene the current one."""
        if self._pending is not None:
            self._current = self._pending
            self._pending = None
