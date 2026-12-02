"""A screen of text that goes back to the menu on ENTER.

It shows the end of a game, the highscores and the instructions. The name
entry at the end of a game comes with #23.
"""

from collections.abc import Sequence

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.views.text import draw_lines
from pacman.ui.input import CONTINUE_KEYS


class MessageScene:
    """Shows some lines, such as "GAME OVER", and goes to the menu on ENTER."""

    def __init__(
        self, navigator: Navigator, factory: SceneFactory, lines: Sequence[str]
    ) -> None:
        """Create the message.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the menu when the player goes on.
            lines: The texts to show, from top to bottom; the first one is
                the title.
        """
        self._navigator = navigator
        self._factory = factory
        self._lines = lines

    def update(self, dt: float) -> None:
        """Nothing moves in a message.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Go to the menu with ENTER.

        Args:
            key: The key that was pressed.
        """
        if key in CONTINUE_KEYS:
            self._navigator.go_to(self._factory.menu())

    def draw(self, renderer: Renderer) -> None:
        """Draw the lines and, under them, the help line.

        Args:
            renderer: The renderer to draw with.
        """
        draw_lines(renderer, list(self._lines) + ["ENTER: continue"])
