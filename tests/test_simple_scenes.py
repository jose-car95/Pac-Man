"""Tests for the text helper and the simple screens: menu, end, error."""

import importlib
import json
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from fakes import FakeFactory, FakeNavigator, RecordingRenderer

from pacman.config.models import GameConfig
from pacman.highscore.ranking import Score
from pacman.maze.provider import MazeGeneratorProvider
from pacman.ui.backend.renderer import Image, Key
from pacman.ui.scenes.error import ERROR_SECONDS, ErrorScene
from pacman.ui.scenes.factory import GameSceneFactory
from pacman.ui.scenes.menu import MenuScene
from pacman.ui.scenes.message import MessageScene
from pacman.ui.scenes.name_entry import NameEntryScene
from pacman.ui.scenes.playing import PlayingScene
from pacman.ui.layout import WINDOW_HEIGHT, WINDOW_WIDTH
from pacman.ui.views.text import LINE_HEIGHT, MARGIN, draw_lines
from pacman.ui.views.sprites import SpriteSheet
from pacman.ui.views.panels import GAME_OVER_SCREEN, VICTORY_SCREEN, Panel

TEXT_HEIGHT = 24
"""Height of a line of text, in pixels (the size of the default font)."""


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


def load_text() -> ModuleType:
    """Import the text module inside each test that needs its new names.

    Returns:
        The ``pacman.ui.views.text`` module.
    """
    return importlib.import_module("pacman.ui.views.text")


def test_a_centred_text_leaves_the_same_room_on_both_sides() -> None:
    """Inside a space 400 px wide that starts at 100."""
    text = load_text()
    x = text.centered_x("HIGHSCORES", 100, 400)
    width = len("HIGHSCORES") * text.CHARACTER_WIDTH
    assert abs((x - 100) - (500 - (x + width))) <= 1


def test_a_longer_text_starts_further_left() -> None:
    """More letters, more room taken, so it starts earlier."""
    text = load_text()
    long_x = text.centered_x("INSTRUCTIONS", 0, WINDOW_WIDTH)
    assert long_x < text.centered_x("RULES", 0, WINDOW_WIDTH)


def test_a_block_is_centred_by_its_longest_line() -> None:
    """Every line of a block starts where the longest one is centred."""
    text = load_text()
    lines = ["AB", "ABCDEF", "ABC"]
    expected = text.centered_x("ABCDEF", 100, 400)
    assert text.block_x(lines, 100, 400) == expected


def test_the_help_goes_at_the_bottom_left() -> None:
    """A help line is on the left margin, just above the bottom edge."""
    renderer = PlacedRenderer()
    load_text().draw_help(renderer, "ENTER: continue")
    [(help_text, x, y)] = renderer.placed
    assert (help_text, x) == ("ENTER: continue", MARGIN)
    assert WINDOW_HEIGHT - MARGIN - LINE_HEIGHT <= y
    assert y + TEXT_HEIGHT <= WINDOW_HEIGHT


def test_a_screen_of_text_centres_its_title_and_its_block() -> None:
    """Title centred alone, the rest as one block, the help at the bottom."""
    renderer = PlacedRenderer()
    lines = ["HIGHSCORES", " 1. AB  10", "10. ABCDEFGHIJ  5"]
    MessageScene(
        FakeNavigator(),
        FakeFactory(),
        SpriteSheet(),
        lines
    ).draw(renderer)
    text = load_text()
    title_x = text.centered_x("HIGHSCORES", 0, WINDOW_WIDTH)
    body_x = text.block_x(lines[1:], 0, WINDOW_WIDTH)
    placed = {line: (x, y) for line, x, y in renderer.placed}
    top = placed["HIGHSCORES"][1]
    assert placed["HIGHSCORES"] == (title_x, top)
    assert placed[" 1. AB  10"] == (body_x, top + LINE_HEIGHT)
    assert placed["10. ABCDEFGHIJ  5"] == (body_x, top + 2 * LINE_HEIGHT)
    help_x, help_y = placed["ENTER: continue"]
    assert help_x == MARGIN
    assert help_y > top + 2 * LINE_HEIGHT


MENU = [
    "PAC-MAN",
    "> Start Game",
    "  View Highscores",
    "  Instructions",
    "  Exit",
]
"""The menu box when the menu opens: Start Game is selected."""


def make_menu() -> tuple[MenuScene, FakeNavigator, FakeFactory]:
    """Build a main menu with fake dependencies.

    Returns:
        The menu, the navigator that records its requests and the factory.
    """
    navigator = FakeNavigator()
    factory = FakeFactory()
    return MenuScene(navigator, factory, SpriteSheet()), navigator, factory


