"""Builds the screens of the game when they are needed.

This is the only module of the scenes that knows the concrete screens and
the concrete game session.
"""

from pacman.config.models import GameConfig
from pacman.game.session import Session
from pacman.maze.contracts import MazeProvider
from pacman.ui.scenes.contracts import Navigator, Scene
from pacman.ui.scenes.menu import MenuScene
from pacman.ui.scenes.message import MessageScene
from pacman.ui.scenes.playing import PlayingScene


class GameSceneFactory:
    """Builds the screens of this game, all sharing the same navigator."""

    def __init__(
        self,
        config: GameConfig,
        provider: MazeProvider,
        navigator: Navigator
    ) -> None:
        """Keep what the screens need.

        Args:
            config: The settings of the game.
            provider: Where the mazes come from.
            navigator: The state machine that switches the screens.
        """
        self._config = config
        self._provider = provider
        self._navigator = navigator

    def menu(self) -> Scene:
        """Return a new main menu.

        Returns:
            The menu screen.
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
        """Return the screen shown when a game ends.

        Args:
            text: The title of the screen, such as "GAME OVER".

        Returns:
            The end screen, which goes on to the menu.
        """
        return MessageScene(self._navigator, self, text)
