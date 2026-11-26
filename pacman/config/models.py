"""Typed configuration of the game, with its default values."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LevelConfig:
    """Size of the maze of one level.

    Attributes:
        width: Number of columns of the maze.
        height: Number of rows of the maze.
    """

    width: int
    height: int


DEFAULT_LEVELS: tuple[LevelConfig, ...] = (
    LevelConfig(15, 11),
    LevelConfig(15, 13),
    LevelConfig(17, 13),
    LevelConfig(17, 15),
    LevelConfig(19, 15),
    LevelConfig(21, 17),
    LevelConfig(23, 19),
    LevelConfig(23, 21),
    LevelConfig(25, 21),
    LevelConfig(27, 21)
)


@dataclass(frozen=True)
class GameConfig:
    """Validated settings of the game.

    Every field has a default, so ``GameConfig()`` is a complete and valid
    configuration.

    Attributes:
        highscore_filename: Name of the file where the highscores are kept.
        lives: Lives the player starts with.
        points_per_pacgum: Points for eating a pacgum.
        points_per_super_pacgum: Points for eating a super-pacgum.
        points_per_ghost: Points for eating a ghost.
        seed: Seed of the maze of the first level.
        level_max_time: Seconds the player has to clear a level.
        frightened_time: Seconds the ghosts stay edible after the player
            eats a super-pacgum.
        ghost_respawn_time: Seconds an eaten ghost waits before it comes
            back in its corner.
        pacgum: How many pacgums to place in each maze, or None to place
            one in every corridor.
        levels: The levels of the game, in order.
    """

    highscore_filename: str = "highscores.json"
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    seed: int = 42
    level_max_time: int = 240
    frightened_time: int = 8
    ghost_respawn_time: int = 5
    pacgum: int | None = None
    levels: tuple[LevelConfig, ...] = DEFAULT_LEVELS
