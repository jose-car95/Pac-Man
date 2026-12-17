"""Contracts of the scenes: what a screen is and what it can ask for.

A scene never switches the screen by itself. It asks the navigator, and it
gets the screens it needs from the factory at the moment it needs them.
"""

from typing import Protocol

from pacman.ui.backend.renderer import Key, Renderer
from pacman.ui.views.panels import Panel


class Scene(Protocol):
    """One screen of the game."""

    def update(self, dt: float) -> None:
        """Advance the screen by a fixed step.

        Args:
            dt: Seconds of game time in this step.
        """
        ...

    def handle_key(self, key: Key) -> None:
        """React to a key that was pressed.

        Args:
            key: The key that was pressed.
        """
        ...

    def draw(self, renderer: Renderer) -> None:
        """Draw the screen on the renderer.

        Args:
            renderer: The renderer to draw with.
        """
        ...


class Navigator(Protocol):
    """What a scene can ask the state machine to do."""

    def go_to(self, scene: Scene) -> None:
        """Show ``scene`` from the next step of the loop on.

        Args:
            scene: The screen to show next.
        """
        ...

    def quit(self) -> None:
        """Close the game."""
        ...


class SceneFactory(Protocol):
    """Builds the screens, so that a scene can open another one."""

    def menu(self) -> Scene:
        """Return a new main menu.

        Returns:
            The menu screen.
        """
        ...

    def new_game(self) -> Scene:
        """Return the playing screen of a new game.

        Returns:
            A playing screen with a session that starts on level 1.
        """
        ...

    def finished(self, screen: Panel, score: int, cheated: bool) -> Scene:
        """Return the screen shown when a game ends.

        Args:
            screen: The image of the end, ``GAME_OVER_SCREEN`` or
                ``VICTORY_SCREEN``.
            score: The final points of the game.
            cheated: True if the game used any cheat.

        Returns:
            The end screen: it asks for a name, or says that a game with
            cheats is not saved.
        """
        ...

    def highscores(self) -> Scene:
        """Return the screen that lists the best scores.

        Returns:
            The highscores screen.
        """
        ...

    def save_score(self, name: str, points: int) -> Scene:
        """Add a score to the best scores, save them and return their list.

        Args:
            name: The valid name the player typed.
            points: The final points of the game.

        Returns:
            The highscores screen, with the new table.
        """
        ...

    def instructions(self) -> Scene:
        """Return the screen that explains the controls and the rules.

        Returns:
            The instructions screen.
        """
        ...
