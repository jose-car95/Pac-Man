"""Rendering port (Renderer) and its adapters (pygame, optionally MLX).

Only this package may import the graphics library, and only the functions
listed in the README section "Graphics Library and MLX Equivalence".
"""

import os

# pygame prints a welcome message when it is imported. This package runs
# before any of its modules, so the message is hidden before the import.
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
