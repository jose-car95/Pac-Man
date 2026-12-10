"""A screen of text that goes back to the menu on ENTER.

It shows the highscores and the instructions. Its first line is the title,
centred in the window; the others are centred as one block, and the keys go
at the bottom.
"""

from collections.abc import Sequence

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.input import CONTINUE_KEYS
from pacman.ui.layout import WINDOW_WIDTH
from pacman.ui.scenes.contracts import Navigator, SceneFactory
from pacman.ui.views.end_screen import BOX_TOP, draw_end_art
from pacman.ui.views.menu_box import draw_menu_box
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.text import (
    MARGIN,
    TEXT_COLOR,
    block_x,
    centered_x,
    draw_help,
    draw_lines,
)

CONTINUE_HELP = "ENTER: continue"
"""The keys of this screen, shown at the bottom."""

END_BOX_COLUMNS = 12
"""Width, in tiles, of the box of an end screen: its longest line fits."""


class MessageScene:
    """Shows some lines, such as a list of scores, and goes back on ENTER."""

    def __init__(
        self, navigator: Navigator, factory: SceneFactory, lines: Sequence[str]
    ) -> None:
        """Create the message.

        Args:
            navigator: The state machine that switches the screens.
            factory: Builds the menu when the player goes on.
            lines: The texts to show, from top to bottom; the first one is
                the title.
        """
        self._navigator = navigator
        self._factory = factory
        self._lines = lines
        self._sprites = SpriteSheet()

    def update(self, dt: float) -> None:
        """Nothing moves in a message.

        Args:
            dt: Seconds of game time in this step.
        """

    def handle_key(self, key: Key) -> None:
        """Go to the menu with ENTER.

        Args:
            key: The key that was pressed.
        """
        if key in CONTINUE_KEYS:
            self._navigator.go_to(self._factory.menu())

    def draw(self, renderer: Renderer) -> None:
        """Draw the title, the block of lines under it and the help line.

        When the first line is how a game ended, such as "GAME OVER", the
        screen has its own background and big title, and the other lines
        go in a box under them.

        Args:
            renderer: The renderer to draw with.
        """
        title = self._lines[0]
        body = self._lines[1:]
        if draw_end_art(renderer, self._sprites, title):
            draw_help(renderer, CONTINUE_HELP)
            if body:
                draw_menu_box(
                    renderer,
                    self._sprites,
                    body,
                    top=BOX_TOP,
                    columns=END_BOX_COLUMNS,
                )
            return
        title_x = centered_x(title, 0, WINDOW_WIDTH)
        renderer.draw_text(title, title_x, MARGIN, TEXT_COLOR)
        if body:
            body_x = block_x(body, 0, WINDOW_WIDTH)
            draw_lines(renderer, body, first_line=1, x=body_x)
        draw_help(renderer, CONTINUE_HELP)
