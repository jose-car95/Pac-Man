"""The art of the end screens: a background and a big title.

Each way to end a game has its own background and its own title, both
images of ``assets/sprites``. The titles are drawn as images because the
game has a single font at a single size (MLX has no other). Nothing is
scaled: every image is already drawn at its final size.
"""

from pacman.ui.backend.renderer import Renderer
from pacman.ui.layout import WINDOW_WIDTH
from pacman.ui.views.sprite_names import end_art_names
from pacman.ui.views.sprites import SpriteSheet

TITLE_Y = 12
"""Pixels from the top edge of the window to the big title."""

TITLE_WIDTHS = {
    "title_game_over": 756,
    "title_victory": 616,
}
"""Width of each title image, in pixels, to centre it in the window.

MLX cannot measure an image that it loaded, so the widths are kept here
and checked against the files by the tests.
"""

BOX_TOP = 630
"""Pixels from the top edge to the box of the score and the name.

The background leaves this area quiet: its picture ends above it.
"""


def draw_end_art(
    renderer: Renderer, sprites: SpriteSheet, title: str
) -> bool:
    """Draw the background and the big title of an end screen.

    It must be drawn first: everything drawn later goes on top of it.

    Args:
        renderer: The renderer to draw with.
        sprites: Where the images come from.
        title: How the game ended, such as "GAME OVER".

    Returns:
        True if the images were drawn. False when the text has no images,
        and then nothing is drawn.
    """
    names = end_art_names(title)
    if names is None:
        return False
    background, big_title = names
    renderer.draw_image(sprites.image(renderer, background), 0, 0)
    title_x = (WINDOW_WIDTH - TITLE_WIDTHS[big_title]) // 2
    renderer.draw_image(sprites.image(renderer, big_title), title_x, TITLE_Y)
    return True
