"""The strip of information above the maze while the game is played."""

import math

from pacman.game.contracts import Cheat, GameSnapshot
from pacman.ui.backend.renderer import Renderer
from pacman.ui.views.text import draw_lines

GAME_KEYS_HELP = "ARROWS or WASD: move   ESC: pause / resume"
"""The keys of the game, shown under the score line."""


def cheats_text(snapshot: GameSnapshot) -> str:
    """Write which cheats are on, so the player never forgets them.

    Args:
        snapshot: The state of the game.

    Returns:
        The names of the cheats that are on. If none is on but one was
        used, a reminder that the score will not be saved. Empty if the
        game has no cheats.
    """
    names = [
        cheat.value.upper() for cheat in Cheat if cheat in snapshot.cheats
    ]
    if names:
        return "   CHEATS: " + ", ".join(names)
    if snapshot.cheated:
        return "   CHEATS USED"
    return ""


def hud_line(snapshot: GameSnapshot) -> str:
    """Write what the player needs to know in one line.

    The time is rounded up, so it only shows 0 when it has run out.

    Args:
        snapshot: The state of the game.

    Returns:
        The score, the lives, the level and the seconds left, followed by
        the cheats when there are any.
    """
    return (
        f"SCORE {snapshot.score}   LIVES {snapshot.lives}"
        f"   LEVEL {snapshot.level}   TIME {math.ceil(snapshot.time_left)}"
        + cheats_text(snapshot)
    )


def draw_hud(renderer: Renderer, snapshot: GameSnapshot) -> None:
    """Draw the two lines at the top: the state of the game and the keys.

    Args:
        renderer: The renderer to draw with.
        snapshot: The state of the game.
    """
    draw_lines(renderer, [hud_line(snapshot), GAME_KEYS_HELP])
