"""The scene contract and the state machine that switches between scenes.

A scene is one screen of the game. It updates, reacts to keys and draws
itself. A scene never switches the screen itself: it asks the navigator.
"""

import logging
from typing import Protocol

from pacman.ui.backend.renderer import Color, Key, Renderer

logger = logging.getLogger(__name__)

ERROR_SECONDS = 3.0
"""Seconds an error message stays on the screen before the game closes."""

TEXT_COLOR: Color = (255, 255, 255)
"""Color of the text drawn by the simple screens."""


class Scene(Protocol):
    """One screen of the game."""

    def update(self, dt: float) -> None:
        """Advance the screen by a fixed step.

        Args:
            dt: Seconds of game time in this step.
        """
        ...

    def handle_key(self, key: Key) -> None:
        """React to a key that was pressed.

        Args:
            key: The key that was pressed.
        """
        ...

    def draw(self, renderer: Renderer) -> None:
        """Draw the screen on the renderer.

        Args:
            renderer: The renderer to draw with.
        """
        ...


class Navigator(Protocol):
    """What a scene can ask the state machine to do."""

    def go_to(self, scene: Scene) -> None:
        """Show ``scene`` from the next step of the loop on.

        Args:
            scene: The screen to show next.
        """
        ...

    def quit(self) -> None:
        """Close the game."""
        ...


class Screens(Protocol):
    """The factory of the screens, so that scenes can open each other."""

    def menu(self) -> Scene:
        """Return the main menu."""
        ...

    def new_game(self) -> Scene:
        """Return the playing screen of a new game."""
        ...

    def finished(self, text: str) -> Scene:
        """Return the screens shown when a game ends.

        Args:
            text: The title of the first screen, such as "GAME OVER".
        """
        ...


class ErrorScene:
    """Shows an error message for a few seconds, then closes the game."""

    def __init__(self, navigator: Navigator, message: str) -> None:
        """Create the error screen.

        Args:
            navigator: The state machine, to close the game.
            message: The error text to show.
        """
        self._navigator = navigator
        self._message = message
        self._shown = 0.0

    def update(self, dt: float) -> None:
        """Count the time the message has been shown.

        Args:
            dt: Seconds of game time in this step.
        """
        self._shown += dt
        if self._shown >= ERROR_SECONDS:
            self._navigator.quit()

    def handle_key(self, key: Key) -> None:
        """Ignore the keys: the message closes by itself.

        Args:
            key: The key that was pressed.
        """

    def draw(self, renderer: Renderer) -> None:
        """Draw the title and the message.

        Args:
            renderer: The renderer to draw with.
        """
        renderer.draw_text("Error", 20, 20, TEXT_COLOR)
        renderer.draw_text(self._message, 20, 60, TEXT_COLOR)


class SceneManager:
    """Keeps the current scene and switches when a scene asks for it.

    An error raised by a scene is logged without a traceback and shown on
    an ``ErrorScene``. It never reaches the loop.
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
        current = self._current
        if current is None:
            return
        try:
            current.update(dt)
        except Exception as error:
            self._fail(error)
        self._apply_pending()

    def handle_key(self, key: Key) -> None:
        """Send a key to the current scene, then switch if it asked to.

        Args:
            key: The key that was pressed.
        """
        current = self._current
        if current is None:
            return
        try:
            current.handle_key(key)
        except Exception as error:
            self._fail(error)
        self._apply_pending()

    def draw(self, renderer: Renderer) -> None:
        """Draw the current scene.

        Args:
            renderer: The renderer to draw with.
        """
        current = self._current
        if current is None:
            return
        try:
            current.draw(renderer)
        except Exception as error:
            self._fail(error)

    def _fail(self, error: Exception) -> None:
        """Log an error and show it, or close if the error screen failed.

        Args:
            error: The exception raised by a scene.
        """
        message = str(error) or type(error).__name__
        logger.error("unexpected error: %s", message)
        if isinstance(self._current, ErrorScene):
            self._running = False
            return
        self._pending = ErrorScene(self, message)

    def _apply_pending(self) -> None:
        """Make the pending scene the current one."""
        if self._pending is not None:
            self._current = self._pending
            self._pending = None
