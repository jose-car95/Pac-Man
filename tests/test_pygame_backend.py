"""Tests for the pygame adapter, run with a dummy video driver."""

import os
import string
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pygame
import pytest

from pacman.ui.backend.errors import BackendError
from pacman.ui.backend.pygame_backend import FRAME_RATE, PygameRenderer
from pacman.ui.backend.renderer import Key, Renderer

WIDTH = 100
HEIGHT = 80
BLACK = (0, 0, 0, 255)
RED = (255, 0, 0)


@pytest.fixture
def renderer() -> Iterator[PygameRenderer]:
    """Open a small window and close it after the test."""
    backend = PygameRenderer()
    backend.open_window(WIDTH, HEIGHT, "Test")
    yield backend
    backend.close_window()


def pixel(renderer: PygameRenderer, x: int, y: int) -> tuple[int, ...]:
    """Read the color of one pixel of the window.

    Args:
        renderer: The renderer with the window.
        x: Column of the pixel.
        y: Row of the pixel.

    Returns:
        The color of the pixel, with its alpha value.
    """
    screen = pygame.display.get_surface()
    assert screen is not None
    return tuple(screen.get_at((x, y)))


def test_adapter_follows_the_renderer_contract() -> None:
    """It can be used wherever a Renderer is expected."""
    backend: Renderer = PygameRenderer()
    assert backend is not None


def test_window_has_the_size_and_title_asked_for(
    renderer: PygameRenderer,
) -> None:
    """Width, height and title are the ones given to open_window."""
    screen = pygame.display.get_surface()
    assert screen is not None
    assert screen.get_size() == (WIDTH, HEIGHT)
    assert pygame.display.get_caption()[0] == "Test"


def test_clear_paints_the_window_black(renderer: PygameRenderer) -> None:
    """After a clear every pixel is black, even the ones that were drawn."""
    renderer.clear()
    renderer.draw_text("X", 0, 0, (255, 255, 255))
    renderer.clear()
    assert pixel(renderer, 0, 0) == BLACK
    assert pixel(renderer, 1, 1) == BLACK


def test_loaded_image_is_drawn_at_the_position(
    renderer: PygameRenderer, tmp_path: Path
) -> None:
    """A red square saved as PNG appears where it was drawn."""
    square = pygame.Surface((4, 4))
    square.fill(RED)
    path = tmp_path / "square.png"
    pygame.image.save(square, str(path))
    image = renderer.load_image(path)
    renderer.clear()
    renderer.draw_image(image, 10, 20)
    assert pixel(renderer, 11, 21) == (255, 0, 0, 255)
    assert pixel(renderer, 0, 0) == BLACK


def test_missing_image_is_a_clean_error(
    renderer: PygameRenderer, tmp_path: Path
) -> None:
    """A file that does not exist gives BackendError."""
    with pytest.raises(BackendError, match="no image at"):
        renderer.load_image(tmp_path / "missing.png")


def test_broken_image_is_a_clean_error(
    renderer: PygameRenderer, tmp_path: Path
) -> None:
    """A file that is not a valid PNG gives BackendError, not pygame.error."""
    broken = tmp_path / "broken.png"
    broken.write_bytes(b"not a png")
    with pytest.raises(BackendError, match="cannot load image"):
        renderer.load_image(broken)


def test_text_changes_the_window(renderer: PygameRenderer) -> None:
    """Drawing text paints some pixels that were black before."""
    renderer.clear()
    renderer.draw_text("PAC", 0, 0, (255, 255, 255))
    painted = [
        (x, y)
        for x in range(WIDTH)
        for y in range(HEIGHT)
        if pixel(renderer, x, y) != BLACK
    ]
    assert painted


def test_drawing_before_opening_the_window_is_a_clear_error() -> None:
    """Without a window there is nothing to draw on."""
    backend = PygameRenderer()
    with pytest.raises(Exception, match="open_window must be called first"):
        backend.clear()


def test_key_presses_reach_the_callback(renderer: PygameRenderer) -> None:
    """A known key arrives as its Key; an unknown one (F1) is dropped."""
    received: list[Key] = []
    renderer.on_key_down(received.append)
    renderer.on_frame(lambda dt: renderer.stop())
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F1))
    renderer.run()
    assert received == [Key.LEFT]


def test_wasd_presses_reach_the_callback_as_letters(
    renderer: PygameRenderer,
) -> None:
    """W, A, S and D arrive as letters: the scenes decide what they mean."""
    received: list[Key] = []
    renderer.on_key_down(received.append)
    renderer.on_frame(lambda dt: renderer.stop())
    for code in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=code))
    renderer.run()
    assert received == [Key["W"], Key["A"], Key["S"], Key["D"]]


def test_letters_digits_and_space_reach_the_callback(
    renderer: PygameRenderer,
) -> None:
    """The name entry needs every letter, every digit and the space."""
    received: list[Key] = []
    renderer.on_key_down(received.append)
    renderer.on_frame(lambda dt: renderer.stop())
    codes = (pygame.K_b, pygame.K_z, pygame.K_0, pygame.K_7, pygame.K_SPACE)
    for code in codes:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=code))
    renderer.run()
    assert received == [
        Key["B"], Key["Z"], Key["N0"], Key["N7"], Key["SPACE"]
    ]


def test_every_letter_and_digit_is_a_key() -> None:
    """A to Z, N0 to N9 and SPACE exist, each one a different key."""
    names = [*string.ascii_uppercase, *(f"N{d}" for d in string.digits)]
    keys = {Key[name] for name in [*names, "SPACE"]}
    assert len(keys) == 37


def test_letters_are_their_own_keys_not_aliases_of_the_arrows() -> None:
    """W, A, S and D are new keys: the name entry must tell W from UP."""
    letters = {Key["W"], Key["A"], Key["S"], Key["D"]}
    arrows = {Key.UP, Key.LEFT, Key.DOWN, Key.RIGHT}
    assert len(letters) == 4
    assert letters.isdisjoint(arrows)


def test_closing_the_window_calls_the_quit_callback(
    renderer: PygameRenderer,
) -> None:
    """The window cross is reported to the game."""
    quits: list[bool] = []
    renderer.on_quit(lambda: quits.append(True))
    renderer.on_frame(lambda dt: renderer.stop())
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    renderer.run()
    assert quits == [True]


def test_frames_are_timed_and_the_loop_stops(
    renderer: PygameRenderer,
) -> None:
    """Each frame receives a positive delta time, and stop ends the loop."""
    deltas: list[float] = []

    def frame(dt: float) -> None:
        deltas.append(dt)
        if len(deltas) == 3:
            renderer.stop()

    renderer.on_frame(frame)
    renderer.run()
    assert len(deltas) == 3
    assert all(0.0 < dt < 2.0 / FRAME_RATE + 0.5 for dt in deltas[1:])


def test_closing_releases_the_library_and_can_be_repeated(
    renderer: PygameRenderer,
) -> None:
    """After close_window pygame is off, and a second close is harmless."""
    renderer.close_window()
    assert not pygame.get_init()
    renderer.close_window()


def test_importing_the_adapter_prints_nothing() -> None:
    """pygame's welcome message is hidden before it is imported."""
    root = Path(__file__).resolve().parent.parent
    env = {
        name: value
        for name, value in os.environ.items()
        if name != "PYGAME_HIDE_SUPPORT_PROMPT"
    }
    result = subprocess.run(
        [sys.executable, "-c", "import pacman.ui.backend.pygame_backend"],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout == ""
