# Packaging spike

Early test of risk [R-01](risks.md): can a pygame program be packaged and
published on itch.io? Done on 2026-11-18 (issue #8) with a throwaway script:
an empty pygame window that closes on ESC. The script is not in the
repository; the recipe below is enough to repeat the test.

## Result

It works on Linux. The build is one executable file of 18.4 MB that opens
its window on a machine without the project's `.venv` and without Python.
It was uploaded to itch.io as a private build, downloaded again from there
and it ran.

## Recipe

```bash
uv run --with pyinstaller pyinstaller --onefile --name pacman-spike spike/window.py
./dist/pacman-spike
```

- `--onefile` makes a single executable. When it starts, it unpacks itself
  in a temporary folder that is removed when it closes.
- `uv run --with pyinstaller` installs PyInstaller only for that command, so
  the spike did not change `pyproject.toml` or `uv.lock` (the CI uses
  `uv sync --locked`). The real build (#25) will add it as a development
  dependency.
- Build time: about 16 seconds. PyInstaller 6.22.3, Python 3.10.20, pygame
  2.6.1 (SDL 2.28.4).

## What was checked

| Check | Result |
|---|---|
| Window opens and ESC closes it, run from `dist/` | OK |
| Run from another folder with an empty environment (`env -i`, no `PATH`, no `.venv`) | OK, it stayed open until it was stopped |
| System libraries it needs (`ldd`) | Only `libc`, `libz`, `libdl` and `libpthread`; pygame and SDL are inside |
| Oldest `glibc` it needs (`objdump -T` on the bootloader and on the bundled libraries) | 2.17 |
| Temporary folders left in `/tmp` after closing | None |
| Zip with the executable and a `README.txt`, uploaded to itch.io (restricted visibility), downloaded again and run | OK |

The `glibc` number is read from the files, not tested on an old system. The
machine used to build has `glibc` 2.39, but the Python from `uv` and the
pygame wheels are built against old versions on purpose, so the executable
should run on any recent Linux.

## Not tested

- The computers of the school, where the evaluation will happen. Linux is
  the only target (D-019). This must be checked with the real game (#25).
- Windows and macOS. PyInstaller cannot build for another system, so a
  Windows build would have to be made on Windows.
- Double click. A Linux executable has no extension and needs the execution
  permission. Whether a double click runs it depends on the file manager,
  and a zip made or opened on Windows loses the permission. The itch.io
  desktop app sets it by itself. The `README.txt` inside the zip explains
  `chmod +x` for the other cases.
- A web version. Pygame programs can run in a browser with `pygbag`, but it
  needs `pygame-ce`, an asynchronous main loop and a different way to keep
  the highscores, so it is not a replacement for this build.

## Things to remember for #25 and #26

The real build is done in #25: `pac-man.spec` at the root and `make build`
(see the README, section *Build*). The points below are handled there.
In #26 the zip was uploaded through the itch.io web page, without
`butler`, as a restricted build. Its `.itch.toml` makes the itch app start
the game with `config.json`; installed with the app and downloaded from the
browser, the game starts and plays on a developer's machine (AT-40,
2026-12-11). The school computers are still to check.

- `.gitignore` ignores `*.spec`. The subject asks for the packaging
  script or spec at the root of the repository, so that rule must change
  (or the spec must be forced in) when the real one is written.
- With `--windowed` (Windows only) nothing is printed. Not relevant on
  Linux, where the log goes to standard error as usual (D-015).
- The zip should contain the executable and a `README.txt` with the controls,
  the options and how to run it, because the subject asks for minimal
  instructions inside the package.
- `butler`, the command-line tool of itch.io, was not used. It is worth
  using in #26 to upload from a script.
