"""Tests for the playing screen and the pause screen."""

from dataclasses import dataclass, field

import pytest
from fakes import FakeFactory, FakeNavigator, Marker

from pacman.game.contracts import GameSnapshot
from pacman.game.events import GameEvent, GameOver, LevelWon, Victory
from pacman.shared.types import Direction
from pacman.ui.backend.renderer import Key
from pacman.ui.scenes.pause import PauseScene
from pacman.ui.scenes.playing import PlayingScene
from pacman.ui.views.game_view import GameView
from pacman.ui.views.sprites import SpriteSheet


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
        """Not used: these tests do not draw."""
        raise AssertionError("not used by these tests")


def make_scene(
    session: FakeSession,
) -> tuple[PlayingScene, FakeNavigator, FakeFactory]:
    """Build a playing scene with fake dependencies.

    Args:
        session: The session the scene plays.

    Returns:
        The scene, the navigator that records its requests and the factory.
    """
    navigator = FakeNavigator()
    factory = FakeFactory()
    view = GameView(SpriteSheet())
    scene = PlayingScene(navigator, factory, session, view)
    return scene, navigator, factory


def test_arrow_keys_choose_the_direction_for_the_next_step() -> None:
    """The last arrow pressed is sent to the session on every step."""
    session = FakeSession()
    scene, _, _ = make_scene(session)
    scene.handle_key(Key.LEFT)
    scene.update(0.05)
    assert session.updates == [(0.05, Direction.LEFT)]


@pytest.mark.parametrize(
    ("letter", "arrow", "direction"),
    [
        ("W", Key.UP, Direction.UP),
        ("A", Key.LEFT, Direction.LEFT),
        ("S", Key.DOWN, Direction.DOWN),
        ("D", Key.RIGHT, Direction.RIGHT),
    ],
)
def test_wasd_choose_the_same_direction_as_the_arrows(
    letter: str, arrow: Key, direction: Direction
) -> None:
    """Each WASD letter asks for the same direction as its arrow."""
    with_letter = FakeSession()
    scene, _, _ = make_scene(with_letter)
    scene.handle_key(Key[letter])
    scene.update(0.05)
    with_arrow = FakeSession()
    scene, _, _ = make_scene(with_arrow)
    scene.handle_key(arrow)
    scene.update(0.05)
    assert with_letter.updates == with_arrow.updates == [(0.05, direction)]


def test_escape_opens_the_pause_screen_which_pauses_the_session() -> None:
    """ESC asks for the pause screen, and the pause screen pauses."""
    session = FakeSession()
    scene, navigator, _ = make_scene(session)
    scene.handle_key(Key.ESCAPE)
    assert isinstance(navigator.targets[0], PauseScene)
    assert session.pauses == 1


def test_game_over_leads_to_the_end_screen() -> None:
    """The end of the game asks for the game over screen."""
    session = FakeSession(script=[[GameOver()]])
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets[0].name == "GAME OVER"


def test_victory_leads_to_the_victory_screen() -> None:
    """Clearing the last level asks for the victory screen."""
    session = FakeSession(script=[[LevelWon(1), Victory()]])
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets[0].name == "VICTORY"


def test_a_cleared_level_keeps_playing() -> None:
    """LevelWon by itself does not change the screen."""
    session = FakeSession(script=[[LevelWon(1)]])
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets == []


def test_escape_in_pause_resumes_the_game() -> None:
    """Pressing ESC again resumes the session and shows the game."""
    session = FakeSession()
    game = Marker("game")
    navigator = FakeNavigator()
    pause = PauseScene(navigator, FakeFactory(), game, session)
    pause.handle_key(Key.ESCAPE)
    assert session.resumes == 1
    assert navigator.targets == [game]


def test_enter_in_pause_goes_back_to_the_menu() -> None:
    """ENTER in the pause screen leaves the game for the menu."""
    session = FakeSession()
    navigator = FakeNavigator()
    pause = PauseScene(navigator, FakeFactory(), Marker("game"), session)
    pause.handle_key(Key.ENTER)
    assert navigator.targets[-1].name == "menu"
    assert session.resumes == 0


def test_a_letter_in_pause_does_nothing() -> None:
    """W in the pause screen neither resumes the game nor leaves it."""
    session = FakeSession()
    navigator = FakeNavigator()
    pause = PauseScene(navigator, FakeFactory(), Marker("game"), session)
    pause.handle_key(Key["W"])
    assert session.resumes == 0
    assert navigator.targets == []


def test_the_menu_is_only_built_when_the_player_leaves() -> None:
    """Pausing does not build a menu that may never be shown."""
    factory = FakeFactory()
    PauseScene(FakeNavigator(), factory, Marker("game"), FakeSession())
    assert factory.built == []
