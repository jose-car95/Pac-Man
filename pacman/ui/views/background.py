"""The image behind the menu and the game, as big as the window."""

from pacman.ui.backend.renderer import Renderer
from pacman.ui.views.sprites import SpriteSheet

BACKGROUND = "menu_background"
"""Name of the background image, a file of ``assets/sprites``."""


def draw_background(renderer: Renderer, sprites: SpriteSheet) -> None:
    """Draw the background over the whole window.

    It must be drawn first: everything drawn later goes on top of it.

    Args:
        renderer: The renderer to draw with.
        sprites: Where the image comes from.
    """
    renderer.draw_image(sprites.image(renderer, BACKGROUND), 0, 0)
