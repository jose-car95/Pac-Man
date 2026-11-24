"""The playing screen and the pause screen above it."""

from pacman.game.contracts import GameSession
from pacman.game.events import GameOver, Victory
from pacman.shared.types import Direction
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.base import TEXT_COLOR, Navigator, Screens

DIRECTIONS: dict[Key, Direction] = {
    Key.UP: Direction.UP,
    Key.DOWN: Direction.DOWN,
    Key.LEFT: Direction.LEFT,
    Key.RIGHT: Direction.RIGHT
}
"""The arrow keys and the direction each one asks for."""


class PlayingScene:
    """Shows a game session and sends the arrow keys to it.

    ESC pauses the game. A game that ends shows the screens that follow
    it, with the title "GAME OVER" or "VICTORY".
    """

    def __init__(
        self, navigator: Navigator, screens: Screens, session: GameSession
    ) -> None:
        """Start showing a session.

        Args:
            navigator: The state machine that switches the screens.
            screens: The factory of the other screens.
            session: The game to play.
        """
        self._navigator = navigator
        self._screens = screens
        self._session = session
        self._action: Direction | None = None

    def update(self, dt: float) -> None:
        """Advance the game by a fixed step, and end it if it is over.

        Args:
            dt: Seconds of game time in this step.
        """
        events = self._session.update(dt, self._action)
        for event in events:
            if isinstance(event, GameOver):
                self._navigator.go_to(self._screens.finished("GAME OVER"))
                return
            if isinstance(event, Victory):
                self._navigator.go_to(self._screens.finished("VICTORY"))
                return

    def handle_key(self, key: Key) -> None:
        """Turn with the arrow keys, pause with ESC.

        Args:
            key: The key that was pressed.
        """
        if key in DIRECTIONS:
            self._action = DIRECTIONS[key]
        elif key is Key.ESCAPE:
            self._session.pause()
            pause = PauseScene(self._navigator, self, self._screens)
            self._navigator.go_to(pause)

    def draw(self, renderer: Renderer) -> None:
        """Draw the score, lives and level. The maze comes with issue #17.

        Args:
            renderer: The renderer to draw with.
        """
        snapshot = self._session.snapshot()
        line = (
            f"SCORE {snapshot.score}    LIVES {snapshot.lives}"
            f"  LEVEL {snapshot.level}"
        )
        renderer.draw_text(line, 20, 20, TEXT_COLOR)

    def resume(self) -> None:
        """Let the game go on after a pause."""
        self._session.resume()


class PauseScene:
    """Covers the game with a pause text. ESC resumes, ENTER leaves."""

    def __init__(
        self, navigator: Navigator, game: PlayingScene, screens: Screens
    ) -> None:
        """Create the pause screen above a game.

        Args:
            navigator: The state machine that switches the screens.
            game: The paused game.
            screens: The factory of the other screens, for the menu.
        """
        self._navigator = navigator
        self._game = game
        self._menu = screens.menu()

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
        if key is Key.ESCAPE:
            self._game.resume()
            self._navigator.go_to(self._game)
        elif key is Key.ENTER:
            self._navigator.go_to(self._menu)

    def draw(self, renderer: Renderer) -> None:
        """Draw the game and the pause text over it.

        Args:
            renderer: The renderer to draw with.
        """
        self._game.draw(renderer)
        renderer.draw_text("PAUSED", 20, 60, TEXT_COLOR)
        renderer.draw_text("ESC: resume    ENTER: menu", 20, 100, TEXT_COLOR)
