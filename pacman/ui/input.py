"""Central key declaration for all scene actions."""

from pacman.shared.types import Direction
from pacman.ui.backend.renderer import Key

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

PAUSE_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""Keys that open the pause screen during a game."""

RESUME_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""Keys that close the pause screen during a game."""

START_KEYS: frozenset[Key] = frozenset({Key.ENTER})
"""Keys that start a new game."""

QUIT_KEYS: frozenset[Key] = frozenset({Key.ESCAPE})
"""Keys that close the game."""

CONTINUE_KEYS: frozenset[Key] = frozenset({Key.ENTER})
"""In game over, go to main menu."""

MENU_UP_KEYS: frozenset[Key] = frozenset({Key.UP, Key.W})
"""In a menu, navigate up selection."""

MENU_DOWN_KEYS: frozenset[Key] = frozenset({Key.DOWN, Key.S})
"""In a menu, navigate down selection."""

CHOOSE_KEYS: frozenset[Key] = frozenset({Key.ENTER})
"""In a menu, choose the selected option."""
