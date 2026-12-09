"""The screen where the game is played."""

from pacman.game.contracts import GameSession
from pacman.game.events import GameOver, Victory
from pacman.shared.types import Direction
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.scenes.pause import PauseScene
from pacman.ui.views.game_view import GameView
from pacman.ui.views.hud import draw_hud
from pacman.ui.input import CHEAT_KEYS, DIRECTIONS, PAUSE_KEYS


class PlayingScene:
    """Shows a game session and sends the arrows and WASD to it.

    ESC opens the pause screen. The number keys use the cheats. A game
    that ends shows the end screen, with the title "GAME OVER" or
    "VICTORY" and the final score.
    """

    def __init__(
        self,
        navigator: Navigator,
        factory: SceneFactory,
        session: GameSession,
        view: GameView
    ) -> None:
        """Start showing a session.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the screens that follow the game.
            session: The game to play.
            view: Draws the maze and what is in it.
        """
        self._navigator = navigator
        self._factory = factory
        self._session = session
        self._view = view
        self._action: Direction | None = None

    def update(self, dt: float) -> None:
        """Advance the game by a fixed step, and end it if it is over.

        Args:
            dt: Seconds of game time in this step.
        """
        for event in self._session.update(dt, self._action):
            if isinstance(event, GameOver):
                self._end("GAME OVER")
                return
            if isinstance(event, Victory):
                self._end("VICTORY")
                return

    def _end(self, title: str) -> None:
        """Go to the end screen with the final score of the game.

        Args:
            title: The title of the end screen, such as "GAME OVER".
        """
        snapshot = self._session.snapshot()
        screen = self._factory.finished(
            title, snapshot.score, snapshot.cheated
        )
        self._navigator.go_to(screen)

    def handle_key(self, key: Key) -> None:
        """Turn with the arrows or WASD, use a cheat, pause with ESC.

        Args:
            key: The key that was pressed.
        """
        if key in DIRECTIONS:
            self._action = DIRECTIONS[key]
        elif key in CHEAT_KEYS:
            self._session.use_cheat(CHEAT_KEYS[key])
        elif key in PAUSE_KEYS:
            pause = PauseScene(
                self._navigator, self._factory, self, self._session
            )
            self._navigator.go_to(pause)

    def draw(self, renderer: Renderer) -> None:
        """Draw the maze and the information above it.

        Args:
            renderer: The renderer to draw with.
        """
        snapshot = self._session.snapshot()
        self._view.draw(renderer, snapshot)
        draw_hud(renderer, snapshot)
