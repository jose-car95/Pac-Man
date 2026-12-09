"""Movement of an entity from cell to cell along the corridors of a maze."""

from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Point, Position

OPPOSITE = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT
}
"""The direction that goes back the way an entity came."""


class GridMover:
    """Moves along a maze at a fixed speed, one cell after another.

    The entity is always on a cell or on its way to the next one. While it
    is on its way, ``progress`` says how far it has gone: 0 is the centre of
    ``cell`` and 1 would be the centre of the next cell. The direction that
    was asked for is remembered until the entity can take it, so a turn
    asked a little too early still happens at the next opening. Asking for
    the opposite direction turns the entity back at once.


    Attributes:
        speed: Cells that the entity crosses in one second.
        through_walls: When True the walls are ignored: the entity can go
            from a cell to any walkable cell next to it. It still cannot
            leave the maze or enter the closed cells of the "42".
    """

    def __init__(self, board: Board, start: Position, speed: float) -> None:
        """Create the mover, stopped on its start cell.

        Args:
            board: The maze to move on.
            start: Cell where the entity starts.
            speed: Cells crossed in one second. It must be above 0.

        Raises:
            ValueError: If ``speed`` is not above 0 or ``start`` is not a
                cell that can be walked on.
        """
        if speed <= 0:
            raise ValueError("speed must be above 0")
        if start not in board.walkable_cells():
            raise ValueError(f"start {start} is not a walkable cell")
        self.speed = speed
        self.through_walls = False
        self._board = board
        self._cell = start
        self._direction: Direction | None = None
        self._progress = 0.0
        self._queued: Direction | None = None

    @property
    def cell(self) -> Position:
        """Cell the entity stands on or is leaving."""
        return self._cell

    @property
    def direction(self) -> Direction | None:
        """Direction of the current step, or None if it is stopped."""
        return self._direction

    @property
    def progress(self) -> float:
        """How far it is from ``cell`` to the next one, from 0 to below 1."""
        return self._progress

    @property
    def point(self) -> Point:
        """Exact place of the entity, between ``cell`` and the next one."""
        if self._direction is None:
            return Point(self._cell.row, self._cell.col)
        row_delta, col_delta = self._direction.value
        return Point(
            self._cell.row + row_delta * self._progress,
            self._cell.col + col_delta * self._progress
        )

    def place(self, cell: Position) -> None:
        """Put the entity on a cell, stopped and with no direction asked.

        Args:
            cell: The cell to stand on, for example the start cell after
                losing a life.

        Raises:
            ValueError: If ``cell`` is not a cell that can be walked on.
        """
        if cell not in self._board.walkable_cells():
            raise ValueError(f"{cell} is not a walkable cell")
        self._cell = cell
        self._direction = None
        self._progress = 0.0
        self._queued = None

    def update(self, dt: float, requested: Direction | None) -> list[Position]:
        """Move the entity for a period of time.

        Args:
            dt: Delta time, the seconds elapsed since the previous update.
            requested: Direction asked for, or None to keep the last one
                that was asked. It is remembered until it can be taken.

        Returns:
            The cells that the entity has reached during this update, in
            order. It is empty if it did not get to the centre of any cell.

        Raises:
            ValueError: If ``dt`` is negative.
        """
        if dt < 0:
            raise ValueError("dt cannot be negative")
        if requested is not None:
            self._queued = requested
        self._turn_back_if_asked()
        reached: list[Position] = []
        distance = dt * self.speed
        while True:
            if self._direction is None:
                self._decide(None)
                if self._direction is None:
                    break
            remaining = 1.0 - self._progress
            if distance < remaining:
                self._progress += distance
                break
            distance -= remaining
            heading = self._direction
            self._cell = self._cell.moved(heading)
            self._progress = 0.0
            reached.append(self._cell)
            self._decide(heading)
        return reached

    def _can_go(self, cell: Position, direction: Direction) -> bool:
        """Tell whether the entity can step from a cell in a direction.

        Args:
            cell: The cell to leave.
            direction: Where to go.

        Returns:
            True if the step is allowed. With ``through_walls`` the walls
            are ignored, but the next cell must still be a walkable one.
        """
        if self.through_walls:
            return cell.moved(direction) in self._board.walkable_cells()
        return self._board.can_move(cell, direction)

    def _decide(self, heading: Direction | None) -> None:
        """Choose where to go from the centre of a cell.

        The direction that was asked for goes first. If it is not possible,
        the entity goes on in the direction it had. If neither is possible,
        it stops.

        Args:
            heading: Direction the entity was moving in, or None if it was
                stopped.
        """
        queued = self._queued
        if queued is not None and self._can_go(self._cell, queued):
            self._direction = queued
            self._queued = None
        elif heading is not None and self._can_go(self._cell, heading):
            self._direction = heading
        else:
            self._direction = None

    def _turn_back_if_asked(self) -> None:
        """Turn around on the spot if the opposite direction was asked for.

        The entity keeps the place it is at: it starts from the cell it was
        heading to, and ``progress`` becomes what was left to do.
        """
        heading = self._direction
        if heading is None or self._queued != OPPOSITE[heading]:
            return
        if self._progress == 0.0:
            origin = self._cell
            progress = 0.0
        else:
            origin = self._cell.moved(heading)
            progress = 1.0 - self._progress
        if self._can_go(origin, self._queued):
            self._cell = origin
            self._direction = self._queued
            self._progress = progress
            self._queued = None
