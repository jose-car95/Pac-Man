"""The rules of the top 10: which scores are kept, in which order, and names.

These are pure functions: they read no file and change no list they are
given, so they can be tested on their own. Saving and loading the table is
done somewhere else.
"""

import string
from collections.abc import Sequence
from dataclasses import dataclass

MAX_SCORES = 10
"""How many scores the table keeps."""

MAX_NAME_LENGTH = 10
"""The longest name a player can give, in characters."""

NAME_CHARACTERS = frozenset(string.ascii_letters + string.digits + " ")
"""The characters a name can have: ASCII letters, digits and spaces."""


@dataclass(frozen=True)
class Score:
    """One row of the table: who played and how many points they made.

    Attributes:
        name: The name the player gave.
        points: The final score of the game.
    """

    name: str
    points: int


def score_points(score: Score) -> int:
    """Give the points of a score, to sort the table by them.

    Args:
        score: A row of the table.

    Returns:
        Its points.
    """
    return score.points


def add_score(scores: Sequence[Score], new: Score) -> list[Score]:
    """Put a new score in its place and keep only the best ones.

    The table goes from the best score to the worst. On a tie, the score
    that was already there stays above the new one: the sort is stable and
    the new score is added last.

    Args:
        scores: The current table, best first. It is not changed.
        new: The score of the game that just ended.

    Returns:
        A new table, best first, with at most ``MAX_SCORES`` scores.
    """
    table = sorted([*scores, new], key=score_points, reverse=True)
    return table[:MAX_SCORES]


def qualifies(scores: Sequence[Score], points: int) -> bool:
    """Tell if a score would get into the table.

    Args:
        scores: The current table, best first.
        points: The final score of a game.

    Returns:
        True if ``add_score`` would keep it: there is room left, or it
        beats the worst score. A tie with the worst one is not enough.
    """
    if len(scores) < MAX_SCORES:
        return True
    return points > scores[-1].points


def is_valid_name(name: str) -> bool:
    """Check a player name against the rules of the subject.

    Args:
        name: The name the player typed.

    Returns:
        True if it has 1 to ``MAX_NAME_LENGTH`` characters, at least one
        of them is not a space, and all of them are ASCII letters, digits
        or spaces.
    """
    if not 1 <= len(name) <= MAX_NAME_LENGTH:
        return False
    if not name.strip():
        return False
    return all(character in NAME_CHARACTERS for character in name)
