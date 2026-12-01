"""The pause screen, drawn over the game. The real one comes with #18."""

from pacman.game.contracts import GameSession
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator, Scene, SceneFactory
from pacman.ui.views.text import draw_lines
from pacman.ui.input import RESUME_KEYS, LEAVE_GAME_KEYS

PAUSE_LINE = "PAUSED   ESC: resume   ENTER: menu"
"""Line of the pause screen, under the line of the HUD."""


class PauseScene:
    """Pauses a game while it is shown. ESC resumes it, ENTER leaves it.

    The whole pause is handled here: the session is paused when this screen
    is created, and resumed when the player goes back to the game.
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

    def update(self, dt: float) -> None:
        """Nothing moves while paused.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Resume with ESC, go back to the menu with ENTER.

        Args:
            key: The key that was pressed.
        """
        if key in RESUME_KEYS:
            self._session.resume()
            self._navigator.go_to(self._game)
        elif key in LEAVE_GAME_KEYS:
            self._navigator.go_to(self._factory.menu())

    def draw(self, renderer: Renderer) -> None:
        """Draw the game, and the pause line above the maze.

        Args:
            renderer: The renderer to draw with.
        """
        self._game.draw(renderer)
        draw_lines(renderer, [PAUSE_LINE], first_line=1)
