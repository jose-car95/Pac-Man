"""Generate an alternative set of sprites, drawn by code.

The game does not use them: its sprites are in ``assets/sprites`` and were
made with Adobe Illustrator. This set is kept for reference, and it is
written to ``docs/pacman_imagen/png_script`` so that it never replaces the
sprites of the game. Run it from the root of the project::

    python3 -m tools.generate_sprites

Each sprite is described by a *painter*: a function that answers which
color a point of the image has, or None where the image is transparent.
``render`` asks the painter about several points inside every pixel and
mixes the answers, so that curved edges come out smooth.

Coordinates are in pixels, from (0, 0) at the top left corner to
(SIZE, SIZE) at the bottom right one. ``x`` grows to the right and ``y``
grows downwards.
"""

import math
import sys
from collections.abc import Callable
from functools import partial
from pathlib import Path

from pacman.maze.board import CLOSED, Wall
from pacman.shared.types import Direction
from tools.png import Pixel, write_png

SIZE = 24
"""Width and height of every sprite, in pixels. One maze cell."""

SAMPLES = 4
"""Points asked about along each side of a pixel (16 per pixel)."""

CENTRE = SIZE / 2

Color = tuple[int, int, int]
Painter = Callable[[float, float], Color | None]

WALL_COLOR: Color = (45, 95, 235)
BLOCK_COLOR: Color = (22, 40, 110)
PLAYER_COLOR: Color = (255, 214, 10)
PLAYER_EYE_COLOR: Color = (25, 25, 45)
GHOST_COLORS: dict[str, Color] = {
    "red": (232, 58, 58),
    "pink": (255, 135, 200),
    "cyan": (55, 210, 230),
    "orange": (255, 155, 40)
}
EDIBLE_COLOR: Color = (55, 65, 200)
EDIBLE_FACE_COLOR: Color = (255, 225, 200)
EYE_WHITE: Color = (255, 255, 255)
PUPIL_COLOR: Color = (25, 45, 140)
PACGUM_COLOR: Color = (255, 205, 160)
SUPER_PACGUM_COLOR: Color = (255, 235, 195)

WALL_THICKNESS = 2

PLAYER_RADIUS = 10.5
MOUTH_ANGLES = (0, 22, 45)
"""Half opening of the mouth, in degrees, in each animation frame."""

GHOST_RADIUS = 10.0
GHOST_SKIRT_Y = 18.5
"""Height where the body of a ghost ends and its three feet begin."""

EYE_Y = 10.0
EYE_OFFSET_X = 4.0
EYE_RADIUS = 3.2
PUPIL_RADIUS = 1.7
PUPIL_SHIFT = 1.4

PACGUM_RADIUS = 2.5
SUPER_PACGUM_RADIUS = 6.5


def in_circle(
    x: float, y: float, centre_x: float, centre_y: float, radius: float
) -> bool:
    """Tell whether a point is inside a circle.

    Args:
        x: Column of the point.
        y: Row of the point.
        centre_x: Column of the centre of the circle.
        centre_y: Row of the centre of the circle.
        radius: Radius of the circle.

    Returns:
        True if the distance to the centre is at most the radius.
    """
    return math.hypot(x - centre_x, y - centre_y) <= radius


def paint_wall(walls: int, x: float, y: float) -> Color | None:
    """Paint the tile of a cell with the given walls.

    A line is drawn along each closed side. A cell closed on every side
    cannot be walked on, so it is filled: these cells draw the "42" of
    the maze generator.

    Args:
        walls: Wall bits of the cell, a sum of ``Wall`` members.
        x: Column of the point.
        y: Row of the point.

    Returns:
        The color of the point, or None if it is transparent.
    """
    near = {
        Wall.NORTH: y < WALL_THICKNESS,
        Wall.EAST: x > SIZE - WALL_THICKNESS,
        Wall.SOUTH: y > SIZE - WALL_THICKNESS,
        Wall.WEST: x < WALL_THICKNESS
    }
    if any(walls & side and is_near for side, is_near in near.items()):
        return WALL_COLOR
    if walls == CLOSED:
        return BLOCK_COLOR
    return None


