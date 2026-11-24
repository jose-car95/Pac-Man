"""The screens of the game, and the simple placeholders for the rest.

The placeholders show text and wait for ENTER. Their real versions come
with the issues of the menu, the highscores and the name entry.
"""

from pacman.config.models import GameConfig
from pacman.game.session import Session
from pacman.maze.contracts import MazeProvider
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.base import TEXT_COLOR, Navigator, Scene
from pacman.ui.scenes.playing import PlayingScene

MENU_KEYS = "ENTER: play    ESC: quit"
"""Help line of the main menu."""


class Screens:
    """Builds the screens of the game, all sharing the same navigator."""

    def __init__(
        self,
        config: GameConfig,
        provider: MazeProvider,
        navigator: Navigator
    ) -> None:
        """Keep what every screen needs.

        Args:
            config: The settings of the game.
            provider: Where the mazes come from.
            navigator: The state machine that switches the screens.
        """
        self._config = config
        self._provider = provider
        self._navigator = navigator

    def menu(self) -> Scene:
        """Return the main menu.

        Returns:
            A new menu screen.
        """
        return MenuScene(self._navigator, self)

    def new_game(self) -> Scene:
        """Return the playing screen of a new game.

        Returns:
            A playing screen with a session that starts on level 1.
        """
        session = Session(self._config, self._provider)
        return PlayingScene(self._navigator, self, session)

    def finished(self, text: str) -> Scene:
        """Return the screens shown when a game ends.

        Args:
            text: The title of the first screen, such as "GAME OVER".

        Returns:
            The message, followed by the name entry, and then the menu.
        """
        name_entry = NameScene(self._navigator, self.menu())
        return MessageScene(self._navigator, text, name_entry)


class MenuScene:
    """The main menu: ENTER starts a game, ESC closes the game."""

    def __init__(self, navigator: Navigator, screens: Screens) -> None:
        """Create the menu.

        Args:
            navigator: The state machine that switches the screens.
            screens: The factory of the other screens.
        """
        self._navigator = navigator
        self._screens = screens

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
        if key is Key.ENTER:
            self._navigator.go_to(self._screens.new_game())
        elif key is Key.ESCAPE:
            self._navigator.quit()

    def draw(self, renderer: Renderer) -> None:
        """Draw the title and the help line.

        Args:
            renderer: The renderer to draw with.
        """
        renderer.draw_text("PAC-MAN", 20, 20, TEXT_COLOR)
        renderer.draw_text(MENU_KEYS, 20, 60, TEXT_COLOR)


class MessageScene:
    """A text that waits for ENTER, then shows the next screen."""

    def __init__(
        self, navigator: Navigator, text: str, next_scene: Scene
    ) -> None:
        """Create the message.

        Args:
            navigator: The state machine that switches the screens.
            text: The text to show.
            next_scene: The screen to show after ENTER.
        """
        self._navigator = navigator
        self._text = text
        self._next = next_scene

    def update(self, dt: float) -> None:
        """Nothing moves in a message.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Go on with ENTER.

        Args:
            key: The key that was pressed.
        """
        if key is Key.ENTER:
            self._navigator.go_to(self._next)

    def draw(self, renderer: Renderer) -> None:
        """Draw the text and the help line.

        Args:
            renderer: The renderer to draw with.
        """
        renderer.draw_text(self._text, 20, 20, TEXT_COLOR)
        renderer.draw_text("ENTER: continue", 20, 60, TEXT_COLOR)


class NameScene:
    """Placeholder of the name entry: ENTER goes back to the menu."""

    def __init__(self, navigator: Navigator, menu: Scene) -> None:
        """Create the name entry placeholder.

        Args:
            navigator: The state machine that switches the screens.
            menu: The menu to go back to.
        """
        self._navigator = navigator
        self._menu = menu

    def update(self, dt: float) -> None:
        """Nothing moves here yet.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Go back to the menu with ENTER.

        Args:
            key: The key that was pressed.
        """
        if key is Key.ENTER:
            self._navigator.go_to(self._menu)

    def draw(self, renderer: Renderer) -> None:
        """Draw the placeholder title and the help line.

        Args:
            renderer: The renderer to draw with.
        """
        renderer.draw_text("ENTER YOUR NAME", 20, 20, TEXT_COLOR)
        renderer.draw_text("ENTER: continue", 20, 60, TEXT_COLOR)
