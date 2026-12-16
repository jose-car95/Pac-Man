"""Fake objects shared by the UI tests. They draw nothing."""

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pacman.ui.views.panels import Panel
from pacman.ui.backend.renderer import Color, Image, Key, Renderer


class RecordingRenderer:
    """A renderer that remembers what it was asked to draw.

    ``run`` calls the frame callback ``frames`` times, each time with the
    same delta time, and stops early if ``stop`` was called.
    """

    def __init__(self, frames: int = 0, frame_dt: float = 1.0 / 60.0) -> None:
        """Create the renderer.

        Args:
            frames: How many frames ``run`` delivers.
            frame_dt: The delta time of each frame, in seconds.
        """
        self.frames = frames
        self.frame_dt = frame_dt
        self.opened: tuple[int, int, str] | None = None
        self.closed = 0
        self.clears = 0
        self.presents = 0
        self.texts: list[str] = []
        self.stopped = False
        self.key_down: Callable[[Key], None] | None = None
        self.quit_callback: Callable[[], None] | None = None
        self.frame_callback: Callable[[float], None] | None = None

    def open_window(self, width: int, height: int, title: str) -> None:
        """Record the window that was asked for."""
        self.opened = (width, height, title)

    def close_window(self) -> None:
        """Count the closes."""
        self.closed += 1

    def clear(self) -> None:
        """Count the clears."""
        self.clears += 1

    def load_image(self, path: Path) -> Image:
        """Return an empty image."""
        return Image(object())

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Draw nothing."""

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Record the text."""
        self.texts.append(text)

    def present(self) -> None:
        """Count the presents."""
        self.presents += 1

    def on_key_down(self, callback: Callable[[Key], None]) -> None:
        """Keep the key callback."""
        self.key_down = callback

    def on_key_up(self, callback: Callable[[Key], None]) -> None:
        """Do nothing with key releases."""

    def on_quit(self, callback: Callable[[], None]) -> None:
        """Keep the quit callback."""
        self.quit_callback = callback

    def on_frame(self, callback: Callable[[float], None]) -> None:
        """Keep the frame callback."""
        self.frame_callback = callback

    def run(self) -> None:
        """Deliver the frames, as the real loop would."""
        for _ in range(self.frames):
            if self.stopped or self.frame_callback is None:
                return
            self.frame_callback(self.frame_dt)

    def stop(self) -> None:
        """Make ``run`` return."""
        self.stopped = True


@dataclass
class FakeNavigator:
    """A navigator that records where the scenes ask to go."""

    targets: list[Any] = field(default_factory=list)
    quits: int = 0

    def go_to(self, scene: Any) -> None:
        """Record the scene."""
        self.targets.append(scene)

    def quit(self) -> None:
        """Count the quits."""
        self.quits += 1


class Marker:
    """A screen that is only identified by its name."""

    def __init__(self, name: str) -> None:
        """Remember the name."""
        self.name = name

    def update(self, dt: float) -> None:
        """Nothing moves."""

    def handle_key(self, key: Key) -> None:
        """Ignore the keys."""

    def draw(self, renderer: Renderer) -> None:
        """Draw nothing."""


@dataclass
class FakeFactory:
    """Builds markers, and counts how many screens were asked for."""

    built: list[str] = field(default_factory=list)
    saved: list[tuple[str, int]] = field(default_factory=list)

    def menu(self) -> Any:
        """Return the menu marker."""
        self.built.append("menu")
        return Marker("menu")

    def new_game(self) -> Any:
        """Return the new game marker."""
        self.built.append("new game")
        return Marker("new game")

    def finished(self, screen: Panel, score: int, cheated: bool) -> Any:
        """Return a marker with the image and the score of the end screen."""
        name = f"{screen.name} {score}" + (" cheated" if cheated else "")
        self.built.append(name)
        return Marker(name)

    def highscores(self) -> Any:
        """Return the highscores marker."""
        self.built.append("highscores")
        return Marker("highscores")

    def save_score(self, name: str, points: int) -> Any:
        """Remember the saved score and return the highscores marker."""
        self.saved.append((name, points))
        return self.highscores()

    def instructions(self) -> Any:
        """Return the instructions marker."""
        self.built.append("instructions")
        return Marker("instructions")
