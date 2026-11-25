"""Tests for the text helper and the simple screens: menu, end, error."""

from fakes import FakeFactory, FakeNavigator, RecordingRenderer

from pacman.config.models import GameConfig
from pacman.maze.provider import MazeGeneratorProvider
from pacman.ui.backend.renderer import Key
from pacman.ui.scenes.error import ERROR_SECONDS, ErrorScene
from pacman.ui.scenes.factory import GameSceneFactory
from pacman.ui.scenes.menu import MenuScene
from pacman.ui.scenes.message import MessageScene
from pacman.ui.scenes.playing import PlayingScene
from pacman.ui.scenes.text import LINE_HEIGHT, MARGIN, draw_lines


class PlacedRenderer(RecordingRenderer):
    """Remembers where each text was written."""

    def __init__(self) -> None:
        """Start with no texts."""
        super().__init__()
        self.placed: list[tuple[str, int, int]] = []

    def draw_text(
        self, text: str, x: int, y: int, color: tuple[int, int, int]
    ) -> None:
        """Record the text and its place."""
        super().draw_text(text, x, y, color)
        self.placed.append((text, x, y))


def test_lines_are_written_one_under_the_other() -> None:
    """No two lines share a place, so they never overlap."""
    renderer = PlacedRenderer()
    draw_lines(renderer, ["first", "second"])
    assert renderer.placed == [
        ("first", MARGIN, MARGIN),
        ("second", MARGIN, MARGIN + LINE_HEIGHT),
    ]


def test_lines_can_start_below_other_text() -> None:
    """The pause text goes under the line that the game already drew."""
    renderer = PlacedRenderer()
    draw_lines(renderer, ["below"], first_line=1)
    assert renderer.placed == [("below", MARGIN, MARGIN + LINE_HEIGHT)]


def test_enter_in_the_menu_starts_a_new_game() -> None:
    """The game screen is built when ENTER is pressed, not before."""
    navigator = FakeNavigator()
    factory = FakeFactory()
    menu = MenuScene(navigator, factory)
    assert factory.built == []
    menu.handle_key(Key.ENTER)
    assert navigator.targets[0].name == "new game"


def test_escape_in_the_menu_closes_the_game() -> None:
    """ESC in the menu is the way out of the game."""
    navigator = FakeNavigator()
    MenuScene(navigator, FakeFactory()).handle_key(Key.ESCAPE)
    assert navigator.quits == 1


def test_the_end_screen_shows_its_title_and_goes_to_the_menu() -> None:
    """The title is drawn, and ENTER builds a fresh menu."""
    navigator = FakeNavigator()
    factory = FakeFactory()
    message = MessageScene(navigator, factory, "GAME OVER")
    renderer = RecordingRenderer()
    message.draw(renderer)
    assert "GAME OVER" in renderer.texts
    assert factory.built == []
    message.handle_key(Key.ENTER)
    assert navigator.targets[0].name == "menu"


def test_the_error_screen_shows_the_message_and_closes_by_itself() -> None:
    """The message is drawn, keys are ignored, and time closes the game."""
    navigator = FakeNavigator()
    error = ErrorScene(navigator, "boom")
    renderer = RecordingRenderer()
    error.draw(renderer)
    assert "boom" in renderer.texts
    error.handle_key(Key.ENTER)
    error.update(ERROR_SECONDS)
    assert navigator.quits == 1


def test_the_factory_builds_each_screen() -> None:
    """Menu, new game and end screen come out of the real factory."""
    factory = GameSceneFactory(
        GameConfig(), MazeGeneratorProvider(), FakeNavigator()
    )
    assert isinstance(factory.menu(), MenuScene)
    assert isinstance(factory.new_game(), PlayingScene)
    assert isinstance(factory.finished("VICTORY"), MessageScene)
