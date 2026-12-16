"""The main menu: its options in a box in the middle of the window."""

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.input import QUIT_KEYS
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.scenes.menu_selection import MenuSelection
from pacman.ui.views.panels import draw_panel
from pacman.ui.views.sprites import SpriteSheet


class MenuScene:
    """The first screen: a menu in a box to start a game or see other screens.

    The menu keys move the selection and ENTER chooses it; ESC closes the
    game at once.
    """

    def __init__(
        self,
        navigator: Navigator,
        factory: SceneFactory,
        sprites: SpriteSheet
    ) -> None:
        """Create the menu.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the screen of each option: a new game, the
                highscores and the instructions.
            sprites: The images of the game, shared by every screen.
        """
        self._navigator = navigator
        self._factory = factory
        self._sprites = sprites
        self._menu = MenuSelection([
            ("Start Game", self._start_game),
            ("View Highscores", self._show_highscores),
            ("Instructions", self._show_instructions),
            ("Exit", navigator.quit)
        ])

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
        else:
            self._menu.handle_key(key)

    def draw(self, renderer: Renderer) -> None:
        """Draw the options of the menu in a box.

        Args:
            renderer: The renderer to draw with.
        """
        draw_panel(renderer, self._sprites, self._menu.lines("PAC-MAN"))

    def _start_game(self) -> None:
        """Start a new game."""
        self._navigator.go_to(self._factory.new_game())

    def _show_highscores(self) -> None:
        """Open the screen of the best scores."""
        self._navigator.go_to(self._factory.highscores())

    def _show_instructions(self) -> None:
        """Open the screen that explains the controls and the rules."""
        self._navigator.go_to(self._factory.instructions())
