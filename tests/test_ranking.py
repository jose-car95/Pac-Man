"""Tests for the rules of the top 10: order, size, ties and names."""

import pytest

from pacman.highscore.ranking import (
    MAX_SCORES,
    Score,
    add_score,
    is_valid_name,
    qualifies,
)


def full_table() -> list[Score]:
    """Build a full top 10, from 500 down to 50 points.

    Returns:
        Ten scores, best first; the worst one has 50 points.
    """
    return [Score(f"P{number}", 500 - number * 50) for number in range(10)]


def test_the_first_score_makes_a_table_of_one() -> None:
    """An empty table takes any score."""
    assert add_score([], Score("ABEL", 100)) == [Score("ABEL", 100)]


def test_a_score_goes_to_its_place_by_points() -> None:
    """The table is kept from the best score to the worst."""
    table = [Score("ANA", 300), Score("LUIS", 100)]
    assert add_score(table, Score("ABEL", 200)) == [
        Score("ANA", 300),
        Score("ABEL", 200),
        Score("LUIS", 100),
    ]


def test_the_table_given_is_not_changed() -> None:
    """A new list comes back; the old one stays as it was."""
    table = [Score("ANA", 300)]
    add_score(table, Score("ABEL", 200))
    assert table == [Score("ANA", 300)]


def test_a_score_below_a_full_table_does_not_enter() -> None:
    """With ten scores, one worse than all of them is left out."""
    table = full_table()
    assert add_score(table, Score("ABEL", 40)) == table


def test_a_better_score_pushes_the_worst_one_out() -> None:
    """The table never grows past ten: the worst score leaves."""
    result = add_score(full_table(), Score("ABEL", 60))
    assert len(result) == MAX_SCORES == 10
    assert Score("ABEL", 60) in result
    assert Score("P9", 50) not in result


def test_on_a_tie_the_older_score_stays_above() -> None:
    """Same points: who was there first keeps the higher place."""
    result = add_score([Score("ANA", 100)], Score("ABEL", 100))
    assert result == [Score("ANA", 100), Score("ABEL", 100)]


def test_a_tie_with_the_worst_of_a_full_table_does_not_enter() -> None:
    """It would be 11th, under the older score with the same points."""
    table = full_table()
    assert add_score(table, Score("ABEL", 50)) == table


def test_the_same_name_can_be_in_the_table_twice() -> None:
    """Each game is one row: a player can hold several places."""
    result = add_score([Score("ABEL", 300)], Score("ABEL", 200))
    assert result == [Score("ABEL", 300), Score("ABEL", 200)]


@pytest.mark.parametrize(
    ("table", "points", "expected"),
    [
        ([], 0, True),
        (full_table(), 40, False),
        (full_table(), 50, False),
        (full_table(), 60, True),
    ],
)
def test_qualifies_tells_if_a_score_would_enter(
    table: list[Score], points: int, expected: bool
) -> None:
    """The answer matches what ``add_score`` would do with those points."""
    new = Score("NEW", points)
    assert qualifies(table, points) is expected
    assert (new in add_score(table, new)) is expected


@pytest.mark.parametrize(
    "name", ["ABEL", "Abel 98", "a", "ABCDEFGHIJ", "0123456789", " Abel "]
)
def test_valid_names(name: str) -> None:
    """Letters, digits and spaces, from 1 to 10 characters."""
    assert is_valid_name(name)


@pytest.mark.parametrize(
    "name",
    [
        "",
        "   ",
        "ABCDEFGHIJK",
        "Abel!",
        "abel_98",
        "Ábel",
        "ñu",
        "١٢٣",
        "tab\there",
    ],
)
def test_invalid_names(name: str) -> None:
    """Empty, only spaces, too long, or a character that is not allowed."""
    assert not is_valid_name(name)
