"""The main menu. It is a placeholder until the real menu (#18)."""

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.views.text import draw_lines
from pacman.ui.input import START_KEYS, QUIT_KEYS

MENU_KEYS = "ENTER: play   ESC: quit"
"""Help line of the main menu."""


class MenuScene:
    """The main menu: ENTER starts a game, ESC closes the game."""

    def __init__(self, navigator: Navigator, factory: SceneFactory) -> None:
        """Create the menu.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the screen of a new game.
        """
        self._navigator = navigator
        self._factory = factory

    def update(self, dt: float) -> None:
        """Nothing moves in the menu.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Start a game with ENTER, close with ESC.

        Args:
            key: The key that was pressed.
        """
        if key in START_KEYS:
            self._navigator.go_to(self._factory.new_game())
        elif key in QUIT_KEYS:
            self._navigator.quit()

    def draw(self, renderer: Renderer) -> None:
        """Draw the title and the help line.

        Args:
            renderer: The renderer to draw with.
        """
        draw_lines(renderer, ["PAC-MAN", MENU_KEYS])
