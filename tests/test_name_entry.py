"""Tests for the end screen where the player types a name."""

import pytest
from fakes import FakeFactory, FakeNavigator, RecordingRenderer

from pacman.ui.backend.renderer import Color, Key
from pacman.ui.layout import WINDOW_HEIGHT
from pacman.ui.scenes.name_entry import NameEntryScene
from pacman.ui.views.text import LINE_HEIGHT, MARGIN

HELP = "TYPE YOUR NAME   BACKSPACE: delete   ENTER: save   ESC: skip"
"""The keys of the screen, shown at the bottom."""

ERROR = "TYPE A NAME FIRST"
"""The line shown when ENTER is pressed without a valid name."""


def make_entry() -> tuple[NameEntryScene, FakeNavigator, FakeFactory]:
    """Build the screen after a lost game of 1230 points.

    Returns:
        The screen, the navigator that records its requests and the factory.
    """
    navigator = FakeNavigator()
    factory = FakeFactory()
    scene = NameEntryScene(navigator, factory, "GAME OVER", 1230)
    return scene, navigator, factory


def type_keys(scene: NameEntryScene, *names: str) -> None:
    """Press some keys, given by name, one after the other.

    Args:
        scene: The screen that gets the keys.
        names: Names of ``Key`` members, such as ``"A"`` or ``"N7"``.
    """
    for name in names:
        scene.handle_key(Key[name])


def texts(scene: NameEntryScene) -> list[str]:
    """Draw the screen and return the texts it wrote.

    Args:
        scene: The screen to draw.

    Returns:
        The texts, in the order they were written.
    """
    renderer = RecordingRenderer()
    scene.draw(renderer)
    return renderer.texts


def name_line(scene: NameEntryScene) -> str:
    """Give the line that shows the name being typed.

    Args:
        scene: The screen to draw.

    Returns:
        The third text of the screen, such as ``"ABE_"``.
    """
    return texts(scene)[2]


def test_the_screen_shows_the_help_the_score_and_a_cursor() -> None:
    """The keys at the bottom; score and an empty name in a box.

    The title is not a text: it is an image with the art of the screen.
    """
    scene, _, _ = make_entry()
    assert texts(scene) == [HELP, "SCORE 1230", "_"]


def test_a_title_without_art_is_written_in_the_box() -> None:
    """Any other title keeps the plain look: the box has it as first line."""
    scene = NameEntryScene(FakeNavigator(), FakeFactory(), "THE END", 90)
    assert texts(scene) == [HELP, "THE END", "SCORE 90", "_"]


def test_letters_are_written_in_capitals_before_the_cursor() -> None:
    """Each letter key adds its capital letter at the end."""
    scene, _, _ = make_entry()
    type_keys(scene, "A", "B", "E")
    assert name_line(scene) == "ABE_"


def test_digits_and_the_space_are_written_too() -> None:
    """Letters, digits and spaces are the characters a name can have."""
    scene, _, _ = make_entry()
    type_keys(scene, "B", "N7", "SPACE", "X")
    assert name_line(scene) == "B7 X_"


def test_w_a_s_d_are_letters_on_this_screen() -> None:
    """They move Pac-Man in a game, but here they are just letters."""
    scene, _, _ = make_entry()
    type_keys(scene, "W", "A", "S", "D")
    assert name_line(scene) == "WASD_"


def test_the_arrows_write_nothing() -> None:
    """Keys that are not characters do not change the name."""
    scene, _, _ = make_entry()
    type_keys(scene, "A", "UP", "DOWN", "LEFT", "RIGHT")
    assert name_line(scene) == "A_"


def test_a_name_has_at_most_ten_characters() -> None:
    """Keys after the tenth character are ignored."""
    scene, _, _ = make_entry()
    type_keys(scene, *"ABCDEFGHIJKL")
    assert name_line(scene) == "ABCDEFGHIJ_"


def test_backspace_deletes_the_last_character() -> None:
    """One press, one character less."""
    scene, _, _ = make_entry()
    type_keys(scene, "A", "B", "BACKSPACE")
    assert name_line(scene) == "A_"


def test_backspace_on_an_empty_name_does_nothing() -> None:
    """There is nothing to delete, and nothing breaks."""
    scene, _, _ = make_entry()
    type_keys(scene, "BACKSPACE")
    assert name_line(scene) == "_"


def test_enter_with_a_valid_name_saves_it_and_shows_the_highscores() -> None:
    """The name and the score go to the factory, which gives the list."""
    scene, navigator, factory = make_entry()
    type_keys(scene, "A", "B", "ENTER")
    assert factory.saved == [("AB", 1230)]
    assert [target.name for target in navigator.targets] == ["highscores"]


def test_spaces_at_the_end_of_the_name_are_not_saved() -> None:
    """They cannot be seen, so "AB  " is saved as "AB"."""
    scene, _, factory = make_entry()
    type_keys(scene, "A", "B", "SPACE", "SPACE", "ENTER")
    assert factory.saved == [("AB", 1230)]


@pytest.mark.parametrize("typed", [[], ["SPACE", "SPACE"]])
def test_enter_without_a_valid_name_shows_an_error(typed: list[str]) -> None:
    """An empty name or only spaces stay here, and the screen says why."""
    scene, navigator, factory = make_entry()
    type_keys(scene, *typed, "ENTER")
    assert navigator.targets == []
    assert factory.saved == []
    assert texts(scene)[-1] == ERROR


def test_typing_again_clears_the_error() -> None:
    """Once the player reacts, the message goes away."""
    scene, _, _ = make_entry()
    type_keys(scene, "ENTER", "A")
    assert ERROR not in texts(scene)


def test_escape_leaves_for_the_menu_without_saving() -> None:
    """The player can skip the name."""
    scene, navigator, factory = make_entry()
    type_keys(scene, "A", "ESCAPE")
    assert [target.name for target in navigator.targets] == ["menu"]
    assert factory.saved == []


class PlacedRenderer(RecordingRenderer):
    """Remembers where each text was written."""

    def __init__(self) -> None:
        """Start with no texts."""
        super().__init__()
        self.placed: dict[str, tuple[int, int]] = {}

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Record the text and its place."""
        super().draw_text(text, x, y, color)
        self.placed[text] = (x, y)


def test_the_help_is_at_the_bottom_left() -> None:
    """The keys go under everything else, on the left margin (#70)."""
    scene, _, _ = make_entry()
    renderer = PlacedRenderer()
    scene.draw(renderer)
    x, y = renderer.placed.pop(HELP)
    assert x == MARGIN
    assert y >= WINDOW_HEIGHT - MARGIN - LINE_HEIGHT
    assert all(y > other_y for _, other_y in renderer.placed.values())