def menu_texts(menu: MenuScene) -> list[str]:
    """Draw the menu and return the texts it wrote.

    Args:
        menu: The menu to draw.

    Returns:
        The texts, in the order they were written.
    """
    renderer = RecordingRenderer()
    menu.draw(renderer)
    return renderer.texts


class ImageRenderer(RecordingRenderer):
    """Remembers every image drawn, by the name of its file, and its place."""

    def __init__(self) -> None:
        """Start with no images."""
        super().__init__()
        self.images: list[tuple[str, int, int]] = []

    def load_image(self, path: Path) -> Image:
        """Give an image that remembers the name of its file."""
        return Image(path.stem)

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Record the image and its place."""
        self.images.append((str(image), x, y))


def test_the_menu_is_drawn_in_the_small_panel() -> None:
    """One image, centred in the window."""
    menu, _, _ = make_menu()
    renderer = ImageRenderer()
    menu.draw(renderer)
    left = (WINDOW_WIDTH - 408) // 2
    top = (WINDOW_HEIGHT - 336) // 2
    assert renderer.images == [("panel_small", left, top)]


def test_a_screen_of_text_is_drawn_in_the_large_panel() -> None:
    """The highscores and the instructions need more room."""
    renderer = ImageRenderer()
    MessageScene(
        FakeNavigator(),
        FakeFactory(),
        SpriteSheet(),
        ["TITLE"]
    ).draw(renderer)
    assert [name for name, _, _ in renderer.images] == ["panel_large"]


def test_the_menu_shows_its_four_options() -> None:
    """The title and the options, with Start Game selected."""
    menu, _, _ = make_menu()
    assert menu_texts(menu) == MENU


@pytest.mark.parametrize("down", [Key.DOWN, Key["S"]])
def test_down_selects_the_next_option(down: Key) -> None:
    """The down arrow or S moves the marker to View Highscores."""
    menu, _, _ = make_menu()
    menu.handle_key(down)
    assert menu_texts(menu)[1:3] == ["  Start Game", "> View Highscores"]


@pytest.mark.parametrize("up", [Key.UP, Key["W"]])
def test_up_from_the_first_option_wraps_to_exit(up: Key) -> None:
    """Above Start Game the marker goes round to Exit."""
    menu, _, _ = make_menu()
    menu.handle_key(up)
    assert menu_texts(menu)[-1] == "> Exit"
    assert "> Start Game" not in menu_texts(menu)


@pytest.mark.parametrize(
    ("downs", "screen"),
    [(0, "new game"), (1, "highscores"), (2, "instructions")],
)
def test_enter_opens_the_selected_screen(downs: int, screen: str) -> None:
    """Each option builds its screen only when it is chosen."""
    menu, navigator, factory = make_menu()
    for _ in range(downs):
        menu.handle_key(Key.DOWN)
    assert factory.built == []
    menu.handle_key(Key.ENTER)
    assert [target.name for target in navigator.targets] == [screen]


def test_enter_on_exit_closes_the_game() -> None:
    """Exit is the last option, and choosing it quits."""
    menu, navigator, _ = make_menu()
    for _ in range(3):
        menu.handle_key(Key.DOWN)
    menu.handle_key(Key.ENTER)
    assert navigator.quits == 1
    assert navigator.targets == []


def test_escape_in_the_menu_closes_the_game() -> None:
    """ESC is a shortcut to Exit, whatever is selected."""
    menu, navigator, _ = make_menu()
    menu.handle_key(Key.DOWN)
    menu.handle_key(Key.ESCAPE)
    assert navigator.quits == 1


@pytest.mark.parametrize("key", [Key.LEFT, Key.RIGHT, Key["A"], Key["D"]])
def test_other_keys_in_the_menu_do_nothing(key: Key) -> None:
    """Keys that are not for the menu change nothing."""
    menu, navigator, _ = make_menu()
    menu.handle_key(key)
    assert navigator.targets == []
    assert navigator.quits == 0
    assert menu_texts(menu) == MENU


def test_the_end_screen_shows_its_title_and_goes_to_the_menu() -> None:
    """The lines and the help line are drawn; ENTER builds a fresh menu."""
    navigator = FakeNavigator()
    factory = FakeFactory()
    message = MessageScene(navigator, factory, SpriteSheet(), ["GAME OVER"])
    renderer = RecordingRenderer()
    message.draw(renderer)
    assert renderer.texts == ["GAME OVER", "ENTER: continue"]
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
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        []
    )
    assert isinstance(factory.menu(), MenuScene)
    assert isinstance(factory.new_game(), PlayingScene)
    screen = factory.finished(VICTORY_SCREEN, 5400, False)
    assert isinstance(screen, NameEntryScene)


def test_the_end_screen_shows_the_final_score() -> None:
    """The points the player made; GAME OVER is drawn in the image."""
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        []
    )
    renderer = RecordingRenderer()
    factory.finished(GAME_OVER_SCREEN, 1230, False).draw(renderer)
    assert renderer.texts[0] == "SCORE 1230"
    assert "GAME OVER" not in renderer.texts


class ImageNames(RecordingRenderer):
    """Remembers the names of the images it draws."""

    def __init__(self) -> None:
        """Start with no images."""
        super().__init__()
        self.images: list[str] = []

    def load_image(self, path: Path) -> Image:
        """Give an image that remembers the name of its file."""
        return Image(path.stem)

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Record the name of the image."""
        self.images.append(str(image))


