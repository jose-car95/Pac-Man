"""Errors raised by the maze layer."""

from pacman.shared.errors import PacmanError


class MazeProviderError(PacmanError):
    """The external maze generator failed or returned an invalid maze."""
