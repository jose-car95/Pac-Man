"""Contract of the graphics backend.

Everything the game draws or reads from the keyboard goes through the
Renderer. This module must not import pygame or mlx: only the adapters
(for example ``pygame_backend.py``) do. To change library, write another
adapter with the same methods.
"""

import string
from collections.abc import Callable
from enum import Enum, unique
from pathlib import Path
from typing import NewType, Protocol

Color = tuple[int, int, int]
"""A color as (red, green, blue), each value from 0 to 255."""

Image = NewType("Image", object)
"""An image loaded by the backend. Only the backend knows what is inside."""


@unique
class Key(Enum):
    """A keyboard key the game cares about.

    Letters and digits are keys too, so a player can type a name. A digit
    key is called ``N`` and its digit (``N7``), because a Python name cannot
    start with a digit. The backend only says which key was pressed; each
    screen decides what it means (``W`` moves up in a game and is a letter
    in the name entry). ``@unique`` makes two keys with the same value an
    error when the module is imported, instead of a silent alias.
    """

    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"
    ENTER = "enter"
    ESCAPE = "escape"
    BACKSPACE = "backspace"
    SPACE = "space"
    A = "a"
    B = "b"
    C = "c"
    D = "d"
    E = "e"
    F = "f"
    G = "g"
    H = "h"
    I = "i"  # noqa: E741
    J = "j"
    K = "k"
    L = "l"
    M = "m"
    N = "n"
    O = "o"  # noqa: E741
    P = "p"
    Q = "q"
    R = "r"
    S = "s"
    T = "t"
    U = "u"
    V = "v"
    W = "w"
    X = "x"
    Y = "y"
    Z = "z"
    N0 = "0"
    N1 = "1"
    N2 = "2"
    N3 = "3"
    N4 = "4"
    N5 = "5"
    N6 = "6"
    N7 = "7"
    N8 = "8"
    N9 = "9"


LETTERS_AND_DIGITS = string.ascii_lowercase + string.digits
"""The characters of the letter and digit keys: each one is the value of
its ``Key`` (``Key("b") is Key.B``)."""


class Renderer(Protocol):
    """Everything the game needs from a graphics library."""

    def open_window(self, width: int, height: int, title: str) -> None:
        """Start the library and open the window.

        Args:
            width: Window width in pixels.
            height: Window height in pixels.
            title: Text shown in the title bar.
        """
        ...

    def close_window(self) -> None:
        """Close the window and release the library."""
        ...

    def clear(self) -> None:
        """Paint the whole window black."""
        ...

    def load_image(self, path: Path) -> Image:
        """Load a PNG file.

        Args:
            path: Location of the PNG file.

        Returns:
            The loaded image.

        Raises:
            BackendError: If the file does not exist, cannot be read or is
                not a valid image.
        """
        ...

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Draw an image in the window.

        Args:
            image: Image returned by ``load_image``.
            x: Pixels from the left edge to the left side of the image.
            y: Pixels from the top edge to the top side of the image.
        """
        ...

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Draw a line of text with the default font and size.

        Args:
            text: The text to draw.
            x: Pixels from the left edge to the left side of the text.
            y: Pixels from the top edge to the top side of the text.
            color: Color of the text.
        """
        ...

    def present(self) -> None:
        """Show on the screen everything drawn since the last call."""
        ...

    def on_key_down(self, callback: Callable[[Key], None]) -> None:
        """Call ``callback`` with the key every time a key is pressed.

        Args:
            callback: Function that receives the key. A new callback
                replaces the previous one.
        """
        ...

    def on_quit(self, callback: Callable[[], None]) -> None:
        """Call ``callback`` when the player closes the window.

        Args:
            callback: Function with no arguments.
        """
        ...

    def on_frame(self, callback: Callable[[float], None]) -> None:
        """Call ``callback`` every frame, with the seconds since the last.

        Args:
            callback: Function that receives the seconds since the
                previous frame.
        """
        ...

    def run(self) -> None:
        """Run the loop until ``stop`` is called."""
        ...

    def stop(self) -> None:
        """Make ``run`` return."""
        ...
