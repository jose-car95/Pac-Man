"""Tests for saving and loading the top 10 in a JSON file."""

import json
import logging
from pathlib import Path

import pytest

from pacman.highscore.ranking import Score
from pacman.highscore.store import load_scores, save_scores


def warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    """Give the warnings logged so far.

    Args:
        caplog: The log records of the test.

    Returns:
        The messages logged at WARNING level or above.
    """
    return [
        record.getMessage()
        for record in caplog.records
        if record.levelno >= logging.WARNING
    ]


def write(path: Path, rows: object) -> Path:
    """Write some JSON to a file, as if someone had edited it by hand.

    Args:
        path: Where to write it.
        rows: The value to write as JSON.

    Returns:
        The same path.
    """
    path.write_text(json.dumps(rows), encoding="utf-8")
    return path


def test_saved_scores_load_back_the_same(tmp_path: Path) -> None:
    """What is saved is what comes back, in the same order."""
    path = tmp_path / "highscores.json"
    scores = [Score("ANA", 300), Score("ABEL", 200)]
    save_scores(path, scores)
    assert load_scores(path) == scores


def test_the_file_is_a_list_of_names_and_points(tmp_path: Path) -> None:
    """The file can be read and checked by hand."""
    path = tmp_path / "highscores.json"
    save_scores(path, [Score("ANA", 300)])
    content = json.loads(path.read_text(encoding="utf-8"))
    assert content == [{"name": "ANA", "points": 300}]


def test_a_missing_file_is_an_empty_table_without_warnings(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """The first game ever has no file yet: that is not a problem."""
    assert load_scores(tmp_path / "highscores.json") == []
    assert warnings(caplog) == []


@pytest.mark.parametrize(
    "content",
    [
        b"this is not json",
        b'{"name": "ANA", "points": 300}',
        b"\xff\xfe not utf-8",
        b"",
    ],
)
def test_a_broken_file_is_an_empty_table_and_a_warning(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, content: bytes
) -> None:
    """Not JSON, not a list, not UTF-8 or empty: start empty and say so."""
    path = tmp_path / "highscores.json"
    path.write_bytes(content)
    assert load_scores(path) == []
    assert any("highscores.json" in message for message in warnings(caplog))


def test_a_file_that_cannot_be_read_is_an_empty_table_and_a_warning(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A folder with the name of the file cannot be read as a file."""
    path = tmp_path / "highscores.json"
    path.mkdir()
    assert load_scores(path) == []
    assert any("highscores.json" in message for message in warnings(caplog))


@pytest.mark.parametrize(
    "row",
    [
        "ANA 300",
        {"name": "ANA"},
        {"points": 300},
        {"name": 300, "points": 300},
        {"name": "Abel!", "points": 300},
        {"name": "", "points": 300},
        {"name": "ANA", "points": -1},
        {"name": "ANA", "points": 1.5},
        {"name": "ANA", "points": "300"},
        {"name": "ANA", "points": True},
    ],
)
def test_a_bad_row_is_left_out_and_the_rest_is_kept(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, row: object
) -> None:
    """One wrong row does not lose the whole table."""
    path = write(
        tmp_path / "highscores.json",
        [{"name": "LUIS", "points": 100}, row],
    )
    assert load_scores(path) == [Score("LUIS", 100)]
    assert len(warnings(caplog)) == 1


def test_a_long_or_unsorted_file_gives_the_top_10_in_order(
    tmp_path: Path,
) -> None:
    """A file edited by hand still gives a correct table."""
    rows = [{"name": f"P{points}", "points": points} for points in range(12)]
    rows.append({"name": "TIE", "points": 11})
    path = write(tmp_path / "highscores.json", rows)
    expected = [Score("P11", 11), Score("TIE", 11)] + [
        Score(f"P{points}", points) for points in range(10, 2, -1)
    ]
    assert load_scores(path) == expected


def test_a_save_that_fails_only_logs_a_warning(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A folder that does not exist: no exception, the game goes on."""
    path = tmp_path / "missing" / "highscores.json"
    save_scores(path, [Score("ANA", 300)])
    assert not path.exists()
    assert any("highscores.json" in message for message in warnings(caplog))


CONFIG_TEXT = '# Pac-Man configuration.\n{\n    "lives": 3\n}\n'
"""A config file, with a comment: not JSON and not a highscore table."""


@pytest.mark.parametrize(
    "content", [CONFIG_TEXT, '{"lives": 3}', "print('hello')\n"]
)
def test_a_save_never_overwrites_a_file_that_is_not_a_table(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, content: str
) -> None:
    """Pointing the highscores at the config keeps the config as it was."""
    path = tmp_path / "config.json"
    path.write_text(content, encoding="utf-8")
    save_scores(path, [Score("ANA", 300)])
    assert path.read_text(encoding="utf-8") == content
    assert any("config.json" in message for message in warnings(caplog))


def test_a_save_replaces_an_older_table(tmp_path: Path) -> None:
    """A file that is a list of scores is ours, so it is written again."""
    path = write(tmp_path / "highscores.json", [{"name": "BOB", "points": 9}])
    save_scores(path, [Score("ANA", 300)])
    assert load_scores(path) == [Score("ANA", 300)]
