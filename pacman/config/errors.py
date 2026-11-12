"""Errors raised by the config layer."""

from pacman.shared.errors import PacmanError


class ConfigError(PacmanError):
    """The configuration file could not be read or understood."""
