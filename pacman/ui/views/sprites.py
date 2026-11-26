"""The images of the sprites, each one loaded only once."""

from pathlib import Path

from pacman.ui.backend.renderer import Image, Renderer

SPRITES_DIR = Path(__file__).resolve().parents[3] / "assets" / "sprites"
"""Folder of the sprites of the game."""


class SpriteSheet:
    """Gives the image of a sprite by its name, reading each file once."""

    def __init__(self, directory: Path = SPRITES_DIR) -> None:
        """Create a sheet with no images loaded yet.

        Args:
            directory: Folder with the PNG files of the sprites.
        """
        self._directory = directory
        self._images: dict[str, Image] = {}

    def image(self, renderer: Renderer, name: str) -> Image:
        """Return the image of a sprite, loading it the first time.

        Args:
            renderer: The renderer that loads the file.
            name: Name of the sprite, without ``.png``.

        Returns:
            The loaded image.

        Raises:
            FileNotFoundError: If the file of the sprite does not exist.
        """
        if name not in self._images:
            path = self._directory / f"{name}.png"
            self._images[name] = renderer.load_image(path)
        return self._images[name]
