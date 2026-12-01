"""The pause screen: a menu in a box, drawn over the paused game."""

from pacman.game.contracts import GameSession
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator, Scene, SceneFactory
from pacman.ui.views.menu_box import draw_menu_box
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.input import (
    RESUME_KEYS,
    MENU_UP_KEYS,
    MENU_DOWN_KEYS,
    CHOOSE_KEYS
)

PAUSE_OPTIONS = ("Resume", "Main menu")
"""Pause options to choose when pressing PAUSE_KEYS during a game."""


class PauseScene:
    """Pauses a game while it is shown, with a menu to resume or leave it.

    The whole pause is handled here: the session is paused when this screen
    is created, and resumed when the player goes back to the game. The
    menu keys move the selection and choose it; ESC resumes at once.
    """

    def __init__(
        self,
        navigator: Navigator,
        factory: SceneFactory,
        game: Scene,
        session: GameSession
    ) -> None:
        """Pause the game.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the menu if the player leaves the game.
            game: The screen of the paused game, to go back to and to draw
                below the pause text.
            session: The paused game session.
        """
        self._navigator = navigator
        self._factory = factory
        self._game = game
        self._session = session
        self._session.pause()
        self._selected: int = 0
        self._sprites = SpriteSheet()

    def update(self, dt: float) -> None:
        """Nothing moves while paused.

        Args:
            dt: Seconds of game time in this step.
        """

    def _resume(self) -> None:
        """Resume the session and go back to the game screen."""
        self._session.resume()
        self._navigator.go_to(self._game)

    def _leave_game(self) -> None:
        """Leave the game and go back to the main menu."""
        self._navigator.go_to(self._factory.menu())

    def handle_key(self, key: Key) -> None:
        """Move the selection, choose the selected option, or resume with ESC.

        Args:
            key: The key that was pressed.
        """
        if key in RESUME_KEYS:
            self._resume()
        elif key in MENU_DOWN_KEYS:
            self._selected = (self._selected + 1) % len(PAUSE_OPTIONS)
        elif key in MENU_UP_KEYS:
            self._selected = (self._selected - 1) % len(PAUSE_OPTIONS)
        elif key in CHOOSE_KEYS:
            if self._selected == 0:
                self._resume()
            else:
                self._leave_game()

    def draw(self, renderer: Renderer) -> None:
        """Draw the game, and the pause menu in a box over the maze.

        Args:
            renderer: The renderer to draw with.
        """
        self._game.draw(renderer)
        lines = ["PAUSED"]
        for number, text in enumerate(PAUSE_OPTIONS):
            line = "> " + text if number == self._selected else "  " + text
            lines.append(line)
        draw_menu_box(renderer, self._sprites, lines)
