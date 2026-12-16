"""The options of a menu, which one is selected, and what each one does."""

from collections.abc import Callable, Sequence

from pacman.ui.backend.renderer import Key
from pacman.ui.input import CHOOSE_KEYS, move_selection
from pacman.ui.views.panels import menu_lines

Action = Callable[[], None]
"""What an option does when it is chosen: a method with no arguments."""


class MenuSelection:
    """A list of options, one of them selected, moved and chosen by keys.

    Each option is a pair of its text and its action. The menu keys move
    the selection, wrapping around the ends, and the choose keys run the
    action of the selected option.
    """

    def __init__(self, options: Sequence[tuple[str, Action]]) -> None:
        """Start with the first option selected.

        Args:
            options: The text and the action of each option, top to bottom.
        """
        self._options = tuple(options)
        self._selected = 0

    def handle_key(self, key: Key) -> None:
        """Run the selected action, or move the selection.

        Args:
            key: The key that was pressed. Keys that are not for a menu
                change nothing.
        """
        if key in CHOOSE_KEYS:
            _, action = self._options[self._selected]
            action()
        else:
            self._selected = move_selection(
                self._selected, key, len(self._options)
            )

    def lines(self, title: str) -> list[str]:
        """Write the lines of the menu, with the selected option marked.

        Args:
            title: The first line, such as "PAUSED".

        Returns:
            The title, then one line per option.
        """
        texts = [text for text, _ in self._options]
        return menu_lines(title, texts, self._selected)
