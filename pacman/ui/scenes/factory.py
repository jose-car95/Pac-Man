"""Builds the screens of the game when they are needed.

This is the only module of the scenes that knows the concrete screens and
the concrete game session.
"""

from collections.abc import Sequence

from pacman.config.models import GameConfig
from pacman.game.session import Session
from pacman.highscore.ranking import Score
from pacman.maze.contracts import MazeProvider
from pacman.ui.scenes.contracts import Navigator, Scene
from pacman.ui.scenes.menu import MenuScene
from pacman.ui.scenes.message import MessageScene
from pacman.ui.scenes.playing import PlayingScene
from pacman.ui.views.game_view import GameView
from pacman.ui.views.highscores import highscore_lines
from pacman.ui.views.instructions import instruction_lines
from pacman.ui.views.sprites import SpriteSheet


class GameSceneFactory:
    """Builds the screens of this game, all sharing the same navigator."""

    def __init__(
        self,
        config: GameConfig,
        provider: MazeProvider,
        navigator: Navigator,
        scores: Sequence[Score]
    ) -> None:
        """Keep what the screens need.

        Args:
            config: The settings of the game.
            provider: Where the mazes come from.
            navigator: The state machine that switches the screens.
            scores: The top 10 loaded at the start, best first.
        """
        self._config = config
        self._provider = provider
        self._navigator = navigator
        self._sprites = SpriteSheet()
        self._scores = scores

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
        view = GameView(self._sprites)
        return PlayingScene(self._navigator, self, session, view)

    def finished(self, text: str, score: int) -> Scene:
        """Return the screen shown when a game ends.

        Args:
            text: The title of the screen, such as "GAME OVER".
            score: The final points of the game.

        Returns:
            The end screen, with the title and the score, which goes on to
            the menu.
        """
        lines = [text, f"SCORE {score}"]
        return MessageScene(self._navigator, self, lines)

    def highscores(self) -> Scene:
        """Build the screen of the best scores.

        It lists the table loaded at the start, or says that there are no
        scores yet.

        Returns:
            The highscores screen, which goes back to the menu.
        """
        return MessageScene(
            self._navigator, self, highscore_lines(self._scores)
        )

    def instructions(self) -> Scene:
        """Build the screen that explains the controls and the rules.

        Returns:
            The instructions screen, with the numbers of the settings,
            which goes back to the menu.
        """
        lines = instruction_lines(self._config)
        return MessageScene(self._navigator, self, lines)
