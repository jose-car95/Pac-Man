"""The strip of information above the maze while the game is played."""

import math

from pacman.game.contracts import GameSnapshot
from pacman.ui.backend.renderer import Renderer
from pacman.ui.views.text import draw_lines


def hud_line(snapshot: GameSnapshot) -> str:
    """Write what the player needs to know in one line.

    The time is rounded up, so it only shows 0 when it has run out.

    Args:
        snapshot: The state of the game.

    Returns:
        The score, the lives, the level and the seconds left.
    """
    return (
        f"SCORE {snapshot.score}   LIVES {snapshot.lives}"
        f"   LEVEL {snapshot.level}   TIME {math.ceil(snapshot.time_left)}"
    )


def draw_hud(renderer: Renderer, snapshot: GameSnapshot) -> None:
    """Draw the line of information at the top of the window.

    Args:
        renderer: The renderer to draw with.
        snapshot: The state of the game.
    """
    draw_lines(renderer, [hud_line(snapshot)])
