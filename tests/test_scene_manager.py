"""Tests for the state machine that switches between scenes."""

from fakes import RecordingRenderer

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.error import ERROR_SECONDS, ErrorScene
from pacman.ui.scenes.manager import SceneManager


class RecordingScene:
    """A scene that remembers its calls and can fail on purpose."""

    def __init__(
        self,
        name: str = "scene",
        fail_with: Exception | None = None,
        on_update: "SceneManager | None" = None,
        go_to_after_update: "RecordingScene | None" = None,
    ) -> None:
        """Create the scene.

        Args:
            name: A label for the scene.
            fail_with: An exception to raise on every update, if any.
            on_update: A manager to quit when the scene updates.
            go_to_after_update: A scene to ask for after an update.
        """
        self.name = name
        self.fail_with = fail_with
        self.updates: list[float] = []
        self.keys: list[Key] = []
        self.draws = 0
        self.manager = on_update
        self.next_scene = go_to_after_update

    def update(self, dt: float) -> None:
        """Record the step, then fail or ask for the next scene."""
        self.updates.append(dt)
        if self.fail_with is not None:
            raise self.fail_with
        if self.manager is not None and self.next_scene is not None:
            self.manager.go_to(self.next_scene)

    def handle_key(self, key: Key) -> None:
        """Record the key."""
        self.keys.append(key)

    def draw(self, renderer: Renderer) -> None:
        """Record the draw and write the label."""
        self.draws += 1
        renderer.draw_text(self.name, 0, 0, (255, 255, 255))


def test_the_first_scene_receives_the_updates() -> None:
    """After start, the updates go to that scene."""
    manager = SceneManager()
    scene = RecordingScene()
    manager.start(scene)
    manager.update(0.5)
    assert scene.updates == [0.5]


def test_go_to_switches_from_the_next_step() -> None:
    """A scene that asks for another one is replaced after its update."""
    manager = SceneManager()
    second = RecordingScene("second")
    first = RecordingScene("first")
    first.manager = manager
    first.next_scene = second
    manager.start(first)
    manager.update(0.1)
    manager.update(0.1)
    assert first.updates == [0.1]
    assert second.updates == [0.1]


def test_keys_go_to_the_current_scene() -> None:
    """Keys are delivered to whichever scene is shown."""
    manager = SceneManager()
    scene = RecordingScene()
    manager.start(scene)
    manager.handle_key(Key.LEFT)
    assert scene.keys == [Key.LEFT]


def test_quit_stops_the_game() -> None:
    """After quit the manager reports that the game is over."""
    manager = SceneManager()
    manager.start(RecordingScene())
    assert manager.running
    manager.quit()
    assert not manager.running


def test_an_error_in_update_shows_the_message_without_a_traceback() -> None:
    """The error is drawn on an error screen, and the game keeps running."""
    manager = SceneManager()
    manager.start(RecordingScene(fail_with=ValueError("boom")))
    manager.update(0.1)
    renderer = RecordingRenderer()
    manager.draw(renderer)
    assert "boom" in renderer.texts
    assert manager.running


def test_an_error_in_draw_is_shown_on_the_next_step() -> None:
    """A scene that fails while drawing is replaced by the error screen."""
    manager = SceneManager()

    class BrokenDraw(RecordingScene):
        def draw(self, renderer: Renderer) -> None:
            raise RuntimeError("cannot draw")

    manager.start(BrokenDraw())
    manager.draw(RecordingRenderer())
    manager.update(0.0)
    renderer = RecordingRenderer()
    manager.draw(renderer)
    assert "cannot draw" in renderer.texts


def test_the_error_screen_closes_the_game_after_a_few_seconds() -> None:
    """The message stays for ERROR_SECONDS, then the game quits."""
    manager = SceneManager()
    manager.start(RecordingScene(fail_with=ValueError("boom")))
    manager.update(0.1)
    manager.update(ERROR_SECONDS / 2)
    assert manager.running
    manager.update(ERROR_SECONDS)
    assert not manager.running


def test_an_error_on_the_error_screen_closes_the_game_at_once() -> None:
    """A failing error screen does not loop forever."""
    manager = SceneManager()
    manager.start(RecordingScene(fail_with=ValueError("first")))
    manager.update(0.0)
    assert isinstance(manager._current, ErrorScene)

    class Failing(ErrorScene):
        def update(self, dt: float) -> None:
            raise ValueError("second")

    manager._current = Failing(manager, "x")
    manager.update(0.0)
    assert not manager.running
