"""The text of the highscores screen: the top 10, best first."""

from collections.abc import Sequence

from pacman.highscore.ranking import Score


def highscore_lines(scores: Sequence[Score]) -> list[str]:
    """Write one line per score, with its place, name and points.

    Args:
        scores: The table, best first.

    Returns:
        A title and one line per score, or a single line that says there
        are no scores yet.
    """
    if not scores:
        return ["NO HIGHSCORES YET"]
    lines = ["HIGHSCORES"]
    for place, score in enumerate(scores, start=1):
        lines.append(f"{place:>2}. {score.name}  {score.points}")
    return lines
