"""The main menu: its options in a box over a background image."""

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.views.background import draw_background
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.menu_box import draw_menu_box, menu_lines
from pacman.ui.input import (
    MENU_UP_KEYS,
    MENU_DOWN_KEYS,
    CHOOSE_KEYS,
    QUIT_KEYS
)

MENU_OPTIONS = ("Start Game", "View Highscores", "Instructions", "Exit")
"""The options of the main menu, top to bottom; ``_choose`` uses this order."""


class MenuScene:
    """The first screen: a menu in a box to start a game or see other screens.

    The menu keys move the selection and ENTER chooses it; ESC closes the
    game at once.
    """

    def __init__(self, navigator: Navigator, factory: SceneFactory) -> None:
        """Create the menu.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the screen of each option: a new game, the
                highscores and the instructions.
        """
        self._navigator = navigator
        self._factory = factory
        self._selected: int = 0
        self._sprites = SpriteSheet()

    def update(self, dt: float) -> None:
        """Nothing moves in the menu.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Move the selection, choose an option, or close the game with ESC.

        Args:
            key: The key that was pressed.
        """
        if key in QUIT_KEYS:
            self._navigator.quit()
        elif key in MENU_DOWN_KEYS:
            self._selected = (self._selected + 1) % len(MENU_OPTIONS)
        elif key in MENU_UP_KEYS:
            self._selected = (self._selected - 1) % len(MENU_OPTIONS)
        elif key in CHOOSE_KEYS:
            self._choose()

    def _choose(self) -> None:
        """Open the screen of the selected option, or close the game."""
        if self._selected == 0:
            screen = self._factory.new_game()
            self._navigator.go_to(screen)
        elif self._selected == 1:
            screen = self._factory.highscores()
            self._navigator.go_to(screen)
        elif self._selected == 2:
            screen = self._factory.instructions()
            self._navigator.go_to(screen)
        else:
            self._navigator.quit()

    def draw(self, renderer: Renderer) -> None:
        """Draw the background, then the options of the menu in a box.

        Args:
            renderer: The renderer to draw with.
        """
        draw_background(renderer, self._sprites)
        lines = menu_lines("PAC-MAN", MENU_OPTIONS, self._selected)
        draw_menu_box(renderer, self._sprites, lines)
