*This project has been created as part of the 42 curriculum by jose-car, amolina.*

# Pac-Man

## Description

A Python recreation of the classic Pac-Man arcade game: procedurally
generated mazes, four ghosts with their own behaviour, at least ten levels,
scoring, a persistent top 10 and a graphical interface built with pygame,
restricted to functions that have an MLX equivalent.

The goal of the game is to eat every pacgum of a maze before the time runs
out, without being caught by the ghosts, and to do it on every level:

- A pacgum and a super-pacgum give points. A super-pacgum, in each of the
  four corners, also makes the ghosts edible for a few seconds, and eating
  one gives more points.
- A ghost that is not edible takes a life when it touches the player, who
  starts again in the middle of the maze.
- When the time of a level runs out, the player loses a life and the level
  starts again.
- Clearing the last level is *Victory*; losing the last life is *Game over*.
  In both cases the player can save a name and a score in the top 10.

## Instructions

Requirements: Linux, Python 3.10+, [uv](https://docs.astral.sh/uv/).

```bash
make install            # create .venv and install dependencies
make run                # python3 pac-man.py config.json
make run CONFIG=my.json # any other config file
```

Other targets: `make debug`, `make lint`, `make lint-strict`, `make test`,
`make clean`, `make fclean`.

### Build

`make build` rebuilds the game from scratch as one Linux executable with
PyInstaller, following the spec at the root, `pac-man.spec`. It leaves
`dist/pac-man-linux.zip` with the executable, the default `config.json` and
`packaging/README.txt` (how to run it, controls and options). Unzip it and
run `./pac-man config.json`; no Python is needed.

### Controls

| Screen | Keys | Action |
|---|---|---|
| Main menu | ↑ ↓ or W S | Select *Start Game*, *View Highscores*, *Instructions* or *Exit* |
| Main menu | ENTER | Choose the selected option |
| Main menu | ESC | Quit at once |
| Game | Arrows or W A S D | Move Pac-Man |
| Game | ESC | Pause |
| Game | 1 2 3 4 5 6 | Use a cheat, see *Cheat mode* below |
| Pause | ↑ ↓ or W S | Select *Resume* or *Main menu* |
| Pause | ENTER | Choose the selected option |
| Pause | ESC | Resume at once |
| Game over / Victory | Letters, digits, SPACE | Type a name (capitals, up to 10 characters) |
| Game over / Victory | BACKSPACE | Delete the last character |
| Game over / Victory | ENTER | Save the name (an empty name shows a message) |
| Game over / Victory | ESC | Back to the main menu without saving |
| Game over / Victory with cheats | ENTER | Back to the main menu: no name is asked |
| Highscores / Instructions | ENTER | Back to the main menu |

All keys are declared in one place, `pacman/ui/input.py`: changing
a key is one line there.

### Cheat mode

The cheats are made for the peer review: they let a reviewer see every
feature without playing every level. They are always available, and the
*Instructions* screen lists them. The keys work during a game, and they do
nothing on the other screens.

| Key | Cheat | Effect |
|---|---|---|
| 1 | Invincible | The ghosts that are not edible cannot take a life. Edible ghosts can still be eaten. Running out of time still costs a life. Press again to turn it off |
| 2 | Skip level | The level is cleared at once. On the last level it is *Victory* |
| 3 | Freeze | The ghosts do not move. They can still hit the player. Press again to turn it off |
| 4 | Extra life | One more life, every time the key is pressed |
| 5 | Fast | The player moves 1.5 times faster. Press again to turn it off |
| 6 | Through walls | The player ignores the walls of the maze, but cannot leave it. Press again to turn it off |

The HUD writes `CHEATS:` and the names of the ones that are on. Once any
cheat is used, `CHEATS USED` stays on the HUD for the rest of the game,
and the score of that game is **not** saved in the highscores. The end
screen still shows the title and the score, so the reviewer can see
*Victory* by pressing `2` on every level. To check the highscores, lose a
game without cheats, or delete the highscore file.

## Ghosts

Four ghosts start in the four corners of the maze. Each one has its own way
of chasing the player.

| Ghost | Corner | Strategy |
|---|---|---|
| Red | top-left | Chases the player directly |
| Pink | top-right | Ambushes: aims four cells ahead of the player |
| Orange | bottom-left | Shy: chases from afar, goes to its corner when closer than 8 cells |
| Cyan | bottom-right | Unpredictable: reflects the red ghost's position across a point two cells ahead of the player |

A target outside the maze is moved to the nearest cell of the edge.

The game gets harder level after level: the mazes grow, the ghosts chase
faster up to level 10, and the lives are not given back.

When a super-pacgum is eaten, the ghosts become edible for `frightened_time`
seconds. They run away from the player, more slowly. An eaten ghost goes back
to its corner and waits `ghost_respawn_time` seconds before it chases again.
Ghosts never cross walls, and they turn back only in dead ends.

## Configuration

The game is started with a JSON file: `python3 pac-man.py config.json`.

**Comments.** A line whose first non-space character is `#` is a comment and
is ignored. Comments at the end of a line of data are not supported.

**Wrong values never stop the game.** A missing key, a value of the wrong
type or a value out of range is replaced and a `WARNING` is printed on
standard error. Keys the game does not know are ignored. If the file does
not exist, cannot be read or is not valid JSON, the game prints an error
and exits with code 1.

### Keys

| Key | Type | Default | Valid range | Out of range |
|---|---|---|---|---|
| `highscore_filename` | string | `highscores.json` | a file name, no folders | default |
| `lives` | integer | 3 | 1 to 1000 | nearest limit |
| `points_per_pacgum` | integer | 10 | 1 to 1000 | nearest limit |
| `points_per_super_pacgum` | integer | 50 | 1 to 1000 | nearest limit |
| `points_per_ghost` | integer | 200 | 1 to 1000 | nearest limit |
| `seed` | integer | 42 | 1 to 1000000 | default |
| `level_max_time` | integer (seconds) | 240 | 10 to 1000 | nearest limit |
| `frightened_time` | integer (seconds) | 8 | 1 to 60 | nearest limit |
| `ghost_respawn_time` | integer (seconds) | 5 | 1 to 60 | nearest limit |
| `pacgum` | integer, optional | not set | 1 to 1000 | nearest limit |
| `levels` | list of objects | 10 levels | see below | see below |

`seed` is the seed of the maze of the first level, so that level is always
the same. The next levels use a random seed, different in each game. Each
level writes its seed and its size in the log, on standard error. To play
a maze again, write its seed in `seed` and its size as the first item of
`levels`. Only the maze is the same, not what the ghosts do.
`frightened_time` is how long the ghosts stay edible after the player eats
a super-pacgum.
`ghost_respawn_time` is how long an eaten ghost waits before it comes back
in its corner.
`pacgum` is the number of pacgums to place in each maze. When it is not set,
there is one pacgum in every corridor.

### Levels

Each item of `levels` has a `width` and a `height` (in cells).

| Key | Valid range |
|---|---|
| `width` | 14 to 40 |
| `height` | 10 to 22 |

- The game always has at least 10 levels: if the file has fewer, the default
  levels fill the missing positions. At most 100 levels are used.
- A level that is not an object, or a wrong `width` or `height`, is replaced
  by the value of the default level in the same position.
- In the warnings, levels are numbered from 0, like their position in the
  list: `levels[0]` is the first level.

The default levels are 15x11, 15x13, 17x13, 17x15, 19x15, 21x17, 23x19,
23x21, 25x21 and 27x21.

## Highscore

The game keeps the 10 best games in a JSON file. Its name is
`highscore_filename` in the config (`highscores.json` by default), and it is
kept in the folder the game is run from. The table is loaded once, when the
game starts, and *View Highscores* in the main menu lists it. It is saved at
the end of a game, unless the game used cheats.

We chose a JSON file because it needs no extra dependency, it can be read
and fixed by hand, and it is more than enough for 10 rows.

The file is a list of rows, best first, and can be read by hand:

```json
[
  {"name": "ANA", "points": 300},
  {"name": "ABEL", "points": 200}
]
```

Rules:

| Rule | Why |
|---|---|
| A name has 1 to 10 characters: ASCII letters, digits and spaces, not only spaces | The subject asks for "alphanumeric and spaces only"; Python's `isalnum()` would also accept letters such as `Á` |
| Points are whole numbers, 0 or more | The score never goes down; `true` and `1.5` are rejected even though Python treats `True` as an integer |
| Only the 10 best are kept, best first | The subject asks for a top 10 |
| On a tie, the older score stays above | Nobody loses a place to a score that is only equal |
| The same name can appear more than once | Each row is a game, not a player |

The game never stops because of this file:

| Case | What happens |
|---|---|
| No file yet | Empty table, no message: it is normal before the first game |
| The file cannot be read, is not JSON or is not a list | Empty table and a warning |
| One row is wrong | That row is left out with a warning; the others are kept |
| More than 10 rows, or not in order | The table is sorted again and cut to 10 |
| The file cannot be written | A warning, and the game goes on |
| The file exists but is not a highscore table (for example `config.json`) | It is never written over: a warning, and the table of this game is kept in memory only |

A broken file is never replaced, neither when the game starts nor when a
score is saved, so it can still be fixed by hand. The game only writes over
a file that is a list of scores. This keeps any other file safe, for
example the config, if `highscore_filename` points to it. A broken
highscore file has to be fixed or deleted by hand: the warning gives its
name.

The code is split in two: `pacman/highscore/ranking.py` has the rules
(pure functions, tested without files) and `pacman/highscore/store.py` is
the only module that reads or writes the file.

## Maze Generation

Mazes come from the A-Maze-ing package assigned to us,
`mazegenerator` 2.1.0. Its wheel is in `vendor/`, it is installed by
`make install` and it is used without any change. Only one module of the
game imports it, `pacman/maze/provider.py`, so a new version of the package
would only affect that file.

### How it is called

```python
generator = MazeGenerator(size=(cols, rows), perfect=False, seed=seed)
walls = generator.maze  # list[list[int]], indexed walls[row][col]
```

- `size` is (width, height), taken from the level in the config.
- `perfect=False` asks for a maze with loops, so the player has more than
  one way to escape from a ghost.
- `seed` is the `seed` of the config on the first level and a random one on
  the next levels (see *Configuration*).

### How the result is converted

Each number of the grid says which sides of a cell have a wall, one bit per
side: 1 north, 2 east, 4 south and 8 west. A cell with the four walls (15)
cannot be entered; these cells draw the "42" in the middle of the maze.

`GridBoard` (`pacman/maze/board.py`) turns the grid into a read-only board
that answers the only questions the game has: which cells can be walked on,
whether a step is possible, where the corners are and where the player
starts. The rest of the game never sees the wall bits as the generator
gives them.

On that board the game places the super-pacgums and the ghosts in the four
corners, the player on the open cell nearest to the centre (the centre
itself can be part of the "42"), and the pacgums in the corridors.

### What is checked

We do not trust the result blindly. A maze is accepted only if:

- it has the size that was asked for, and its values go from 0 to 15;
- two neighbouring cells agree about the wall between them;
- the four corners are open;
- every open cell can be reached from the start cell.

If the generator raises an exception or one of these checks fails, the game
tries again with the next seed (`seed + 1`), up to 3 times. After that it
shows an error screen, never a traceback.

### Two quirks of the package

- It prints its warnings with `print`. The output is captured and sent to
  the log.
- It reseeds the global `random` module. The game never uses that module:
  it always creates its own `random.Random` objects.

## Graphics Library and MLX Equivalence

The subject allows MLX "or a similar library", where **every function used
must have an equivalent in MLX**. We use **pygame** and limit ourselves to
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
| `mlx_png_file_to_image` (the image it returns is in the MLX image format) | `Surface.convert_alpha()` right after `load` | Only when loading, see below |
| `mlx_string_put` | `pygame.font.Font(None, SIZE).render(text, False, color)` + `blit` | One built-in font, one fixed size, no antialiasing |
| `mlx_key_hook` / `mlx_hook` (KeyPress) | `pygame.event.get()` → `KEYDOWN` | |
| Key codes of `mlx_key_hook` (keysyms) | `pygame.K_UP`, `pygame.K_DOWN`, `pygame.K_LEFT`, `pygame.K_RIGHT`, `pygame.K_RETURN`, `pygame.K_KP_ENTER`, `pygame.K_ESCAPE`, `pygame.K_BACKSPACE`; letters, digits and space by their code, `ord("a")` … `ord("z")`, `ord("0")` … `ord("9")`, `ord(" ")` | Only the keys the game uses. The code of a letter, a digit or the space is its ASCII code in pygame and in the X11 keysyms of MLX. `event.unicode` is not used: MLX has no equivalent |
| Event objects returned by the loop | `pygame.event.Event` | Type of the events read from `event.get` |
| `mlx_hook` (DestroyNotify, window cross) | `pygame.event.get()` → `QUIT` | |
| `mlx_loop_hook` + `mlx_loop` / `mlx_loop_exit` | Our own `while` loop calling the frame function / leaving the loop | |
| `mlx_do_sync` / `mlx_sync` | `pygame.display.flip()` | Show the finished frame |
| `mlx_get_screen_size` | `pygame.display.Info()` (`current_w`, `current_h`) | Read before opening the window |
| `mlx_do_key_autorepeatoff` / `on` | `pygame.key.set_repeat()` / `set_repeat(delay, interval)` | |
| `mlx_mouse_hide` / `mlx_mouse_show` | `pygame.mouse.set_visible(False / True)` | |

#### Why `Surface.convert_alpha()` is allowed

It is not a drawing feature. It is the second half of loading an image, and
`mlx_png_file_to_image` does both halves in one call.

- **In MiniLibX, a loaded PNG is already a window-ready image.**
  `mlx_png_file_to_image` does not return the bytes of the file: it creates
  an MLX image, as `mlx_new_image` does, fills it with the picture and keeps
  its transparency (`mlx_new_image` man page). MLX images use the pixel
  format reported by `mlx_get_data_addr`, `B8G8R8A8` or `A8R8G8B8`
  depending on the graphic server (`mlx.h`).
- **pygame does it in two steps.** `pygame.image.load` keeps the channel
  order of the file (R, G, B, A). `convert_alpha()` moves it to the channel
  order of the window (B, G, R, A on our machine) and keeps the alpha of
  each pixel. `load` followed by `convert_alpha()` is therefore the
  equivalent of `mlx_png_file_to_image`.
- **The picture does not change.** We compared the 59 images of the game
  before and after the conversion: no pixel is different. Nothing is
  scaled, rotated, blended or recoloured, and no transparency is added: only
  the one stored in the PNG file is used.
- **Why we need it.** Without it, pygame converts every image again each
  time it is drawn. On the biggest level (40x22, about 1,800 images per
  frame) a frame took 29.7 ms, too slow for 60 frames per second. Converting
  once, when the image is loaded, brought it down to 4.3 ms (measured with
  the dummy video driver of SDL).

It is used in a single place, `load_image` in
`pacman/ui/backend/pygame_backend.py`, once per image. This does not allow
`Surface.set_alpha` or blend flags, which change how an image is mixed with
what is behind it and stay forbidden.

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

Python 3.10+ with pygame. The code has type hints everywhere, Google-style
docstrings, and passes `flake8` and `mypy`.

**Game loop.** The rules always advance in steps of 1/60 of a second
(`pacman/ui/game_loop.py`). The time of each frame is accumulated and spent
in whole steps, and then the screen is drawn once, so the speed of the game
does not depend on how fast the computer draws. A very long frame is cut, so
nobody jumps through a wall or a ghost after a freeze of the window.

**Movement.** The player and the ghosts move on the maze grid, from the
centre of a cell to the centre of the next one (`GridMover`). A direction
asked a little before a corner is remembered and taken at the next opening,
and asking for the opposite direction turns back at once. The walls are
checked on the grid, not on the pixels.

**Ghosts.** Each time a ghost starts a step, it chooses the neighbour cell
that is closest to its target, without turning back unless it is in a dead
end. What changes between the four ghosts is only the target, given by a
*chase strategy* of its own (see *Ghosts*). While it is edible, a ghost
chooses the cell furthest from the player instead.

**Collisions.** The player and a ghost touch when their centres are less
than half a cell apart.

**Between rules and screen.** The screen never changes the state of the
game by itself. It sends the direction to `Session.update`, which returns
*events* (pacgum eaten, life lost, level won...), and it draws a *snapshot*,
a read-only copy of the state. This is why all the rules can be tested
without opening a window.

**Screens.** Each screen (menu, game, pause, name entry, message, error) is
a *scene*, and a small state machine (`SceneManager`) keeps the current one.

**Errors.** Each layer raises its own exception, all of them children of
`PacmanError`. The entry point prints them as one line. An unexpected error
inside a screen is logged and shown on an error screen. An image that is
missing or broken is a `BackendError`: if it is the background, not even
the error screen can be drawn, so the game stops with a one-line message.

**Tests.** `make test` runs the pytest suite. The graphics library is
replaced by a fake renderer, and some tests check the architecture itself:
for example, they fail if pygame is imported outside its adapter or if a
function without an MLX equivalent is used. GitHub Actions runs the lint and
the tests on every pull request.

## General Software Architecture

A layered architecture. Each layer only imports the ones below it:

```mermaid
flowchart TD
    main["pac-man.py<br/>entry point"] --> ui
    ui["ui<br/>screens, drawing, keyboard"] --> game
    game["game<br/>rules, ghosts, scoring"] --> maze
    ui --> config
    ui --> highscore
    ui --> maze
    game --> config["config<br/>load and validate"]
    maze["maze<br/>board and generator adapter"] --> shared
    highscore["highscore<br/>top 10 and its file"] --> shared
    config --> shared["shared<br/>Position, Direction, PacmanError"]
```

| Package | Content | Main classes and modules |
|---|---|---|
| `pacman/ui/` | Everything the player sees and types | `GameLoop`, `SceneManager`, the scenes, `GameView`, `Renderer` |
| `pacman/game/` | The rules, with no graphics | `Session`, `GridMover`, `Ghost`, `PacgumField`, `Lives`, `ScoreCounter` |
| `pacman/game/ai/` | How each ghost chases | `DirectChase`, `AmbushChase`, `ShyChase`, `UnpredictableChase` |
| `pacman/maze/` | The maze of a level | `GridBoard`, `MazeGeneratorProvider` |
| `pacman/config/` | The settings | `load_config`, `build_config`, `GameConfig` |
| `pacman/highscore/` | The best scores | `ranking.py` (rules), `store.py` (file) |
| `pacman/shared/` | Types used by every layer | `Position`, `Direction`, `PacmanError` |

### Main classes

The two external libraries, pygame and the maze generator, are behind an
interface (a Python `Protocol`): the game depends on the interface, and one
class, the *adapter*, implements it with the library.

```mermaid
classDiagram
    class Renderer {
        <<interface>>
    }
    class MazeProvider {
        <<interface>>
    }
    class Board {
        <<interface>>
    }
    class Scene {
        <<interface>>
    }
    class ChaseStrategy {
        <<interface>>
    }

    Renderer <|.. PygameRenderer
    MazeProvider <|.. MazeGeneratorProvider
    Board <|.. GridBoard
    MazeProvider ..> Board : builds

    GameLoop --> SceneManager
    GameLoop --> Renderer
    SceneManager --> Scene : current
    Scene <|.. MenuScene
    Scene <|.. PlayingScene
    Scene <|.. PauseScene
    Scene <|.. NameEntryScene
    Scene <|.. MessageScene
    Scene <|.. ErrorScene

    PlayingScene --> Session
    PlayingScene --> GameView
    GameView ..> Renderer : draws with

    Session --> MazeProvider
    Session --> Board
    Session *-- "1" GridMover : player
    Session *-- "4" Ghost
    Session *-- PacgumField
    Session *-- ScoreCounter
    Session *-- Lives
    Session *-- FrightenedTimer
    Session --> "4" ChaseStrategy
    Ghost *-- GridMover

    ChaseStrategy <|.. DirectChase
    ChaseStrategy <|.. AmbushChase
    ChaseStrategy <|.. ShyChase
    ChaseStrategy <|.. UnpredictableChase
```

## Project Management

We are two people and we worked with a Kanban board on GitHub Projects,
grouping the work in six milestones: setup, config and maze, game rules,
graphics and screens, ghosts with highscores and cheats, and packaging with
documentation.

- **One issue, one branch, one pull request.** Every change goes into `main`
  through a pull request, merged only when the lint and the tests pass.
- **Contracts first.** The interfaces between the layers were written before
  the code, so each of us could work on a different part at the same time.
- **Written decisions.** Design choices are recorded with the options we
  considered and the reason for the one we took.
- **Planned split.** We split the work by layers at the start. *jose-car*:
  tooling, config, maze adapter, game rules, ghosts, sprites and cheat mode.
  *amolina*: pygame backend, game loop and scenes, keyboard input, HUD,
  menus, highscores, end screens and packaging. Whoever was free took the
  next task.

The roadmap (with the risk analysis), the team organisation and the
decisions are in [`docs/project-management/`](docs/project-management/).

## Resources

### References

- [The Pac-Man Dossier](https://pacman.holenet.info/), Jamey Pittman: how
  the original arcade game works.
- [Understanding Pac-Man ghost behavior](https://gameinternals.com/understanding-pac-man-ghost-behavior),
  Chad Birch: the targets of the four ghosts.
- [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/),
  Glenn Fiedler: the fixed time step of the game loop.
- [Game Programming Patterns: State](https://gameprogrammingpatterns.com/state.html),
  Robert Nystrom: the state machine of the screens.
- [pygame documentation](https://www.pygame.org/docs/).
- [Python `typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol):
  the interfaces between the layers.
- [PEP 257](https://peps.python.org/pep-0257/) and the
  [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html):
  docstrings.
- [PyInstaller](https://pyinstaller.org/en/stable/) and the
  [itch.io app manifest](https://itch.io/docs/itch/integrating/manifest.html):
  packaging.

### How AI was used

Both of us worked with **Claude Code** (Anthropic) as a programming
assistant during the whole project.

| Task | How AI was used |
|---|---|
| Planning | Splitting the subject into milestones and issues, and listing risks |
| Design | Comparing options for the architecture and the rules; we chose, and the choice was written down |
| Code | Drafting code in every package of `pacman/`, which we read, tried and changed before merging it |
| Tests | Writing most of the pytest tests |
| Review | Looking for bugs and for broken rules of the subject |
| Documentation | Drafting the docstrings, this README and the project management documents |
| Sprites | Driving Adobe Illustrator for the first version of the artwork (see below) |

We asked the assistant to explain each change, because we have to be able to
explain and modify any part of the code. Everything it produced went through
the same lint, tests and pull requests as the rest.

### Game sprites

The images in `assets/sprites/` are original artwork for this project, made
with an AI agent driving Adobe Illustrator from specifications written for
this game, and reviewed by the team. The team then redesigned the player,
the ghosts and the pacgums by hand.

Every screen is drawn in three layers: the space background
(`background.png`), a shadow, and on top the maze or a panel with a dark
navy fill. The two panels (`panel_small.png`, `panel_large.png`) have their
shadow inside the image; the maze changes size with the level, so its
shadow is built from five pieces (`shadow_*.png`). The shadows are only the
transparency stored in the PNG files, and the game never scales an image
while it runs.

The two end screens and the highscores are whole images of the size of the
window (`screen_*.png`), with the title already drawn and an empty frame
where the game writes its text.
