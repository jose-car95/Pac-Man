"""A screen of text that goes back to the menu on ENTER.

It shows the instructions in the large panel, the highscores and the end of
a game with cheats on their own screens, and the keys at the bottom of the
window.
"""

from collections.abc import Sequence

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.input import CONTINUE_KEYS
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.views.panels import LARGE_PANEL, Panel, draw_panel
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.text import draw_help

CONTINUE_HELP = "ENTER: continue"
"""The keys of this screen, shown at the bottom."""


class MessageScene:
    """Shows some lines, such as a list of scores, and goes back on ENTER."""

    def __init__(
        self,
        navigator: Navigator,
        factory: SceneFactory,
        sprites: SpriteSheet,
        lines: Sequence[str],
        panel: Panel = LARGE_PANEL
    ) -> None:
        """Create the message.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the menu when the player goes on.
            sprites: The images of the game, shared by every screen.
            lines: The texts to show, from top to bottom.
            panel: The panel to write them in.
        """
        self._navigator = navigator
        self._factory = factory
        self._lines = lines
        self._panel = panel
        self._sprites = sprites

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
        """Draw the lines in their panel, and the help line.

        Args:
            renderer: The renderer to draw with.
        """
        draw_panel(renderer, self._sprites, self._lines, self._panel)
        draw_help(renderer, CONTINUE_HELP)