@pytest.mark.parametrize(
    ("screen", "panel"),
    [
        (VICTORY_SCREEN, "screen_victory"),
        (GAME_OVER_SCREEN, "screen_game_over")
    ],
)
def test_a_cheated_game_shows_its_score_and_does_not_ask_for_a_name(
    screen: Panel, panel: str
) -> None:
    """The end screen, the score and a note: nothing is typed or saved."""
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        []
    )
    end = factory.finished(screen, 0, True)
    assert isinstance(end, MessageScene)
    renderer = ImageNames()
    end.draw(renderer)
    assert renderer.images == [panel]
    assert renderer.texts[:3] == [
        "SCORE 0",
        "CHEATS USED",
        "THE SCORE IS NOT SAVED",
    ]


def test_the_highscores_screen_lists_the_loaded_scores() -> None:
    """The factory shows the table it was given at the start."""
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(), [Score("ANA", 300)],
    )
    screen = factory.highscores()
    renderer = RecordingRenderer()
    screen.draw(renderer)
    assert isinstance(screen, MessageScene)
    assert renderer.texts == [" 1. ANA  300", "ENTER: continue"]


def test_the_highscores_screen_with_no_scores() -> None:
    """An empty table still gives a screen, with a clear message."""
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        []
    )
    renderer = RecordingRenderer()
    factory.highscores().draw(renderer)
    assert renderer.texts == ["NO HIGHSCORES YET", "ENTER: continue"]


def test_the_instructions_screen_shows_the_controls_and_the_rules() -> None:
    """The real text, with the numbers of the settings, and the help line."""
    factory = GameSceneFactory(
        GameConfig(lives=7),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        []
    )
    screen = factory.instructions()
    renderer = RecordingRenderer()
    screen.draw(renderer)
    assert isinstance(screen, MessageScene)
    assert renderer.texts[0] == "INSTRUCTIONS"
    assert "A ghost catches you: you lose a life (7 lives)." in renderer.texts
    assert renderer.texts[-1] == "ENTER: continue"


def saved_file(folder: Path) -> Any:
    """Read the highscore file that the game wrote.

    Args:
        folder: The folder the game was run from.

    Returns:
        The JSON content of ``highscores.json``.
    """
    text = (folder / "highscores.json").read_text(encoding="utf-8")
    return json.loads(text)


def test_saving_a_score_writes_the_file_and_shows_the_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The new score goes to its place, in the file and on the screen."""
    monkeypatch.chdir(tmp_path)
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(), [Score("ANA", 300)],
    )
    screen = factory.save_score("ABEL", 1230)
    renderer = RecordingRenderer()
    screen.draw(renderer)
    assert renderer.texts == [
        " 1. ABEL  1230",
        " 2. ANA  300",
        "ENTER: continue",
    ]
    assert saved_file(tmp_path) == [
        {"name": "ABEL", "points": 1230},
        {"name": "ANA", "points": 300},
    ]


def test_a_saved_score_is_in_the_list_of_the_menu_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The table in memory changes, not only the file."""
    monkeypatch.chdir(tmp_path)
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        []
    )
    factory.save_score("ABEL", 1230)
    renderer = RecordingRenderer()
    factory.highscores().draw(renderer)
    assert " 1. ABEL  1230" in renderer.texts


def test_a_score_below_a_full_table_does_not_enter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The list and the file stay as they were."""
    monkeypatch.chdir(tmp_path)
    full = [Score(f"P{place}", 1000 - place) for place in range(10)]
    factory = GameSceneFactory(
        GameConfig(),
        MazeGeneratorProvider(),
        FakeNavigator(),
        SpriteSheet(),
        full
    )
    factory.save_score("ABEL", 5)
    renderer = RecordingRenderer()
    factory.highscores().draw(renderer)
    assert not any("ABEL" in text for text in renderer.texts)
    assert len(saved_file(tmp_path)) == 10
