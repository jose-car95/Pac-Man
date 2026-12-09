"""Graphics backend with pygame: the only module that imports pygame.

It uses only the pygame functions listed in the README section "Graphics
Library and MLX Equivalence". The welcome message of pygame is hidden by
the package (``__init__.py``) before pygame is imported.
"""

import time
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pygame

from pacman.ui.backend.errors import BackendError
from pacman.ui.backend.renderer import LETTERS_AND_DIGITS, Color, Image, Key

FRAME_RATE = 60
"""Frames per second that the loop aims at."""

TEXT_SIZE = 24
"""Size of the default font, in pixels."""

KEY_CODES: dict[int, Key] = {
    pygame.K_UP: Key.UP,
    pygame.K_DOWN: Key.DOWN,
    pygame.K_LEFT: Key.LEFT,
    pygame.K_RIGHT: Key.RIGHT,
    pygame.K_RETURN: Key.ENTER,
    pygame.K_KP_ENTER: Key.ENTER,
    pygame.K_ESCAPE: Key.ESCAPE,
    pygame.K_BACKSPACE: Key.BACKSPACE,
    ord(" "): Key.SPACE,
} | {ord(character): Key(character) for character in LETTERS_AND_DIGITS}
"""The keys the game uses, by their pygame code.

The code of a letter, a digit or the space is its ASCII code, in pygame
(``pygame.K_a == ord("a")``) and in the X11 keysyms that MLX reports. So
those keys are found with ``ord``, and ``Key(character)`` gives the key
whose value is that character.
"""


class PygameRenderer:
    """Renderer that draws in a window with pygame."""

    def __init__(self) -> None:
        """Create a renderer that has no window yet."""
        self._screen: pygame.Surface | None = None
        self._font: pygame.font.Font | None = None
        self._running = False
        self._on_key_down: Callable[[Key], None] | None = None
        self._on_key_up: Callable[[Key], None] | None = None
        self._on_quit: Callable[[], None] | None = None
        self._on_frame: Callable[[float], None] | None = None

    def open_window(self, width: int, height: int, title: str) -> None:
        """Start the library and open the window.

        Args:
            width: Window width in pixels.
            height: Window height in pixels.
            title: Text shown in the title bar.
        """
        pygame.init()
        self._screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)
        self._font = pygame.font.Font(None, TEXT_SIZE)

    def close_window(self) -> None:
        """Close the window and release the library.

        It can be called more than once.
        """
        self._running = False
        self._screen = None
        self._font = None
        pygame.quit()

    def clear(self) -> None:
        """Paint the whole window black."""
        self._require_screen().fill((0, 0, 0))

    def load_image(self, path: Path) -> Image:
        """Load a PNG file.

        Args:
            path: Location of the PNG file.

        Returns:
            The loaded image.

        Raises:
            FileNotFoundError: If the file does not exist.
        """
        if not path.is_file():
            raise FileNotFoundError(f"no image at {path}")
        return Image(pygame.image.load(str(path)).convert_alpha())

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Draw an image in the window.

        Args:
            image: Image returned by ``load_image``.
            x: Pixels from the left edge to the left side of the image.
            y: Pixels from the top edge to the top side of the image.
        """
        surface = cast(pygame.Surface, image)
        self._require_screen().blit(surface, (x, y))

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Draw a line of text with the default font and size.

        Args:
            text: The text to draw.
            x: Pixels from the left edge to the left side of the text.
            y: Pixels from the top edge to the top side of the text.
            color: Color of the text.

        Raises:
            BackendError: If ``open_window`` was not called first.
        """
        if self._font is None:
            raise BackendError("open_window must be called first")
        rendered = self._font.render(text, False, color)
        self._require_screen().blit(rendered, (x, y))

    def present(self) -> None:
        """Show on the screen everything drawn since the last call."""
        pygame.display.flip()

    def on_key_down(self, callback: Callable[[Key], None]) -> None:
        """Call ``callback`` with the key every time a key is pressed.

        Args:
            callback: Function that receives the key. A new callback
                replaces the previous one.
        """
        self._on_key_down = callback

    def on_key_up(self, callback: Callable[[Key], None]) -> None:
        """Call ``callback`` with the key every time a key is released.

        Args:
            callback: Function that receives the key. A new callback
                replaces the previous one.
        """
        self._on_key_up = callback

    def on_quit(self, callback: Callable[[], None]) -> None:
        """Call ``callback`` when the player closes the window.

        Args:
            callback: Function with no arguments. A new callback replaces
                the previous one.
        """
        self._on_quit = callback

    def on_frame(self, callback: Callable[[float], None]) -> None:
        """Call ``callback`` once per frame, with the time since the last one.

        Args:
            callback: Function that receives the delta time in seconds. A
                new callback replaces the previous one.
        """
        self._on_frame = callback

    def run(self) -> None:
        """Run the loop until ``stop`` is called.

        Each frame reads the events, calls the frame callback and then waits
        so that the frames last ``1 / FRAME_RATE`` seconds.

        Raises:
            BackendError: If ``open_window`` was not called first.
        """
        self._require_screen()
        self._running = True
        frame_time = 1.0 / FRAME_RATE
        previous = time.monotonic()
        while self._running:
            started = time.monotonic()
            for event in pygame.event.get():
                self._dispatch(event)
            if not self._running:
                break
            if self._on_frame is not None:
                self._on_frame(started - previous)
            previous = started
            elapsed = time.monotonic() - started
            time.sleep(max(0.0, frame_time - elapsed))

    def stop(self) -> None:
        """Make ``run`` return after the current frame."""
        self._running = False

    def _require_screen(self) -> pygame.Surface:
        """Return the window, or stop if it was never opened.

        Returns:
            The surface of the window.

        Raises:
            BackendError: If ``open_window`` was not called first.
        """
        if self._screen is None:
            raise BackendError("open_window must be called first")
        return self._screen

    def _dispatch(self, event: pygame.event.Event) -> None:
        """Send one pygame event to the callback that wants it.

        Args:
            event: The event read from pygame.
        """
        if event.type == pygame.QUIT:
            if self._on_quit is not None:
                self._on_quit()
            return
        if event.type not in (pygame.KEYDOWN, pygame.KEYUP):
            return
        key = KEY_CODES.get(event.key)
        if key is None:
            return
        if event.type == pygame.KEYDOWN and self._on_key_down is not None:
            self._on_key_down(key)
        if event.type == pygame.KEYUP and self._on_key_up is not None:
            self._on_key_up(key)
