"""Errors raised by the highscore layer."""

from pacman.shared.errors import PacmanError


class HighscoreError(PacmanError):
    """The highscore file could not be read or written."""
