"""Central key declaration for all scene actions."""

from pacman.game.contracts import Cheat
from pacman.shared.types import Direction
from pacman.ui.backend.renderer import LETTERS_AND_DIGITS, Key

DIRECTIONS: dict[Key, Direction] = {
    Key.UP: Direction.UP,
    Key.DOWN: Direction.DOWN,
    Key.LEFT: Direction.LEFT,
    Key.RIGHT: Direction.RIGHT,
    Key.W: Direction.UP,
    Key.S: Direction.DOWN,
    Key.A: Direction.LEFT,
    Key.D: Direction.RIGHT
}
"""The arrow and WASD keys and the direction each one asks for."""

CHEAT_KEYS: dict[Key, Cheat] = {
    Key.N1: Cheat.INVINCIBLE,
    Key.N2: Cheat.SKIP_LEVEL,
    Key.N3: Cheat.FREEZE,
    Key.N4: Cheat.EXTRA_LIFE,
    Key.N5: Cheat.FAST,
    Key.N6: Cheat.THROUGH_WALLS
}
"""In a game, the number keys and the cheat each one uses."""

PAUSE_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""Keys that open the pause screen during a game."""

RESUME_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""Keys that close the pause screen during a game."""

QUIT_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""Keys that close the game."""

CONTINUE_KEYS: frozenset[Key] = frozenset({Key.ENTER})
"""On a screen of text (highscores, instructions), go back to the menu."""

MENU_UP_KEYS: frozenset[Key] = frozenset({Key.UP, Key.W})
"""In a menu, navigate up selection."""

MENU_DOWN_KEYS: frozenset[Key] = frozenset({Key.DOWN, Key.S})
"""In a menu, navigate down selection."""

CHOOSE_KEYS: frozenset[Key] = frozenset({Key.ENTER})
"""In a menu, choose the selected option."""


def move_selection(selected: int, key: Key, count: int) -> int:
    """Give the option selected after a key in a menu.

    Down and up move one option and wrap around the ends: down from the
    last option goes to the first, and up from the first to the last.

    Args:
        selected: Index of the option selected now.
        key: The key that was pressed.
        count: Number of options of the menu.

    Returns:
        The index of the selected option; the same one for any other key.
    """
    if key in MENU_DOWN_KEYS:
        return (selected + 1) % count
    if key in MENU_UP_KEYS:
        return (selected - 1) % count
    return selected


NAME_CHARACTERS_BY_KEY: dict[Key, str] = {
    Key(character): character.upper() for character in LETTERS_AND_DIGITS
} | {Key.SPACE: " "}
"""In the name entry, the character each key writes: letters in capitals."""

NAME_DELETE_KEYS: frozenset[Key] = frozenset({Key.BACKSPACE})
"""In the name entry, delete the last character."""

SAVE_NAME_KEYS: frozenset[Key] = frozenset({Key.ENTER})
"""In the name entry, save the name if it is valid."""

SKIP_NAME_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""In the name entry, leave for the menu without saving."""
