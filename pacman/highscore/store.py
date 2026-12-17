"""Save and load the top 10 in a JSON file.

A missing or broken file gives an empty table and never an exception: the
game always starts. A save only writes over a file that is a highscore
table, so a highscore name that points to another file, such as the
config, never destroys it.
"""

import json
import logging
from collections.abc import Sequence
from pathlib import Path

from pacman.highscore.ranking import Score, add_score, is_valid_name

logger = logging.getLogger(__name__)
"""Where this module reports the files and rows it cannot use."""


def _read_row(row: object) -> Score | None:
    """Turn one row of the file into a score.

    Args:
        row: One item of the list in the file, of any type.

    Returns:
        The score, or None if the row is not an object with a valid name
        and a non-negative whole number of points.
    """
    if not isinstance(row, dict):
        return None
    name = row.get("name")
    points = row.get("points")
    if not isinstance(name, str) or not is_valid_name(name):
        return None
    if not isinstance(points, int) or isinstance(points, bool):
        return None
    if points < 0:
        return None
    return Score(name, points)


def load_scores(path: Path) -> list[Score]:
    """Read the top 10 from its file.

    A missing file is normal before the first game, so it gives an empty
    table without a warning. A file that cannot be read, is not JSON or is
    not a list gives an empty table and a warning. A wrong row is left out
    with a warning, and the rest is kept.

    Args:
        path: Location of the highscore file.

    Returns:
        The table, best first, with at most 10 scores.
    """
    try:
        with path.open(encoding="utf-8") as file:
            rows = json.load(file)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        logger.warning("Cannot read highscore file %s: %s", path, error)
        return []

    if not isinstance(rows, list):
        logger.warning("Highscore file %s is not a list of scores", path)
        return []

    scores: list[Score] = []
    for row in rows:
        score = _read_row(row)
        if score is None:
            logger.warning("Bad row left out of %s: %r", path, row)
            continue
        scores = add_score(scores, score)
    return scores


def _is_table(path: Path) -> bool:
    """Tell whether an existing file holds a highscore table.

    Args:
        path: Location of a file that exists.

    Returns:
        True if the file is a JSON list. False if it cannot be read, is not
        JSON or holds something else.
    """
    try:
        with path.open(encoding="utf-8") as file:
            content = json.load(file)
    except (OSError, ValueError):
        return False
    return isinstance(content, list)


def save_scores(path: Path, scores: Sequence[Score]) -> None:
    """Write the top 10 to its file, replacing what was there.

    A file that exists and is not a highscore table is left as it is. In
    that case, or if the file cannot be written, a warning is logged and
    the game goes on: losing the table must not stop the game.

    Args:
        path: Location of the highscore file.
        scores: The table to save, best first.
    """
    if path.exists() and not _is_table(path):
        logger.warning(
            "%s is not a highscore file: it is not overwritten", path
        )
        return
    rows = [{"name": score.name, "points": score.points} for score in scores]
    try:
        with path.open("w", encoding="utf-8") as file:
            json.dump(rows, file, indent=2)
    except OSError as error:
        logger.warning("Cannot save highscore file %s: %s", path, error)
