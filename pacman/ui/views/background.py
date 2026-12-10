"""The images behind the screens: the space background and the HUD bar."""

from pacman.ui.backend.renderer import Renderer
from pacman.ui.views.sprites import SpriteSheet

BACKGROUND = "menu_background"
"""Name of the background image, a file of ``assets/sprites``."""

HUD_BACKGROUND = "hud_background"
"""Name of the bar behind the HUD text, as wide as the window."""


def draw_background(renderer: Renderer, sprites: SpriteSheet) -> None:
    """Draw the background over the whole window.

    It must be drawn first: everything drawn later goes on top of it.

    Args:
        renderer: The renderer to draw with.
        sprites: Where the image comes from.
    """
    renderer.draw_image(sprites.image(renderer, BACKGROUND), 0, 0)


def draw_hud_background(renderer: Renderer, sprites: SpriteSheet) -> None:
    """Draw the bar of the HUD at the top of the window.

    It goes over the space background and under the text of the HUD.

    Args:
        renderer: The renderer to draw with.
        sprites: Where the image comes from.
    """
    renderer.draw_image(sprites.image(renderer, HUD_BACKGROUND), 0, 0)
