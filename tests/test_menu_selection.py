"""Tests for the options of a menu and their actions."""

from pacman.ui.backend.renderer import Key
from pacman.ui.scenes.menu_selection import MenuSelection


class Calls:
    """Records which action of a menu was run."""

    def __init__(self) -> None:
        """Start with no calls."""
        self.names: list[str] = []

    def first(self) -> None:
        """Action of the first option."""
        self.names.append("first")

    def second(self) -> None:
        """Action of the second option."""
        self.names.append("second")


def make_menu() -> tuple[MenuSelection, Calls]:
    """Build a menu of two options that record their calls.

    Returns:
        The menu and the record of its calls.
    """
    calls = Calls()
    menu = MenuSelection([("First", calls.first), ("Second", calls.second)])
    return menu, calls


def test_the_first_option_starts_selected() -> None:
    """The title, then the options, with a mark on the first one."""
    menu, _ = make_menu()
    assert menu.lines("TITLE") == ["TITLE", "> First", "  Second"]


def test_enter_runs_the_action_of_the_selected_option() -> None:
    """Down selects the second option, and ENTER runs only its action."""
    menu, calls = make_menu()
    menu.handle_key(Key.DOWN)
    menu.handle_key(Key.ENTER)
    assert calls.names == ["second"]


def test_up_from_the_first_option_wraps_to_the_last() -> None:
    """The selection goes round the ends."""
    menu, _ = make_menu()
    menu.handle_key(Key.UP)
    assert menu.lines("TITLE") == ["TITLE", "  First", "> Second"]


def test_other_keys_change_nothing_and_run_nothing() -> None:
    """A key that is not for a menu is ignored."""
    menu, calls = make_menu()
    menu.handle_key(Key.LEFT)
    assert menu.lines("TITLE") == ["TITLE", "> First", "  Second"]
    assert calls.names == []
