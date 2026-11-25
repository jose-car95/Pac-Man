"""The screen that shows an unexpected error before the game closes."""

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator
from pacman.ui.scenes.text import draw_lines

ERROR_SECONDS = 3.0
"""Seconds the error message stays on the screen before the game closes."""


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
        """Count the time the message has been shown, and close at the end.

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
        draw_lines(renderer, ["Error", self._message])
