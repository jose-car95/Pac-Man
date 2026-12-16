"""Tests that simple fakes satisfy the contracts between layers.

There is little logic to run here. The real check is mypy: assigning a
fake to a variable typed with the Protocol fails if the contract is not
met.
"""

import dataclasses
from pathlib import Path
from typing import Callable

import pytest

from pacman.game.contracts import (
    Cheat,
    GameSession,
    GameSnapshot,
    GhostState,
    GhostView,
)
from pacman.game.events import (
    GameEvent,
    GameOver,
    LifeLost,
    PacgumEaten,
)
from pacman.maze.contracts import Board, MazeProvider
from pacman.shared.types import Direction, Point, Position
from pacman.ui.backend.renderer import Color, Image, Key, Renderer


class FakeBoard:
    """A 3x3 board with no walls."""

    rows = 3
    cols = 3
    start_cell = Position(1, 1)

    def can_move(self, position: Position, direction: Direction) -> bool:
        """Allow every step that stays inside the grid."""
        target = position.moved(direction)
        return 0 <= target.row < self.rows and 0 <= target.col < self.cols

    def walkable_cells(self) -> frozenset[Position]:
        """Return all nine cells."""
        return frozenset(
            Position(row, col)
            for row in range(self.rows)
            for col in range(self.cols)
        )

    def corners(self) -> tuple[Position, Position, Position, Position]:
        """Return the four corners."""
        return (
            Position(0, 0),
            Position(0, 2),
            Position(2, 0),
            Position(2, 2),
        )


class FakeMazeProvider:
    """A provider that always returns the same board."""

    def generate(self, rows: int, cols: int, seed: int) -> Board:
        """Return a fake board, ignoring the arguments."""
        return FakeBoard()


class FakeGameSession:
    """A session that reports one event and a fixed snapshot."""

    def update(
        self, dt: float, action: Direction | None
    ) -> list[GameEvent]:
        """Report that a life was lost."""
        return [LifeLost(lives_left=2)]

    def pause(self) -> None:
        """Do nothing."""

    def resume(self) -> None:
        """Do nothing."""

    def use_cheat(self, cheat: Cheat) -> None:
        """Do nothing."""

    def snapshot(self) -> GameSnapshot:
        """Return a snapshot of an almost empty game."""
        return GameSnapshot(
            board=FakeBoard(),
            player=Position(1, 1),
            player_direction=Direction.RIGHT,
            player_progress=0.25,
            player_point=Point(1.0, 1.25),
            ghosts=(
                GhostView(Point(0.0, 0.0), GhostState.CHASING, Direction.UP),
            ),
            pacgums=frozenset({Position(0, 1)}),
            super_pacgums=frozenset(),
            score=0,
            lives=3,
            level=1,
            time_left=90.0,
            paused=False,
        )


class FakeRenderer:
    """A renderer that draws nothing."""

    def open_window(self, width: int, height: int, title: str) -> None:
        """Do nothing."""

    def close_window(self) -> None:
        """Do nothing."""

    def clear(self) -> None:
        """Do nothing."""

    def load_image(self, path: Path) -> Image:
        """Return an empty image."""
        return Image(object())

    def draw_image(self, image: Image, x: int, y: int) -> None:
        """Do nothing."""

    def draw_text(self, text: str, x: int, y: int, color: Color) -> None:
        """Do nothing."""

    def present(self) -> None:
        """Do nothing."""

    def on_key_down(self, callback: Callable[[Key], None]) -> None:
        """Do nothing."""

    def on_key_up(self, callback: Callable[[Key], None]) -> None:
        """Do nothing."""

    def on_quit(self, callback: Callable[[], None]) -> None:
        """Do nothing."""

    def on_frame(self, callback: Callable[[float], None]) -> None:
        """Do nothing."""

    def run(self) -> None:
        """Do nothing."""

    def stop(self) -> None:
        """Do nothing."""


def test_fake_board_satisfies_the_board_contract() -> None:
    """A board built by the provider answers the questions of the contract."""
    provider: MazeProvider = FakeMazeProvider()
    board: Board = provider.generate(rows=3, cols=3, seed=1)
    assert board.can_move(board.start_cell, Direction.UP)
    assert not board.can_move(Position(0, 0), Direction.UP)
    assert len(board.walkable_cells()) == 9
    assert board.corners()[3] == Position(2, 2)


def test_fake_session_reports_events_and_a_snapshot() -> None:
    """A session returns events from update and a snapshot to draw."""
    session: GameSession = FakeGameSession()
    assert session.update(0.016, Direction.LEFT) == [LifeLost(2)]
    assert session.snapshot().lives == 3


def test_fake_session_can_be_paused_and_resumed() -> None:
    """The contract has the calls the UI needs for the pause screen."""
    session: GameSession = FakeGameSession()
    session.pause()
    session.resume()
    snapshot = session.snapshot()
    assert snapshot.player_direction is Direction.RIGHT
    assert snapshot.player_progress == 0.25
    assert not snapshot.paused


def test_fake_renderer_satisfies_the_renderer_contract() -> None:
    """A renderer can be used through the Renderer interface."""
    renderer: Renderer = FakeRenderer()
    renderer.open_window(100, 100, "Pac-Man")
    image = renderer.load_image(Path("sprite.png"))
    renderer.draw_image(image, 0, 0)
    renderer.close_window()


def test_events_with_the_same_data_are_equal() -> None:
    """Two events of the same type and data compare as equal."""
    assert PacgumEaten(Position(1, 2)) == PacgumEaten(Position(1, 2))
    assert PacgumEaten(Position(1, 2)) != PacgumEaten(Position(1, 3))


def test_events_are_immutable() -> None:
    """Changing a field of an event raises an error."""
    event = LifeLost(lives_left=2)
    with pytest.raises(dataclasses.FrozenInstanceError):
        event.lives_left = 5  # type: ignore[misc]


def test_events_without_data_are_equal() -> None:
    """Events that carry no data are still comparable."""
    assert GameOver() == GameOver()
