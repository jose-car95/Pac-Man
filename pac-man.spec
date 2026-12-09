# PyInstaller spec of the game: one Linux executable (decision D-019).
# Build it with `make build`, which also makes the zip for itch.io.
# PyInstaller runs this file as Python and gives it Analysis, PYZ and EXE.

a = Analysis(
    ["pac-man.py"],
    # The sprites are not Python, so they are copied by hand. Inside the
    # executable they keep the path assets/sprites, the one that
    # pacman/ui/views/sprites.py looks for.
    datas=[("assets/sprites", "assets/sprites")],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name="pac-man",
    console=True,
)
