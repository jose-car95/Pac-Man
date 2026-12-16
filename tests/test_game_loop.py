"""Tests for the fixed time step of the main loop."""

from pathlib import Path

import pytest
from fakes import RecordingRenderer

from pacman.ui.backend.renderer import Image, Key, Renderer
from pacman.ui.game_loop import MAX_FRAME, STEP, GameLoop
from pacman.ui.scenes.manager import SceneManager
from pacman.ui.views.sprites import SpriteSheet


class CountingScene:
    """A scene that only counts its updates and draws."""

    def __init__(self) -> None:
        """Start with no steps."""
        self.steps = 0
        self.draws = 0

    def update(self, dt: float) -> None:
        """Count one step."""
        self.steps += 1

    def handle_key(self, key: Key) -> None:
        """Ignore the keys."""

    def draw(self, renderer: Renderer) -> None:
        """Count one draw."""
        self.draws += 1


def make_loop() -> tuple[GameLoop, CountingScene, RecordingRenderer]:
    """Build a loop with a counting scene.

    Returns:
        The loop, its scene and the fake renderer.
    """
    manager = SceneManager()
    scene = CountingScene()
    manager.start(scene)
    renderer = RecordingRenderer()
    return GameLoop(manager, renderer, SpriteSheet()), scene, renderer


def test_a_frame_of_a_tenth_of_a_second_gives_six_steps() -> None:
    """Six steps of 1/60 fit in 0.1 s; the rest waits for the next frame."""
    loop, scene, _ = make_loop()
    loop.on_frame(0.1)
    assert scene.steps == 6


def test_the_leftover_time_is_kept_for_the_next_frame() -> None:
    """Two short frames make one more step than either alone."""
    loop, scene, _ = make_loop()
    loop.on_frame(STEP / 2)
    assert scene.steps == 0
    loop.on_frame(STEP / 2)
    assert scene.steps == 1


def test_a_very_long_frame_is_cut() -> None:
    """A stall of several seconds gives at most MAX_FRAME worth of steps."""
    loop, scene, _ = make_loop()
    loop.on_frame(10.0)
    assert scene.steps == pytest.approx(MAX_FRAME / STEP, abs=1)


def test_every_frame_draws_and_presents_once() -> None:
    """The picture is drawn even when no step happened."""
    loop, scene, renderer = make_loop()
    loop.on_frame(0.0)
    loop.on_frame(0.0)
    assert scene.draws == 2
    assert renderer.clears == 2
    assert renderer.presents == 2


def test_every_frame_starts_with_the_background() -> None:
    """The background covers the window before the scene draws."""
    calls: list[str] = []

    class OrderRenderer(RecordingRenderer):
        def load_image(self, path: Path) -> Image:
            return Image(path.stem)

        def draw_image(self, image: Image, x: int, y: int) -> None:
            calls.append(f"{image} {x} {y}")

    class MarkingScene(CountingScene):
        def draw(self, renderer: Renderer) -> None:
            calls.append("scene")

    manager = SceneManager()
    manager.start(MarkingScene())
    GameLoop(manager, OrderRenderer(), SpriteSheet()).on_frame(0.0)
    assert calls == ["background 0 0", "scene"]


def test_quit_stops_the_renderer_and_the_steps() -> None:
    """After the window is closed no more steps run."""
    loop, scene, renderer = make_loop()
    loop.on_quit()
    loop.on_frame(1.0)
    assert scene.steps == 0
    assert renderer.stopped


def test_the_renderer_is_stopped_when_the_scenes_quit() -> None:
    """A scene that quits the game also stops the renderer's loop."""
    manager = SceneManager()
    manager.start(CountingScene())
    renderer = RecordingRenderer()
    loop = GameLoop(manager, renderer, SpriteSheet())
    manager.quit()
    loop.on_frame(0.1)
    assert renderer.stopped


def test_keys_are_sent_to_the_current_scene() -> None:
    """The loop is the only bridge between the window and the scenes."""
    manager = SceneManager()
    received: list[Key] = []

    class KeyScene(CountingScene):
        def handle_key(self, key: Key) -> None:
            received.append(key)

    manager.start(KeyScene())
    loop = GameLoop(manager, RecordingRenderer(), SpriteSheet())
    loop.on_key(Key.ENTER)
    assert received == [Key.ENTER]
