"""The end screen: the final score, and a name typed for the highscores."""

from pacman.highscore.ranking import MAX_NAME_LENGTH, is_valid_name
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.input import (
    NAME_CHARACTERS_BY_KEY,
    NAME_DELETE_KEYS,
    SAVE_NAME_KEYS,
    SKIP_NAME_KEYS
)
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.views.panels import Panel, draw_panel
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.text import draw_help

NAME_HELP = "TYPE YOUR NAME   BACKSPACE: delete   ENTER: save   ESC: skip"
"""The keys of this screen, shown at the bottom."""

NAME_ERROR = "TYPE A NAME FIRST"
"""Shown in the box when ENTER is pressed without a valid name."""

CURSOR = "_"
"""Drawn after the name, where the next character goes."""


class NameEntryScene:
    """Shows how the game ended and lets the player type a name.

    Letters, digits and spaces are written in capitals, up to the longest
    name allowed. BACKSPACE deletes the last character, ENTER saves a valid
    name and ESC leaves without saving.
    """

    def __init__(
        self,
        navigator: Navigator,
        factory: SceneFactory,
        sprites: SpriteSheet,
        screen: Panel,
        score: int
    ) -> None:
        """Start with an empty name.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the screen that comes next.
            sprites: The images of the game, shared by every screen.
            screen: The image of the end, ``GAME_OVER_SCREEN`` or
                ``VICTORY_SCREEN``.
            score: The final points of the game.
        """
        self._navigator = navigator
        self._factory = factory
        self._screen = screen
        self._score = score
        self._name = ""
        self._error = False
        self._sprites = sprites

    def update(self, dt: float) -> None:
        """Nothing moves while the player types.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Write, delete, save the name, or leave with ESC.

        Args:
            key: The key that was pressed.
        """
        if key in SKIP_NAME_KEYS:
            self._navigator.go_to(self._factory.menu())
        elif key in NAME_DELETE_KEYS:
            self._name = self._name[:-1]
            self._error = False
        elif key in SAVE_NAME_KEYS:
            self._save()
        elif key in NAME_CHARACTERS_BY_KEY:
            if len(self._name) < MAX_NAME_LENGTH:
                self._name += NAME_CHARACTERS_BY_KEY[key]
            self._error = False

    def draw(self, renderer: Renderer) -> None:
        """Draw the screen of the result, the score, the name and the keys.

        The title is part of the image of the screen.

        Args:
            renderer: The renderer to draw with.
        """
        lines = [f"SCORE {self._score}", self._name + CURSOR]
        if self._error:
            lines.append(NAME_ERROR)
        draw_panel(renderer, self._sprites, lines, self._screen)
        draw_help(renderer, NAME_HELP)

    def _save(self) -> None:
        """Save the score with a valid name, or show why it cannot be saved.

        Spaces at the end are removed first: they cannot be seen. After the
        save, the list of the best scores is shown.
        """
        name = self._name.rstrip()
        if is_valid_name(name):
            screen = self._factory.save_score(name, self._score)
            self._navigator.go_to(screen)
        else:
            self._error = True
