"""Entry point of the Pac-Man game.

Usage:
    python3 pac-man.py config.json
"""

import logging
import sys
from pathlib import Path

from pacman.config.loader import load_config
from pacman.config.validator import build_config
from pacman.shared.errors import PacmanError

USAGE = "Usage: python3 pac-man.py <config.json>"


def main(argv: list[str]) -> int:
    """Run the game with the given command line arguments.

    Args:
        argv: Command line arguments, without the program name.

    Returns:
        The process exit code: 0 on success, 1 on error.
    """
    logging.basicConfig(
        level=logging.WARNING, format="%(levelname)s: %(message)s"
    )
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 1

    try:
        # The configuration is used from the game loop issues on.
        build_config(load_config(Path(argv[0])))
    except PacmanError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("Pac-Man is not implemented yet.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as error:
        # Last line of defense: the user must never see a traceback.
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
