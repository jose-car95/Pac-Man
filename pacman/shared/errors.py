"""Base exception shared by every layer of the game."""


class PacmanError(Exception):
    """Base class for every error raised on purpose by this project.

    The entrypoint catches this single class to print a clear message
    instead of a traceback.
    """
