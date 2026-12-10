"""Which sprite to draw for each thing. Nothing here draws.

The names are the files of ``assets/sprites`` without ``.png``.
"""

from pacman.game.contracts import GhostState, GhostView
from pacman.maze.board import CLOSED, WALL_OF_DIRECTION
from pacman.maze.contracts import Board
from pacman.shared.types import Direction, Position

MOUTH_FRAMES = (0, 1, 2, 1)
"""Mouth of the player along one step: closed, half, open and half."""

GHOST_COLORS = ("red", "pink", "orange", "cyan")
"""Color of each ghost, in the order of the corners."""


def wall_name(board: Board, cell: Position) -> str:
    """Name the wall tile of a cell.

    A side has a wall when it is not possible to step out of the cell that
    way. A cell that cannot be walked on is closed on every side.

    Args:
        board: The maze.
        cell: The cell to draw.

    Returns:
        A name from ``wall_00`` to ``wall_15``.
    """
    if cell not in board.walkable_cells():
        return f"wall_{int(CLOSED):02d}"
    walls = sum(
        wall
        for direction, wall in WALL_OF_DIRECTION.items()
        if not board.can_move(cell, direction)
    )
    return f"wall_{walls:02d}"


def player_name(facing: Direction, progress: float) -> str:
    """Name the sprite of the player.

    The mouth opens and closes once along each step, so it only moves
    while the player moves.

    Args:
        facing: Where the player looks.
        progress: How far the player is towards the next cell, from 0 to
            below 1.

    Returns:
        A name such as ``player_left_2``.
    """
    frame = MOUTH_FRAMES[int(progress * len(MOUTH_FRAMES))]
    return f"player_{facing.name.lower()}_{frame}"


def ghost_name(index: int, ghost: GhostView) -> str:
    """Name the sprite of a ghost.

    Args:
        index: Position of the ghost in the snapshot, which gives its color.
        ghost: What the ghost is doing and where it looks.

    Returns:
        ``ghost_eyes`` when it was eaten, ``ghost_edible`` when it can be
        eaten, and a name such as ``ghost_red_up`` otherwise.
    """
    if ghost.state is GhostState.EATEN:
        return "ghost_eyes"
    if ghost.state is GhostState.EDIBLE:
        return "ghost_edible"
    return f"ghost_{GHOST_COLORS[index]}_{ghost.facing.name.lower()}"


def panel_tile(row: int, column: int, rows: int, columns: int) -> str:
    """Name the piece of a panel that goes in one of its tiles.

    A panel is built from 9 pieces: the corners, the four edges, and the
    centre, which fills the inside.

    Args:
        row: Row of the tile in the panel, from 0 at the top.
        column: Column of the tile in the panel, from 0 on the left.
        rows: Height of the panel, in tiles.
        columns: Width of the panel, in tiles.

    Returns:
        A name from ``panel_top_left`` to ``panel_bottom_right``, or
        ``panel_center``.
    """
    vertical = "top" if row == 0 else "bottom" if row == rows - 1 else ""
    horizontal = (
        "left" if column == 0 else "right" if column == columns - 1 else ""
    )
    piece = "_".join(part for part in (vertical, horizontal) if part)
    return "panel_" + (piece or "center")


END_ART = {
    "GAME OVER": ("end_background_gameover", "title_game_over"),
    "VICTORY": ("end_background_victory", "title_victory"),
}
"""The background and the big title of each end screen, by its text."""


def end_art_names(title: str) -> tuple[str, str] | None:
    """Name the images of an end screen.

    Args:
        title: How the game ended, such as "GAME OVER" or "VICTORY".

    Returns:
        The name of the background and the name of the big title, or None
        when the text is not an end of the game and has no images.
    """
    return END_ART.get(title)
