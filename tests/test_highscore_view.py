"""Tests for the text of the highscores screen."""

from pacman.highscore.ranking import MAX_SCORES, Score
from pacman.ui.layout import WINDOW_HEIGHT
from pacman.ui.views.highscores import highscore_lines
from pacman.ui.views.text import LINE_HEIGHT, MARGIN


def test_an_empty_table_says_there_are_no_highscores() -> None:
    """Before the first saved game there is nothing to list."""
    assert highscore_lines([]) == ["NO HIGHSCORES YET"]


def test_each_score_shows_its_place_name_and_points() -> None:
    """A title, then one line per score, best first."""
    scores = [Score("ANA", 300), Score("ABEL", 200)]
    assert highscore_lines(scores) == [
        "HIGHSCORES",
        " 1. ANA  300",
        " 2. ABEL  200",
    ]


def test_a_full_table_fits_in_the_window() -> None:
    """Ten scores, the title and the help line of the screen fit."""
    scores = [Score(f"P{place}", 100 - place) for place in range(MAX_SCORES)]
    lines = highscore_lines(scores)
    assert len(lines) == MAX_SCORES + 1
    assert lines[-1] == "10. P9  91"
    assert MARGIN + (len(lines) + 1) * LINE_HEIGHT <= WINDOW_HEIGHT
