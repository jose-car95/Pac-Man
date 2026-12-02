"""Tests for the text of the instructions screen."""

from dataclasses import replace

from pacman.config.models import DEFAULT_LEVELS, GameConfig
from pacman.ui.layout import WINDOW_HEIGHT
from pacman.ui.views.instructions import instruction_lines
from pacman.ui.views.text import LINE_HEIGHT, MARGIN

DEFAULT_TEXT = [
    "INSTRUCTIONS",
    "CONTROLS",
    "ARROWS or WASD: move Pac-Man",
    "ESC: pause / resume the game",
    "Menus: UP/DOWN or W/S select, ENTER chooses",
    "RULES",
    "Eat every pacgum to clear the level (10 levels).",
    "Pacgum: 10 points. Super-pacgum: 50 points.",
    "A super-pacgum makes the ghosts edible for 8 s.",
    "Edible ghost: 200 points.",
    "A ghost catches you: you lose a life (3 lives).",
    "Time runs out (240 s): you lose a life and the level restarts.",
    "The game ends when you win the last level or lose every life.",
]
"""The screen with the default settings."""


def test_the_default_settings_give_the_controls_and_the_rules() -> None:
    """Title, controls and rules, in this order."""
    assert instruction_lines(GameConfig()) == DEFAULT_TEXT


def test_the_numbers_come_from_the_settings() -> None:
    """Change the settings and the screen tells the new numbers."""
    config = replace(
        GameConfig(),
        lives=5,
        points_per_pacgum=1,
        points_per_super_pacgum=2,
        points_per_ghost=500,
        frightened_time=3,
        level_max_time=60,
        levels=DEFAULT_LEVELS[:2],
    )
    lines = instruction_lines(config)
    assert "Eat every pacgum to clear the level (2 levels)." in lines
    assert "Pacgum: 1 points. Super-pacgum: 2 points." in lines
    assert "A super-pacgum makes the ghosts edible for 3 s." in lines
    assert "Edible ghost: 500 points." in lines
    assert "A ghost catches you: you lose a life (5 lives)." in lines
    assert (
        "Time runs out (60 s): you lose a life and the level restarts."
        in lines
    )


def test_the_text_and_its_help_line_fit_in_the_window() -> None:
    """The screen adds "ENTER: continue" under the text; all of it fits."""
    shown = len(instruction_lines(GameConfig())) + 1
    assert MARGIN + shown * LINE_HEIGHT <= WINDOW_HEIGHT