def paint_player(
    direction: Direction, mouth: int, x: float, y: float
) -> Color | None:
    """Paint the player: a disc with a mouth and one eye.

    The shape is described looking to the right. For the other directions
    the point is first turned into that view: ``forward`` is how far it is
    towards where the player looks, and ``side`` how far across.

    Args:
        direction: Where the player looks.
        mouth: Half opening of the mouth, in degrees.
        x: Column of the point.
        y: Row of the point.

    Returns:
        The color of the point, or None if it is transparent.
    """
    right = x - CENTRE
    down = y - CENTRE
    forward, side = {
        Direction.RIGHT: (right, down),
        Direction.LEFT: (-right, down),
        Direction.UP: (-down, right),
        Direction.DOWN: (down, right)
    }[direction]
    if math.hypot(forward, side) > PLAYER_RADIUS:
        return None
    if math.degrees(math.atan2(abs(side), forward)) < mouth:
        return None
    if in_circle(forward, side, 0.5, -5.5, 1.8):
        return PLAYER_EYE_COLOR
    return PLAYER_COLOR


def in_ghost_body(x: float, y: float) -> bool:
    """Tell whether a point is inside the body of a ghost.

    The body is a round head, straight sides and three round feet.

    Args:
        x: Column of the point.
        y: Row of the point.

    Returns:
        True if the point belongs to the body.
    """
    if y <= CENTRE:
        return in_circle(x, y, CENTRE, CENTRE, GHOST_RADIUS)
    if y <= GHOST_SKIRT_Y:
        return abs(x - CENTRE) <= GHOST_RADIUS
    foot = GHOST_RADIUS / 3
    return any(
        in_circle(
            x, y, CENTRE + step * 2 * foot, GHOST_SKIRT_Y, foot
        )
        for step in (-1, 0, 1)
    )


def paint_eyes(look: tuple[int, int], x: float, y: float) -> Color | None:
    """Paint the two eyes of a ghost.

    Args:
        look: Where the pupils look, as (row step, column step).
        x: Column of the point.
        y: Row of the point.

    Returns:
        The color of the point, or None if it is not part of an eye.
    """
    row_step, col_step = look
    for eye_x in (CENTRE - EYE_OFFSET_X, CENTRE + EYE_OFFSET_X):
        pupil_x = eye_x + col_step * PUPIL_SHIFT
        pupil_y = EYE_Y + row_step * PUPIL_SHIFT
        if in_circle(x, y, pupil_x, pupil_y, PUPIL_RADIUS):
            return PUPIL_COLOR
        if in_circle(x, y, eye_x, EYE_Y, EYE_RADIUS):
            return EYE_WHITE
    return None


def paint_ghost(
    color: Color, direction: Direction, x: float, y: float
) -> Color | None:
    """Paint a ghost of one color, looking in one direction.

    Args:
        color: Color of the body.
        direction: Where the eyes look.
        x: Column of the point.
        y: Row of the point.

    Returns:
        The color of the point, or None if it is transparent.
    """
    if not in_ghost_body(x, y):
        return None
    return paint_eyes(direction.value, x, y) or color


def paint_edible_ghost(x: float, y: float) -> Color | None:
    """Paint a ghost that can be eaten: dark, with a frightened face.

    Args:
        x: Column of the point.
        y: Row of the point.

    Returns:
        The color of the point, or None if it is transparent.
    """
    if not in_ghost_body(x, y):
        return None
    for eye_x in (CENTRE - EYE_OFFSET_X, CENTRE + EYE_OFFSET_X):
        if in_circle(x, y, eye_x, EYE_Y, 1.7):
            return EDIBLE_FACE_COLOR
    zigzag = abs((x % 4) - 2) - 1
    if 5 <= x <= SIZE - 5 and abs(y - (16 + zigzag)) < 0.9:
        return EDIBLE_FACE_COLOR
    return EDIBLE_COLOR


