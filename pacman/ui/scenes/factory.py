"""Builds the screens of the game when they are needed.

This is the only module of the scenes that knows the concrete screens and
the concrete game session.
"""

from collections.abc import Sequence
from pathlib import Path

from pacman.config.models import GameConfig
from pacman.game.session import Session
from pacman.highscore.ranking import Score, add_score
from pacman.highscore.store import save_scores
from pacman.maze.contracts import MazeProvider
from pacman.ui.scenes.contracts import Navigator, Scene
from pacman.ui.scenes.menu import MenuScene
from pacman.ui.scenes.message import MessageScene
from pacman.ui.scenes.name_entry import NameEntryScene
from pacman.ui.scenes.playing import PlayingScene
from pacman.ui.views.game_view import GameView
from pacman.ui.views.highscores import highscore_lines
from pacman.ui.views.instructions import instruction_lines
from pacman.ui.views.panels import HIGHSCORES_SCREEN, Panel
from pacman.ui.views.sprites import SpriteSheet


CHEATED_NOTE = ("CHEATS USED", "THE SCORE IS NOT SAVED")
"""Shown on the end screen of a game that used cheats."""


class GameSceneFactory:
    """Builds the screens of this game, all sharing the same navigator."""

    def __init__(
        self,
        config: GameConfig,
        provider: MazeProvider,
        navigator: Navigator,
        sprites: SpriteSheet,
        scores: Sequence[Score]
    ) -> None:
        """Keep what the screens need.

        Args:
            config: The settings of the game.
            provider: Where the mazes come from.
            navigator: The state machine that switches the screens.
            sprites: The images of the game, shared by every screen.
            scores: The top 10 loaded at the start, best first.
        """
        self._config = config
        self._provider = provider
        self._navigator = navigator
        self._sprites = sprites
        self._scores = scores

    def menu(self) -> Scene:
        """Return a new main menu.

        Returns:
            The menu screen.
        """
        return MenuScene(self._navigator, self, self._sprites)

    def new_game(self) -> Scene:
        """Return the playing screen of a new game.

        Returns:
            A playing screen with a session that starts on level 1.
        """
        session = Session(self._config, self._provider)
        view = GameView(self._sprites)
        return PlayingScene(
            self._navigator, self, self._sprites, session, view
        )

    def finished(self, screen: Panel, score: int, cheated: bool) -> Scene:
        """Return the screen shown when a game ends.

        A game that used cheats does not go in the highscores, so it does
        not ask for a name.

        Args:
            screen: The image of the end, ``GAME_OVER_SCREEN`` or
                ``VICTORY_SCREEN``.
            score: The final points of the game.
            cheated: True if the game used any cheat.

        Returns:
            The end screen. It lets the player type a name for the score,
            or says that the score is not saved when there were cheats.
        """
        if cheated:
            lines = [f"SCORE {score}", *CHEATED_NOTE]
            return MessageScene(
                self._navigator, self, self._sprites, lines, screen
            )
        return NameEntryScene(
            self._navigator, self, self._sprites, screen, score
        )

    def highscores(self) -> Scene:
        """Build the screen of the best scores.

        It lists the table loaded at the start, with the scores saved since
        then, or says that there are no scores yet.

        Returns:
            The highscores screen, which goes back to the menu.
        """
        lines = highscore_lines(self._scores)
        return MessageScene(
            self._navigator, self, self._sprites, lines, HIGHSCORES_SCREEN
        )

    def save_score(self, name: str, points: int) -> Scene:
        """Add a score to the best scores, save them and return their list.

        A score that is not good enough for the table leaves it as it was.
        If the file cannot be written, the table still changes for this run.

        Args:
            name: The valid name the player typed.
            points: The final points of the game.

        Returns:
            The highscores screen, with the new table.
        """
        self._scores = add_score(self._scores, Score(name, points))
        save_scores(Path(self._config.highscore_filename), self._scores)
        return self.highscores()

    def instructions(self) -> Scene:
        """Build the screen that explains the controls and the rules.

        Returns:
            The instructions screen, with the numbers of the settings,
            which goes back to the menu.
        """
        lines = instruction_lines(self._config)
        return MessageScene(self._navigator, self, self._sprites, lines)
