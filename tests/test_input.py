"""Tests for the key mapping of every screen."""

import ast
import importlib
import string
from pathlib import Path
from types import ModuleType

import pytest

from pacman.game.contracts import Cheat
from pacman.shared.types import Direction
from pacman.ui.backend.renderer import Key

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / "pacman" / "ui" / "scenes"

KEY_SETS = (
    "PAUSE_KEYS",
    "RESUME_KEYS",
    "MENU_UP_KEYS",
    "MENU_DOWN_KEYS",
    "CHOOSE_KEYS",
    "QUIT_KEYS",
    "CONTINUE_KEYS",
    "NAME_DELETE_KEYS",
    "SAVE_NAME_KEYS",
    "SKIP_NAME_KEYS",
)
"""The names of the key sets that ``pacman.ui.input`` must define."""


def load_input() -> ModuleType:
    """Import the key mapping module.

    It is imported inside each test, so a missing module fails each test
    on its own instead of stopping the whole file.

    Returns:
        The ``pacman.ui.input`` module.
    """
    return importlib.import_module("pacman.ui.input")


def named_keys(path: Path) -> set[str]:
    """List the ``Key`` members that a module names, such as ``Key.ENTER``.

    Using ``Key`` as a type hint (``key: Key``) does not count.

    Args:
        path: The Python file to read.

    Returns:
        The member names written after ``Key.``.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "Key"
    }


def test_directions_live_in_the_input_module() -> None:
    """The arrows and WASD map to the four directions."""
    directions = load_input().DIRECTIONS
    assert directions == {
        Key.UP: Direction.UP,
        Key.DOWN: Direction.DOWN,
        Key.LEFT: Direction.LEFT,
        Key.RIGHT: Direction.RIGHT,
        Key.W: Direction.UP,
        Key.S: Direction.DOWN,
        Key.A: Direction.LEFT,
        Key.D: Direction.RIGHT,
    }


def test_each_cheat_has_one_number_key() -> None:
    """Six number keys, one for each cheat, with no cheat twice."""
    cheats = load_input().CHEAT_KEYS
    assert sorted(key.value for key in cheats) == list("123456")
    assert sorted(cheat.name for cheat in cheats.values()) == sorted(
        cheat.name for cheat in Cheat
    )


def test_each_name_character_has_its_key() -> None:
    """26 letters, 10 digits and the space; letters come in capitals."""
    characters = load_input().NAME_CHARACTERS_BY_KEY
    assert sorted(characters.values()) == sorted(
        string.ascii_uppercase + string.digits + " "
    )
    assert characters[Key["B"]] == "B"
    assert characters[Key["W"]] == "W"
    assert characters[Key["N7"]] == "7"
    assert characters[Key["SPACE"]] == " "


@pytest.mark.parametrize("name", KEY_SETS)
def test_each_use_has_its_own_set_of_keys(name: str) -> None:
    """Every use is a frozenset of keys, even with a single key."""
    keys = getattr(load_input(), name)
    assert isinstance(keys, frozenset)
    assert keys
    assert all(isinstance(key, Key) for key in keys)


def file_name(path: Path) -> str:
    """Name a test case after its file.

    Args:
        path: The file of the test case.

    Returns:
        The file name, such as ``pause.py``.
    """
    return path.name


@pytest.mark.parametrize("path", sorted(SCENES.glob("*.py")), ids=file_name)
def test_scenes_name_no_keys(path: Path) -> None:
    """The scenes ask ``pacman.ui.input``; they never write ``Key.X``."""
    assert named_keys(path) == set()


@pytest.mark.parametrize(
    ("selected", "key", "expected"),
    [
        (0, Key.DOWN, 1),
        (0, Key.S, 1),
        (2, Key.UP, 1),
        (2, Key.W, 1),
        (3, Key.DOWN, 0),
        (0, Key.UP, 3),
        (1, Key.ENTER, 1),
        (1, Key.LEFT, 1),
    ],
)
def test_move_selection_in_a_menu_of_four(
    selected: int, key: Key, expected: int
) -> None:
    """Down and up move one option and wrap; other keys keep the option."""
    move_selection = load_input().move_selection
    assert move_selection(selected, key, 4) == expected


@pytest.mark.parametrize("name", ["menu.py", "pause.py"])
def test_menus_move_the_selection_in_one_place(name: str) -> None:
    """The menus do not compute the wrap-around themselves."""
    text = (SCENES / name).read_text(encoding="utf-8")
    assert "% len(" not in text
