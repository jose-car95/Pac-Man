"""The text of the instructions screen: the controls and the rules."""

from pacman.config.models import GameConfig


def instruction_lines(config: GameConfig) -> list[str]:
    """Write the controls and the rules of the game, one line each.

    The numbers come from the settings, so the screen stays true when
    ``config.json`` changes.

    Args:
        config: The settings of the game.

    Returns:
        The lines of the screen, from top to bottom.
    """
    return [
        "INSTRUCTIONS",
        "CONTROLS",
        "ARROWS or WASD: move Pac-Man",
        "ESC: pause / resume the game",
        "Menus: UP/DOWN or W/S select, ENTER chooses",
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
        "The game ends when you win the last level or lose every life.",
    ]
