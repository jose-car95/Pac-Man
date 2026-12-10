"""Tests for the text of the highscores screen."""

from pacman.highscore.ranking import MAX_SCORES, Score
from pacman.ui.views.highscores import highscore_lines
from pacman.ui.views.text import LINE_HEIGHT


def test_an_empty_table_says_there_are_no_highscores() -> None:
    """Before the first saved game there is nothing to list."""
    assert highscore_lines([]) == ["NO HIGHSCORES YET"]


def test_each_score_shows_its_place_name_and_points() -> None:
    """One line per score, best first; the title is in the image."""
    scores = [Score("ANA", 300), Score("ABEL", 200)]
    assert highscore_lines(scores) == [
        " 1. ANA  300",
        " 2. ABEL  200",
    ]


def test_a_full_table_fits_in_the_window() -> None:
    """Ten scores fit in the frame of the screen, 470 pixels tall."""
    scores = [Score(f"P{place}", 100 - place) for place in range(MAX_SCORES)]
    lines = highscore_lines(scores)
    assert len(lines) == MAX_SCORES
    assert lines[-1] == "10. P9  91"
    assert len(lines) * LINE_HEIGHT <= 470
