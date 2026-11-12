*This project has been created as part of the 42 curriculum by jose-car, <login2>.*

# Pac-Man

> Work in progress. Sections marked *TODO* are filled in as the
> corresponding milestone is completed.

## Description

A Python recreation of the classic Pac-Man arcade game: procedurally
generated mazes, four ghosts with their own behaviour, at least ten levels,
scoring, a persistent top 10 and a graphical interface built with pygame,
restricted to functions that have an MLX equivalent.

## Instructions

Requirements: Linux, Python 3.10+, [uv](https://docs.astral.sh/uv/).

```bash
make install            # create .venv and install dependencies
make run                # python3 pac-man.py config.json
make run CONFIG=my.json # any other config file
```

Other targets: `make debug`, `make lint`, `make lint-strict`, `make test`,
`make clean`, `make fclean`.

Controls: *TODO*

## Configuration

*TODO* — structure of `config.json`, every key with its default value and
valid range.

## Highscore

*TODO* — storage format, validation rules and why it was designed this way.

## Maze Generation

Mazes come from the A-Maze-ing package assigned to us
(`vendor/mazegenerator-2.1.0-py3-none-any.whl`), used as-is.
*TODO* — how our adapter calls it and converts its output.

## Graphics Library and MLX Equivalence

The subject allows MLX "or a similar library", where **every function used
must have an equivalent in MLX**. We use **pygame** (decision D-009 in
[decisions.md](docs/project-management/decisions.md)) and limit ourselves to
the functions below. Only the rendering adapter in `pacman/ui/backend/`
imports pygame, so this list is the complete set of graphics calls of the
game.

### Allowed: pygame functions and their MLX equivalent

| MLX (Python binding) | pygame equivalent we use | Notes |
|---|---|---|
| `mlx_init` / `mlx_release` | `pygame.init()` / `pygame.quit()` | Start and stop the library |
| `mlx_new_window` | `pygame.display.set_mode((w, h))` + `pygame.display.set_caption(title)` | MLX takes the title in the same call |
| `mlx_destroy_window` | `pygame.display.quit()` | |
| `mlx_clear_window` | `screen.fill((0, 0, 0))` | Only to clear the window to black |
| `mlx_pixel_put` | `Surface.set_at((x, y), color)` | |
| `mlx_new_image` / `mlx_destroy_image` | `pygame.Surface((w, h))` / release the reference | Off-screen image |
| `mlx_get_data_addr` | `Surface.set_at(...)`, `Surface.fill(color)` on an off-screen image | Writing pixels into an image buffer |
| `mlx_put_image_to_window` | `screen.blit(image, (x, y))` | Draw an image at a position |
| `mlx_png_file_to_image` / `mlx_xpm_file_to_image` | `pygame.image.load(path)` | PNG files only |
| `mlx_string_put` | `pygame.font.Font(None, SIZE).render(text, False, color)` + `blit` | One built-in font, one fixed size, no antialiasing |
| `mlx_key_hook` / `mlx_hook` (KeyPress, KeyRelease) | `pygame.event.get()` → `KEYDOWN`, `KEYUP` | |
| `mlx_hook` (DestroyNotify, window cross) | `pygame.event.get()` → `QUIT` | |
| `mlx_loop_hook` + `mlx_loop` / `mlx_loop_exit` | Our own `while` loop calling the frame function / leaving the loop | |
| `mlx_do_sync` / `mlx_sync` | `pygame.display.flip()` | Show the finished frame |
| `mlx_get_screen_size` | `pygame.display.Info()` (`current_w`, `current_h`) | Read before opening the window |
| `mlx_do_key_autorepeatoff` / `on` | `pygame.key.set_repeat()` / `set_repeat(delay, interval)` | |
| `mlx_mouse_hide` / `mlx_mouse_show` | `pygame.mouse.set_visible(False / True)` | |

### Not allowed: pygame features with no MLX equivalent

| pygame feature | Why not | What we do instead |
|---|---|---|
| `pygame.mixer` (sound, music) | MLX has no audio | The game has no sound |
| `pygame.draw` (lines, rectangles, circles…) | MLX only draws single pixels | Sprites (images), or pixels written into an image |
| `pygame.transform` (scale, rotate, flip) | No image transformation in MLX | One sprite file per direction and size, prepared beforehand |
| `pygame.font.SysFont`, TTF files, several font sizes | `mlx_string_put` has one font and one size | Default font at one size, or a bitmap font made of images |
| `Surface.set_alpha`, blend flags | No blending in MLX | Only the transparency stored in the PNG files |
| `pygame.sprite`, `pygame.mask`, `pygame.Rect` collisions | Not part of MLX | Our own code: movement and collisions on the maze grid |
| `pygame.time` (`Clock`, `wait`, timers) | MLX has no timer | Python standard library `time.monotonic()` / `time.sleep()` |
| `pygame.joystick`, `pygame.camera`, `pygame.scrap`… | Not part of MLX | Keyboard only |

### Switching back to MLX

All drawing goes through the `Renderer` interface. Moving to MLX means
writing `pacman/ui/backend/mlx_backend.py` with the same methods and
installing it with `uv sync --extra mlx`; the rest of the game does not
change.

## Implementation

*TODO* — technical summary.

## General Software Architecture

Layered architecture with ports and adapters at the external boundaries
(rendering library and maze generator). *TODO* — diagram of modules and
classes.

## Project Management

See [`docs/project-management/`](docs/project-management/).
*TODO* — short overview.

## Resources

*TODO* — references, and how AI was used (tasks and parts of the project).
