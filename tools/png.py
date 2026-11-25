"""Write RGBA images as PNG files, using only the standard library.

A PNG file is a fixed signature followed by chunks. Each chunk has its
length, a four-letter name, its data and a checksum. This writer uses the
three chunks that every PNG needs: ``IHDR`` (size and kind of image),
``IDAT`` (the compressed pixels) and ``IEND`` (the end).
"""

import struct
import zlib
from collections.abc import Sequence
from pathlib import Path

Pixel = tuple[int, int, int, int]
"""A pixel as (red, green, blue, alpha), each value from 0 to 255."""

SIGNATURE = b"\x89PNG\r\n\x1a\n"
"""The first eight bytes of every PNG file."""

BITS_PER_CHANNEL = 8
RGBA_COLOR_TYPE = 6
NO_FILTER = b"\x00"
"""Byte before each row of pixels: the row is stored as it is."""


def _chunk(name: bytes, data: bytes) -> bytes:
    """Build one chunk of a PNG file.

    Args:
        name: The four-letter name of the chunk.
        data: The content of the chunk.

    Returns:
        The length, the name, the data and the checksum, as bytes.
    """
    length = struct.pack(">I", len(data))
    checksum = struct.pack(">I", zlib.crc32(name + data))
    return length + name + data + checksum


def encode_png(pixels: Sequence[Sequence[Pixel]]) -> bytes:
    """Turn a grid of pixels into the content of a PNG file.

    Args:
        pixels: The image, indexed ``pixels[row][column]``.

    Returns:
        The bytes of the PNG file.

    Raises:
        ValueError: If the image is empty or its rows have different
            lengths.
    """
    if not pixels or not pixels[0]:
        raise ValueError("the image is empty")
    width = len(pixels[0])
    if any(len(row) != width for row in pixels):
        raise ValueError("the rows have different lengths")
    header = struct.pack(
        ">IIBBBBB",
        width, len(pixels), BITS_PER_CHANNEL, RGBA_COLOR_TYPE, 0, 0, 0
    )
    rows = b"".join(
        NO_FILTER + bytes(value for pixel in row for value in pixel)
        for row in pixels
    )
    return (
        SIGNATURE
        + _chunk(b"IHDR", header)
        + _chunk(b"IDAT", zlib.compress(rows, 9))
        + _chunk(b"IEND", b"")
    )


def write_png(path: Path, pixels: Sequence[Sequence[Pixel]]) -> None:
    """Save a grid of pixels as a PNG file.

    Args:
        path: Where to write the file. An existing file is replaced.
        pixels: The image, indexed ``pixels[row][column]``.

    Raises:
        ValueError: If the image is empty or its rows have different
            lengths.
        OSError: If the file cannot be written.
    """
    content = encode_png(pixels)
    with path.open("wb") as image_file:
        image_file.write(content)
