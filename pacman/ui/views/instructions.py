"""The text of the instructions screen: the controls and the rules."""

from pacman.config.models import GameConfig
from pacman.ui.input import CHEAT_KEYS
from pacman.ui.views.hud import GAME_KEYS_HELP


def instruction_lines(config: GameConfig) -> list[str]:
    """Write the controls and the rules of the game, one line each.

    The numbers come from the settings, so the screen stays true when
    ``config.json`` changes. The keys of the cheats come from the key
    mapping, so they cannot differ from the ones that work.

    Args:
        config: The settings of the game.

    Returns:
        The lines of the screen, from top to bottom.
    """
    cheats = [
        f"{key.value} {cheat.value}" for key, cheat in CHEAT_KEYS.items()
    ]
    return [
        "INSTRUCTIONS",
        GAME_KEYS_HELP,
        "Menus: UP/DOWN or W/S select, ENTER chooses",
        "CHEATS: " + "   ".join(cheats[:3]),
        "   ".join(cheats[3:]),
        "A game with cheats is not saved in the highscores.",
        "RULES",
        "Eat every pacgum to clear the level"
        f" ({len(config.levels)} levels).",
        f"Pacgum: {config.points_per_pacgum} points."
        f" Super-pacgum: {config.points_per_super_pacgum} points.",
        "A super-pacgum makes the ghosts edible for"
        f" {config.frightened_time} s.",
        f"Edible ghost: {config.points_per_ghost} points.",
        f"A ghost catches you: you lose a life ({config.lives} lives).",
        f"Time runs out ({config.level_max_time} s):"
        " you lose a life and the level restarts.",
        "The game ends when you win the last level or lose every life."
    ]