def paint_disc(
    color: Color, radius: float, x: float, y: float
) -> Color | None:
    """Paint a round dot in the middle of the cell.

    Args:
        color: Color of the dot.
        radius: Radius of the dot.
        x: Column of the point.
        y: Row of the point.

    Returns:
        The color of the point, or None if it is transparent.
    """
    return color if in_circle(x, y, CENTRE, CENTRE, radius) else None


def sprite_painters() -> dict[str, Painter]:
    """List every sprite of the game with the painter that draws it.

    Returns:
        The painters, by the file name of each sprite without ``.png``.
    """
    painters: dict[str, Painter] = {}
    for walls in range(CLOSED + 1):
        painters[f"wall_{walls:02d}"] = partial(paint_wall, walls)
    for direction in Direction:
        way = direction.name.lower()
        for frame, mouth in enumerate(MOUTH_ANGLES):
            painters[f"player_{way}_{frame}"] = partial(
                paint_player, direction, mouth
            )
        for name, color in GHOST_COLORS.items():
            painters[f"ghost_{name}_{way}"] = partial(
                paint_ghost, color, direction
            )
    painters["ghost_edible"] = paint_edible_ghost
    painters["ghost_eyes"] = partial(paint_eyes, (0, 0))
    painters["pacgum"] = partial(paint_disc, PACGUM_COLOR, PACGUM_RADIUS)
    painters["super_pacgum"] = partial(
        paint_disc, SUPER_PACGUM_COLOR, SUPER_PACGUM_RADIUS
    )
    return painters


def render_pixel(painter: Painter, column: int, row: int) -> Pixel:
    """Find the color of one pixel from several points inside it.

    The color is the mix of the points that are painted, and the opacity
    is the share of painted points. A pixel on an edge comes out half
    transparent, and that makes the edge look smooth.

    Args:
        painter: The painter of the sprite.
        column: Column of the pixel.
        row: Row of the pixel.

    Returns:
        The pixel as (red, green, blue, alpha).
    """
    painted: list[Color] = []
    for sample_y in range(SAMPLES):
        for sample_x in range(SAMPLES):
            color = painter(
                column + (sample_x + 0.5) / SAMPLES,
                row + (sample_y + 0.5) / SAMPLES
            )
            if color is not None:
                painted.append(color)
    if not painted:
        return (0, 0, 0, 0)
    red, green, blue = (
        round(sum(channel) / len(painted)) for channel in zip(*painted)
    )
    alpha = round(255 * len(painted) / (SAMPLES * SAMPLES))
    return (red, green, blue, alpha)


def render(painter: Painter) -> list[list[Pixel]]:
    """Draw a whole sprite.

    Args:
        painter: The painter of the sprite.

    Returns:
        The image, indexed ``pixels[row][column]``.
    """
    return [
        [render_pixel(painter, column, row) for column in range(SIZE)]
        for row in range(SIZE)
    ]


def generate(directory: Path) -> int:
    """Write every sprite as a PNG file.

    Args:
        directory: Where to write the files. It is created if needed.

    Returns:
        How many files were written.

    Raises:
        OSError: If the directory or a file cannot be written.
    """
    directory.mkdir(parents=True, exist_ok=True)
    painters = sprite_painters()
    for name, painter in painters.items():
        write_png(directory / f"{name}.png", render(painter))
    return len(painters)


def main() -> int:
    """Generate the sprites into ``docs/pacman_imagen/png_script``.

    Returns:
        The process exit code: 0 on success, 1 on error.
    """
    root = Path(__file__).resolve().parent.parent
    directory = root / "docs" / "pacman_imagen" / "png_script"
    try:
        count = generate(directory)
    except OSError as error:
        print(f"Error: cannot write the sprites: {error}", file=sys.stderr)
        return 1
    print(f"{count} sprites written to {directory}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
