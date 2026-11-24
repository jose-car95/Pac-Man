"""Tests for the playing screen and the pause screen."""

from dataclasses import dataclass, field
from typing import Any


from pacman.game.contracts import GameSnapshot
from pacman.game.events import GameEvent, GameOver, LevelWon, Victory
from pacman.shared.types import Direction
from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.scenes.playing import PlayingScene


@dataclass
class FakeSession:
    """A session that reports scripted events and remembers its calls."""

    script: list[list[GameEvent]] = field(default_factory=list)
    updates: list[tuple[float, Direction | None]] = field(default_factory=list)
    pauses: int = 0
    resumes: int = 0

    def update(self, dt: float, action: Direction | None) -> list[GameEvent]:
        """Record the step and return the next scripted events."""
        self.updates.append((dt, action))
        return self.script.pop(0) if self.script else []

    def pause(self) -> None:
        """Count the pauses."""
        self.pauses += 1

    def resume(self) -> None:
        """Count the resumes."""
        self.resumes += 1

    def snapshot(self) -> GameSnapshot:
        """Return nothing: the placeholder HUD reads it only when drawing."""
        raise AssertionError("not used by these tests")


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
class FakeScreens:
    """The screens, as markers that can be recognised."""

    def menu(self) -> Any:
        """Return the menu marker."""
        return Marker("menu")

    def new_game(self) -> Any:
        """Return the new game marker."""
        return Marker("new game")

    def finished(self, text: str) -> Any:
        """Return a marker with the title of the end screen."""
        return Marker(text)


def make_scene(
    session: FakeSession,
) -> tuple[PlayingScene, FakeNavigator]:
    """Build a playing scene with fake dependencies.

    Args:
        session: The session the scene plays.

    Returns:
        The scene and the navigator that records its requests.
    """
    navigator = FakeNavigator()
    return PlayingScene(navigator, FakeScreens(), session), navigator


def test_arrow_keys_choose_the_direction_for_the_next_step() -> None:
    """The last arrow pressed is sent to the session on every step."""
    session = FakeSession()
    scene, _ = make_scene(session)
    scene.handle_key(Key.LEFT)
    scene.update(0.05)
    assert session.updates == [(0.05, Direction.LEFT)]


def test_escape_pauses_the_game_and_shows_the_pause_screen() -> None:
    """ESC pauses the session and asks for the pause screen."""
    session = FakeSession()
    scene, navigator = make_scene(session)
    scene.handle_key(Key.ESCAPE)
    assert session.pauses == 1
    assert len(navigator.targets) == 1


def test_game_over_leads_to_the_end_screens() -> None:
    """The end of the game asks for the game over screens."""
    session = FakeSession(script=[[GameOver()]])
    scene, navigator = make_scene(session)
    scene.update(0.05)
    assert isinstance(navigator.targets[0], Marker)
    assert navigator.targets[0].name == "GAME OVER"


def test_victory_leads_to_the_victory_screens() -> None:
    """Clearing the last level asks for the victory screens."""
    session = FakeSession(script=[[LevelWon(1), Victory()]])
    scene, navigator = make_scene(session)
    scene.update(0.05)
    assert navigator.targets[0].name == "VICTORY"


def test_a_cleared_level_keeps_playing() -> None:
    """LevelWon by itself does not change the screen."""
    session = FakeSession(script=[[LevelWon(1)]])
    scene, navigator = make_scene(session)
    scene.update(0.05)
    assert navigator.targets == []


def test_escape_in_pause_resumes_the_game() -> None:
    """Pressing ESC again resumes the session and shows the game."""
    session = FakeSession()
    scene, navigator = make_scene(session)
    scene.handle_key(Key.ESCAPE)
    pause = navigator.targets[0]
    pause.handle_key(Key.ESCAPE)
    assert session.resumes == 1
    assert navigator.targets[-1] is scene


def test_enter_in_pause_goes_back_to_the_menu() -> None:
    """ENTER in the pause screen leaves the game for the menu."""
    session = FakeSession()
    scene, navigator = make_scene(session)
    scene.handle_key(Key.ESCAPE)
    pause = navigator.targets[0]
    pause.handle_key(Key.ENTER)
    assert navigator.targets[-1].name == "menu"
