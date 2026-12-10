"""Draws the maze and everything in it, from a snapshot of the game."""

from collections.abc import Iterable

from pacman.game.contracts import GameSnapshot
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Position
from pacman.ui.backend.renderer import Renderer
from pacman.ui.layout import cell_to_pixels, maze_origin
from pacman.ui.views.sprite_names import ghost_name, player_name, wall_name
from pacman.ui.views.sprites import SpriteSheet

START_FACING = Direction.LEFT
"""Where the player looks before the first move."""


class GameView:
    """Draws the maze with its shadow, the pacgums, the player and the ghosts.

    It only reads the snapshot and never changes the game. It remembers two
    things that help to draw: where the player looked last, and the wall
    tiles of the current maze.
    """

    def __init__(self, sprites: SpriteSheet) -> None:
        """Create a view that has not drawn anything yet.

        Args:
            sprites: Where the images come from.
        """
        self._sprites = sprites
        self._facing = START_FACING
        self._board: Board | None = None
        self._walls: list[tuple[Position, str]] = []

    def draw(self, renderer: Renderer, snapshot: GameSnapshot) -> None:
        """Draw the maze, centred, with everything on it.

        Each thing is drawn over the ones before it: the shadow of the maze,
        the walls, then the pacgums, the player and, on top, the ghosts.

        Args:
            renderer: The renderer to draw with.
            snapshot: The state of the game.

        Raises:
            FileNotFoundError: If the file of a sprite does not exist.
        """
        origin = maze_origin(snapshot.board)
        self._draw_shadow(renderer, origin, snapshot.board)
        for cell, name in self._wall_tiles(snapshot.board):
            self._draw_at(renderer, origin, name, cell.row, cell.col)
        self._draw_cells(renderer, origin, "pacgum", snapshot.pacgums)
        self._draw_cells(
            renderer, origin, "super_pacgum", snapshot.super_pacgums
        )
        self._draw_player(renderer, origin, snapshot)
        for index, ghost in enumerate(snapshot.ghosts):
            self._draw_at(
                renderer,
                origin,
                ghost_name(index, ghost),
                ghost.point.row,
                ghost.point.col
            )

    def _draw_shadow(
        self, renderer: Renderer, origin: tuple[int, int], board: Board
    ) -> None:
        """Draw the shadow along the right and bottom sides of the maze.

        It is made of pieces of one cell, just outside the maze, so it fits
        a maze of any size. The first piece of each side fades in.

        Args:
            renderer: The renderer to draw with.
            origin: The pixel of the top left corner of the maze.
            board: The maze that casts the shadow.
        """
        right, bottom = board.cols, board.rows
        self._draw_at(renderer, origin, "shadow_right_top", 0, right)
        for row in range(1, board.rows):
            self._draw_at(renderer, origin, "shadow_right", row, right)
        self._draw_at(renderer, origin, "shadow_bottom_left", bottom, 0)
        for col in range(1, board.cols):
            self._draw_at(renderer, origin, "shadow_bottom", bottom, col)
        self._draw_at(renderer, origin, "shadow_corner", bottom, right)

    def _wall_tiles(self, board: Board) -> list[tuple[Position, str]]:
        """Return the wall tile of every cell, found once for each maze.

        The walls do not change during a level, so they are not asked to
        the board again on every frame.

        Args:
            board: The maze to draw.

        Returns:
            Each cell of the grid with the name of its tile.
        """
        if board is not self._board:
            cells = [
                Position(row, col)
                for row in range(board.rows)
                for col in range(board.cols)
            ]
            self._walls = [(cell, wall_name(board, cell)) for cell in cells]
            self._board = board
        return self._walls

    def _draw_cells(
        self,
        renderer: Renderer,
        origin: tuple[int, int],
        name: str,
        cells: Iterable[Position]
    ) -> None:
        """Draw the same sprite on several cells.

        Args:
            renderer: The renderer to draw with.
            origin: The pixel of the top left corner of the maze.
            name: Name of the sprite.
            cells: Where to draw it.
        """
        for cell in cells:
            self._draw_at(renderer, origin, name, cell.row, cell.col)

    def _draw_player(
        self,
        renderer: Renderer,
        origin: tuple[int, int],
        snapshot: GameSnapshot
    ) -> None:
        """Draw the player between its cell and the next one.

        A stopped player has no direction, and keeps looking where it
        looked last.

        Args:
            renderer: The renderer to draw with.
            origin: The pixel of the top left corner of the maze.
            snapshot: The state of the game.
        """
        row: float = snapshot.player.row
        col: float = snapshot.player.col
        if snapshot.player_direction is not None:
            self._facing = snapshot.player_direction
            row_step, col_step = snapshot.player_direction.value
            row += row_step * snapshot.player_progress
            col += col_step * snapshot.player_progress
        name = player_name(self._facing, snapshot.player_progress)
        self._draw_at(renderer, origin, name, row, col)

    def _draw_at(
        self,
        renderer: Renderer,
        origin: tuple[int, int],
        name: str,
        row: float,
        col: float
    ) -> None:
        """Draw one sprite on a place of the maze.

        Args:
            renderer: The renderer to draw with.
            origin: The pixel of the top left corner of the maze.
            name: Name of the sprite.
            row: Row of the place, maybe between two cells.
            col: Column of the place, maybe between two cells.
        """
        x, y = cell_to_pixels(origin, row, col)
        renderer.draw_image(self._sprites.image(renderer, name), x, y)
