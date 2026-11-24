"""Tests that keep pygame inside the graphics backend."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "pacman" / "ui" / "backend" / "pygame_backend.py"

ALLOWED = {
    "init",
    "quit",
    "display.set_mode",
    "display.set_caption",
    "display.flip",
    "image.load",
    "font.Font",
    "Surface",
    "event.get",
    "event.Event",
    "QUIT",
    "KEYDOWN",
    "KEYUP",
    "K_UP",
    "K_DOWN",
    "K_LEFT",
    "K_RIGHT",
    "K_RETURN",
    "K_KP_ENTER",
    "K_ESCAPE",
    "K_BACKSPACE",
}


def python_files() -> list[Path]:
    """List the files of the game, not the tests.

    Returns:
        Every Python file of the ``pacman`` package and the entrypoint.
    """
    return sorted(ROOT.glob("pacman/**/*.py")) + [ROOT / "pac-man.py"]


def imports_pygame(tree: ast.AST) -> bool:
    """Tell whether a module imports pygame in any form.

    Args:
        tree: The parsed module.

    Returns:
        True if there is an ``import pygame`` or ``from pygame ...``.
    """
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name.split(".")[0] for alias in node.names]
            if "pygame" in names:
                return True
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] == "pygame":
                return True
    return False


def pygame_names(tree: ast.AST) -> set[str]:
    """List the pygame attributes that a module uses.

    Args:
        tree: The parsed module.

    Returns:
        The names after ``pygame.``, such as ``display.flip``. Only the
        full name is listed, not its parts.
    """
    inner: set[ast.AST] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            inner.add(node.value)
    names: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Attribute) or node in inner:
            continue
        parts = [node.attr]
        value = node.value
        while isinstance(value, ast.Attribute):
            parts.append(value.attr)
            value = value.value
        if isinstance(value, ast.Name) and value.id == "pygame":
            names.add(".".join(reversed(parts)))
    return names


def test_only_the_backend_imports_pygame() -> None:
    """Every other module of the game works without the graphics library."""
    offenders = [
        str(path.relative_to(ROOT))
        for path in python_files()
        if path != BACKEND
        and imports_pygame(ast.parse(path.read_text(encoding="utf-8")))
    ]
    assert offenders == []


def test_the_backend_uses_only_allowed_pygame_functions() -> None:
    """A pygame function outside the README table is rejected."""
    tree = ast.parse(BACKEND.read_text(encoding="utf-8"))
    forbidden = sorted(pygame_names(tree) - ALLOWED)
    assert forbidden == []
