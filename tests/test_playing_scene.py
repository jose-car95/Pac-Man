"""Tests for the playing screen and the pause screen."""

from dataclasses import dataclass, field

import pytest
from fakes import FakeFactory, FakeNavigator, Marker, RecordingRenderer

from pacman.game.contracts import Cheat, GameSnapshot
from pacman.game.events import GameEvent, GameOver, LevelWon, Victory
from pacman.maze.board import GridBoard
from pacman.shared.types import Direction, Point, Position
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
    score: int = 0
    cheats: list[Cheat] = field(default_factory=list)
    cheated: bool = False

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

    def use_cheat(self, cheat: Cheat) -> None:
        """Remember the tricks that were used."""
        self.cheats.append(cheat)

    def snapshot(self) -> GameSnapshot:
        """Give a small game whose only meaningful value is the score."""
        return GameSnapshot(
            board=GridBoard([[9, 1, 3], [8, 0, 2], [12, 4, 6]]),
            player=Position(1, 1),
            player_direction=None,
            player_progress=0.0,
            player_point=Point(1.0, 1.0),
            ghosts=(),
            pacgums=frozenset(),
            super_pacgums=frozenset(),
            score=self.score,
            lives=0,
            level=1,
            time_left=0.0,
            paused=False,
            cheated=self.cheated,
        )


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
    scene = PlayingScene(navigator, factory, SpriteSheet(), session, view)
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


def test_game_over_leads_to_the_end_screen_with_the_score() -> None:
    """The end of the game asks for the game over screen and its score."""
    session = FakeSession(script=[[GameOver()]], score=1230)
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets[0].name == "screen_game_over 1230"


def test_victory_leads_to_the_victory_screen_with_the_score() -> None:
    """Clearing the last level asks for the victory screen and its score."""
    session = FakeSession(script=[[LevelWon(1), Victory()]], score=5400)
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets[0].name == "screen_victory 5400"


def test_a_cheated_game_asks_for_the_end_screen_without_a_name() -> None:
    """The scene tells the factory that cheats were used."""
    session = FakeSession(script=[[GameOver()]], score=1230, cheated=True)
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets[0].name == "screen_game_over 1230 cheated"


@pytest.mark.parametrize(
    ("key", "cheat"),
    [
        (Key.N1, Cheat.INVINCIBLE),
        (Key.N2, Cheat.SKIP_LEVEL),
        (Key.N3, Cheat.FREEZE),
        (Key.N4, Cheat.EXTRA_LIFE),
        (Key.N5, Cheat.FAST),
        (Key.N6, Cheat.THROUGH_WALLS),
    ],
)
def test_each_number_key_uses_its_cheat(key: Key, cheat: Cheat) -> None:
    """The scene passes the cheat of the key to the session."""
    session = FakeSession()
    scene, navigator, _ = make_scene(session)
    scene.handle_key(key)
    assert session.cheats == [cheat]
    assert navigator.targets == []


@pytest.mark.parametrize("key", [Key.N0, Key.N7, Key.N9, Key.Q, Key.SPACE])
def test_other_keys_use_no_cheat(key: Key) -> None:
    """Only the six keys of the cheats do something."""
    session = FakeSession()
    scene, _, _ = make_scene(session)
    scene.handle_key(key)
    assert session.cheats == []


def test_a_cleared_level_keeps_playing() -> None:
    """LevelWon by itself does not change the screen."""
    session = FakeSession(script=[[LevelWon(1)]])
    scene, navigator, _ = make_scene(session)
    scene.update(0.05)
    assert navigator.targets == []


def make_pause() -> tuple[PauseScene, FakeSession, FakeNavigator, Marker]:
    """Build a pause screen over a fake game.

    Returns:
        The pause screen, its session, its navigator and the paused game.
    """
    session = FakeSession()
    navigator = FakeNavigator()
    game = Marker("game")
    pause = PauseScene(navigator, FakeFactory(), SpriteSheet(), game, session)
    return pause, session, navigator, game


RESUME_SELECTED = ["PAUSED", "> Resume", "  Main menu"]
"""The pause menu with Resume selected."""

MAIN_MENU_SELECTED = ["PAUSED", "  Resume", "> Main menu"]
"""The pause menu with Main menu selected."""


def pause_lines(pause: PauseScene) -> list[str]:
    """Draw the pause screen and return the texts it wrote.

    Args:
        pause: The pause screen to draw.

    Returns:
        The texts written by the pause screen, from top to bottom.
    """
    renderer = RecordingRenderer()
    pause.draw(renderer)
    return renderer.texts


def test_pause_shows_its_two_options_with_resume_selected() -> None:
    """The pause menu lists Resume and Main menu; Resume starts selected."""
    pause, _, _, _ = make_pause()
    assert pause_lines(pause) == RESUME_SELECTED


@pytest.mark.parametrize("down", [Key.DOWN, Key["S"]])
def test_down_selects_the_next_option(down: Key) -> None:
    """The down arrow or S moves the marker to Main menu."""
    pause, _, _, _ = make_pause()
    pause.handle_key(down)
    assert pause_lines(pause) == MAIN_MENU_SELECTED


@pytest.mark.parametrize("up", [Key.UP, Key["W"]])
def test_up_selects_the_previous_option(up: Key) -> None:
    """The up arrow or W moves the marker back to Resume."""
    pause, _, _, _ = make_pause()
    pause.handle_key(Key.DOWN)
    pause.handle_key(up)
    assert pause_lines(pause) == RESUME_SELECTED


def test_the_selection_wraps_around() -> None:
    """Past the last option the marker goes back to the first one."""
    pause, _, _, _ = make_pause()
    pause.handle_key(Key.DOWN)
    pause.handle_key(Key.DOWN)
    assert pause_lines(pause) == RESUME_SELECTED
    pause.handle_key(Key.UP)
    assert pause_lines(pause) == MAIN_MENU_SELECTED


def test_enter_on_resume_resumes_the_game() -> None:
    """ENTER right after pausing chooses Resume: back to the game."""
    pause, session, navigator, game = make_pause()
    pause.handle_key(Key.ENTER)
    assert session.resumes == 1
    assert navigator.targets == [game]


def test_enter_on_main_menu_goes_back_to_the_menu() -> None:
    """Down, then ENTER, leaves the game for the main menu."""
    pause, session, navigator, _ = make_pause()
    pause.handle_key(Key.DOWN)
    pause.handle_key(Key.ENTER)
    assert navigator.targets[-1].name == "menu"
    assert session.resumes == 0


def test_escape_resumes_whatever_is_selected() -> None:
    """ESC is a shortcut to Resume, even with Main menu selected."""
    pause, session, navigator, game = make_pause()
    pause.handle_key(Key.DOWN)
    pause.handle_key(Key.ESCAPE)
    assert session.resumes == 1
    assert navigator.targets == [game]


@pytest.mark.parametrize("key", [Key.LEFT, Key.RIGHT, Key["A"], Key["D"]])
def test_other_keys_in_pause_do_nothing(key: Key) -> None:
    """Keys that are not for the pause menu change nothing."""
    pause, session, navigator, _ = make_pause()
    pause.handle_key(key)
    assert session.resumes == 0
    assert navigator.targets == []
    assert pause_lines(pause) == RESUME_SELECTED


def test_the_menu_is_only_built_when_the_player_leaves() -> None:
    """Pausing does not build a menu that may never be shown."""
    factory = FakeFactory()
    PauseScene(
        FakeNavigator(),
        factory,
        SpriteSheet(),
        Marker("game"),
        FakeSession()
    )
    assert factory.built == []
