# Decisions

Lightweight ADRs (Architecture Decision Records): one entry per decision,
with its context, the options considered and why we chose one.
Status: **Proposed** (waiting for both of us) or **Accepted**.

---

## D-001 — Graphics library: MLX

- **Status:** Superseded by D-009 (2026-11-12)
- **Context:** The subject allows MLX "or similar", where every function
  used must have an MLX equivalent.
- **Options:** MLX (official 42 Python binding) / pygame limited to
  MLX-equivalent functions.
- **Decision:** MLX. No doubt about compliance during evaluation and we
  already used it in A-Maze-ing. All drawing goes through a `Renderer`
  port, so switching to another library only means writing a new adapter
  in `pacman/ui/backend/`.
- **Consequences:** Linux-only build; packaging risk (R-01) handled with an
  early spike.

## D-002 — Architecture: layers with ports and adapters at the edges

- **Status:** Accepted (2026-11-11)
- **Context:** Small game, two developers, logic must be testable without a
  window, and two external dependencies we do not control.
- **Options:** Simple layers / full hexagonal architecture / layers with
  ports only at the external boundaries.
- **Decision:** Layers `ui → game → maze, config, highscore`, with ports
  and adapters only for the graphics library (`Renderer`) and the maze
  generator (`MazeProvider`). Full hexagonal was discarded as
  over-engineering for this size.
- **Consequences:** `game/` never imports `ui/`; only the adapters import
  the graphics library and `mazegenerator`.

## D-003 — Level time limit reached

- **Status:** Accepted (2026-11-11)
- **Options:** Game over / restart the level / lose a life and restart.
- **Decision:** The player loses one life and the level restarts.
- **Why:** It penalises without ending the game abruptly, and reuses the
  existing life-lost flow.

## D-004 — Integration of the assigned maze generator

- **Status:** Accepted (2026-11-12)
- **Context:** See [maze-generator-notes.md](../maze-generator-notes.md).
  The generator breaks below 2 cells and does not draw the "42" pattern
  below 14x10.
- **Options (size):** minimum 10x10 (some levels without "42" and a console
  warning) / minimum 14x10.
- **Options (seed of random levels):** pass `seed=0` and let the generator
  pick one (unknown seed) / draw the seed ourselves and pass it.
- **Decision:**
  - Minimum level size **14x10**: smaller values are clamped to it and a
    warning is logged. The "42" is always drawn. The maximum size is
    decided in M3, once the cell size in pixels is known.
  - Player starts on the open cell nearest to the centre.
  - Level 1 uses the configured seed; next levels use a seed **drawn by
    us** (>= 1), shown in the log, so any maze can be reproduced.
  - Our code never uses the global `random` module.
  - After generating, validate the maze; retry with another seed a few
    times, then fail with a clean message.

## D-005 — Protecting `main` without branch protection

- **Status:** Accepted (2026-11-11)
- **Context:** Private repository on GitHub Free: branch protection,
  rulesets and code owners are not available.
- **Decision:** Protection by convention and local tooling: `pre-push` hook
  blocking `main`, Claude Code configured not to push to `main`, CI on
  every PR, merge only with CI green and squash merge. No `CODEOWNERS`.
- **Consequences:** A push can still be forced (`--no-verify`) in an
  emergency; discipline is shared.

## D-006 — Kanban and milestones, no sprints

- **Status:** Accepted (2026-11-11)
- **Context:** No deadline, one developer may join later.
- **Decision:** Kanban board (Backlog, Ready, In progress, In review, Done)
  and six milestones; planned vs. actual dates in
  [roadmap.md](roadmap.md).

## D-007 — Tooling: uv and vendored wheels

- **Status:** Accepted (2026-11-11)
- **Decision:** `uv` manages the virtual environment and the lock file.
  `mazegenerator` and `mlx` are vendored as wheels in `vendor/`.
  `make install` installs `mazegenerator` and pygame; `mlx` is an optional
  extra since D-009. The MLX wheel was renamed to its declared
  tag (`py3-none-any`) because 42's file name is not a valid wheel name
  (see `vendor/README.md`).

## D-008 — AI attribution

- **Status:** Accepted (2026-11-11)
- **Decision:** No AI attribution lines in commits, PRs or issues
  (disabled in `.claude/settings.json`, rejected by the `commit-msg` hook).
  How AI was used is documented once, in the README *Resources* section,
  as the subject requires.

## D-009 — Graphics library: pygame within MLX limits

- **Status:** Accepted (2026-11-12). Replaces D-001.
- **Context:** The team prefers pygame: easier to learn and debug, installs
  with pip/uv, and is well supported by PyInstaller for the itch.io build.
  The subject only allows functions with an MLX equivalent.
- **Decision:** Use pygame, restricted to the functions listed in the README
  section *Graphics Library and MLX Equivalence*, which also lists what is
  forbidden (sound, `pygame.draw`, `pygame.transform`, `pygame.time`, TTF
  fonts...). Only `pacman/ui/backend/` imports pygame.
- **How to switch back:** all drawing goes through the `Renderer` port.
  Writing `mlx_backend.py` with the same methods and running
  `uv sync --extra mlx` is enough; the MLX wheel stays in `vendor/`.
- **Consequences:** Less risk on packaging (R-01), more risk of using a
  forbidden function (R-04), covered by the table, the review checklist and
  automated tests.

## D-010 — Documentation format

- **Status:** Accepted (2026-11-12)
- **Context:** Evaluators read the repository on GitHub; we would like to
  browse the docs in Obsidian too, without configuring it.
- **Decision:** Plain Markdown only: normal links `[text](file.md)`, Mermaid
  code blocks for diagrams, images with relative links. No Obsidian-only
  syntax (`[[wikilinks]]`, callouts, highlights). The `.obsidian/` folder
  is ignored by git.

## D-011 — Shared layer for common types and base errors

- **Status:** Accepted (2026-11-12)
- **Context:** `Position`, `Direction` and the base exception are needed by
  every layer, but a layer may not import the ones above it (D-002).
- **Options:** Put them in `maze/` (the lowest layer) / a single
  `pacman/types.py` file / a `pacman/shared/` package.
- **Decision:** A `pacman/shared/` package with `types.py` (`Position`,
  `Direction`) and `errors.py` (`PacmanError`, the base of `ConfigError`,
  `MazeProviderError` and `HighscoreError`). Every layer may import it;
  it imports nothing from the rest of the project.
- **Consequences:** The dependency rule becomes
  `ui → game → maze, config, highscore → shared`. The package leaves room
  for more common code without making `maze/` own types used everywhere.

## D-012 — Contracts between layers as Protocols

- **Status:** Accepted (2026-11-12)
- **Context:** Layers must be testable with fakes and the graphics library
  must be replaceable (D-009).
- **Decision:** The contracts are `typing.Protocol` classes:
  `Board` and `MazeProvider` (`pacman/maze/contracts.py`), `GameSession`
  (`pacman/game/contracts.py`) and `Renderer`
  (`pacman/ui/backend/renderer.py`). Events are frozen dataclasses grouped
  in the `GameEvent` union (`pacman/game/events.py`). Grid cells are
  `Position(row, col)`; `Board` uses `rows` and `cols`. `Renderer` names are
  neutral, not copied from pygame or MLX, and use the top-left corner for
  `(x, y)`. The game uses its own `Key` enum, never library constants.
- **Consequences:** The real `Board` of the maze layer needs another name
  (it is not called `Board`). `Renderer` does not import pygame; only the
  adapters do. The `(x, y)` meaning of `draw_text` must be checked against
  MLX if we ever write that adapter.

## D-013 — Config file format: JSON with `#` comment lines

- **Status:** Accepted (2026-11-17)
- **Context:** The subject asks for JSON "with comments": lines starting with
  `#` must be ignored and other styles (C, C++) are optional. Standard JSON
  has no comments, so the file cannot be read directly with `json.load`.
- **Options:** Only `#` lines / also `//` and `/* */`.
- **Decision:** A comment is a line whose first non-space character is `#`.
  Before parsing, each comment line is replaced by an empty line, so the line
  numbers of the JSON errors match the file. Comments after a value on the
  same line are not supported. If the file is missing, unreadable, not UTF-8,
  not valid JSON or not a JSON object, the game cannot guess what the player
  wants: it prints one clear message and exits with code 1. Problems with
  single values are handled by D-014.
- **Consequences:** Simple and predictable. `//` is not supported because it
  can also appear inside a text (a URL) and telling both cases apart needs a
  real tokenizer. VS Code marks `config.json` as invalid JSON, so
  `.vscode/settings.json` turns the JSON validator off.

## D-014 — Config validation: defaults, clamping and ranges

- **Status:** Accepted (2026-11-17)
- **Context:** The subject says that on missing or invalid values the game
  must clamp to safe defaults, log a clear message and continue, and that
  unknown keys are ignored. The configuration will be changed during the
  defense.
- **Options (out of range):** move the value to the nearest limit / replace
  it by the default.
- **Decision:**
  - Missing key or wrong type: the default. A boolean is not an integer.
  - Out of range: the nearest limit, except `seed`, which goes back to its
    default (the generator treats 0 as "random", so a seed below 1 cannot be
    moved to a limit without surprising the player).
  - Ranges: `lives`, `points_per_*` 1 to 1000; `level_max_time` 10 to 1000
    seconds; `seed` 1 to 1000000; level `width` 14 to 40 and `height` 10 to 22
    (minimum from D-004).
  - Levels: the file levels come first and the default levels fill the
    missing positions up to 10. At most 100 are used. A bad level, or a bad
    `width` or `height`, is replaced by the value of the default level in the
    same position.
  - `highscore_filename` must be a plain file name (no `/`, `\`, `.` or
    `..`), so the game cannot write outside its folder.
  - The file uses `width` and `height`, as the subject does; the maze layer
    converts them to rows and columns (D-012).
- **Consequences:** Round limits keep the rules short. Python integers do
  not overflow, so the 1000 limits are for sensible values and for the HUD,
  not for safety. The maximum size 40x22 is provisional: it fits cells of 32
  pixels on a 1366x768 screen with room for a HUD, and it is revisited in M3
  when the cell size is known (D-004). The defaults are written only once, in
  `GameConfig`.

## D-015 — Logging for config warnings

- **Status:** Accepted (2026-11-17)
- **Context:** The subject says "log a clear message" but not with which
  tool.
- **Options:** `print` to standard error / return a list of warnings from the
  validation / the standard `logging` module.
- **Decision:** Use `logging`. Each module that reports something has its own
  `logger = logging.getLogger(__name__)`; `pac-man.py` configures it once, at
  `WARNING` level, printing `LEVEL: message` on standard error. A message
  names the key, the received value (shortened) and the value used instead.
- **Consequences:** Where and how messages are shown is decided in one place,
  and the tests read them with `caplog`. Every missing key logs one warning,
  so an almost empty file prints several lines; the missing keys can be
  moved to `INFO` if that is too noisy. The maze and highscore layers use the
  same logger.

## D-016 — `pacgum` as an optional config key

- **Status:** Accepted (2026-11-17), open to revision after the defense
  feedback.
- **Context:** The subject lists `pacgum : 42` among the suggested keys (the
  names are indicative), but sections VI.1 and VI.4 only say that pacgums go
  "in most corridors", without a quantity. What the key should mean is not
  clear, and the configuration can change during the defense.
- **Options:** Ignore it as an unknown key / support it as an optional key.
- **Decision:** `pacgum` is optional and means how many pacgums to place in
  each maze (1 to 1000). When it is not set, there is one pacgum in every
  corridor. A value of the wrong type is dropped with a warning; a value out
  of range is clamped. The validation reads it; the placement of the pacgums
  (issue #11) uses it.
- **Consequences:** This is our reading of the subject, not something it
  states. If it turns out to be wrong, only the placement rule changes. The
  default `config.json` does not set it.

## D-017 — `GridBoard`: our own model, validated on construction

- **Status:** Accepted (2026-11-17)
- **Context:** The game needs a maze it can query (`Board`) without
  depending on the shape of the external generator, which must stay
  untouched in `vendor/` and can be reinstalled at the peer review.
- **Options:** Use the generator's object directly / wrap it in a thin
  adapter / build our own `GridBoard` from its wall bits.
- **Decision:** `GridBoard` (`pacman/maze/board.py`) is built from a grid of
  wall bits (N=1, E=2, S=4, W=8; 15 is a closed cell, which is not
  walkable). It keeps an immutable copy of the grid and checks it when it
  is built, raising `MazeProviderError`: valid shape and values, open
  corners, neighbouring cells that agree about the wall between them, and
  every walkable cell reachable from the start cell (BFS). The start cell
  is the walkable cell nearest to the centre (squared distance); ties are
  broken by the lowest row and then the lowest column, so the same maze
  always gives the same cell.
- **Consequences:** The generator guarantees most of these checks today
  (see `maze-generator-notes.md`), so they are a safety net against a
  change of the generator, not part of the normal flow. The adapter of
  issue #7 only translates generator errors and checks that the size is the
  requested one; the model checks the shape of the maze itself.

## D-018 — Maze adapter: retry with the next seed, generator output to the log

- **Status:** Accepted (2026-11-17)
- **Context:** `mazegenerator` has no types, does not document what it
  raises, prints warnings with `print` and can return a maze that is not
  the size we asked for (a 1x1 request gives 2x2). Its result must never
  reach the game without being checked.
- **Options:** Fail at the first problem / retry with a random seed / retry
  with the next seed.
- **Decision:** `MazeGeneratorProvider` (`pacman/maze/provider.py`) is the
  only module that imports `mazegenerator`. It calls it with
  `size=(cols, rows)`, captures what it prints with `redirect_stdout` and
  sends it to the logger as warnings. Any exception becomes
  `MazeProviderError` (the original one is kept as the cause). The grid is
  checked by `GridBoard` (D-017) and the adapter only checks that the size
  is the requested one. On failure it retries with `seed + 1`, `seed + 2`,
  up to 3 attempts (`attempts` argument), and then raises
  `MazeProviderError`.
- **Consequences:** The same first seed always gives the same final maze,
  even after a retry, so a level is reproducible. The retries are not
  expected with the current generator (it always gave valid mazes in our
  tests); they protect us from a different version at the peer review. The
  adapter catches the generic `Exception` on purpose, because the package
  does not document its errors.

## D-019 — Packaging: one PyInstaller executable for Linux on itch.io

- **Status:** Accepted (2026-11-18)
- **Context:** The subject asks for a free, private build on a public
  platform and for the packaging script in the repository. Development and
  evaluation happen on Linux (the school computers).
- **Options:** One PyInstaller executable per system / Linux only / a web
  build with `pygbag`.
- **Decision:** Linux only, with PyInstaller in `--onefile` mode, published
  on itch.io as a zip that holds the executable and a `README.txt`. Windows
  and a web version are left out: PyInstaller cannot build for another
  system, and `pygbag` needs `pygame-ce` and changes the main loop.
- **Consequences:** The spike ([packaging-spike.md](packaging-spike.md))
  shows that it works. The real build and its upload are issues #25 and
  #26, and must be tested on a school computer. If the target changes, the
  build is repeated on the new system; the code does not change.

## D-020 — `GridMover`: one cell-to-cell movement for every entity

- **Status:** Accepted (2026-11-18)
- **Context:** The player (#10) and the ghosts (#20) move through the
  corridors in the same way, and the UI needs to know how far an entity is
  between two cells to draw it smoothly.
- **Options:** Free movement in pixels with collisions / a movement written
  inside the player / a reusable mover that goes from cell to cell.
- **Decision:** `GridMover` (`pacman/game/movement.py`) keeps the last cell,
  the direction and a `progress` from 0 to below 1 towards the next cell. It
  moves `speed` cells per second and asks the `Board` (`can_move`) before
  every step, so it cannot cross a wall. The direction asked for is
  remembered until it can be taken, and the opposite direction turns the
  entity back at once, keeping its place (`progress` becomes `1 - progress`).
  `update` returns the cells whose centre was crossed, in order.
- **Consequences:** Eating pacgums (#11) and collisions (#12) work with the
  cells that `update` returns. A long frame crosses several cells without
  skipping any. `GameSnapshot` does not carry the direction and the progress
  yet: it will be extended in #13, when the session builds it. The speed is
  a parameter and its value is chosen by the session.

## D-021 — Pacgums, score and frightened mode as separate pieces

- **Status:** Accepted (2026-11-19)
- **Context:** Issue #11 needs the dots of the maze, the score and the time
  the ghosts stay edible. The subject says that a level is won when all the
  pacgums are eaten, and that a super-pacgum makes the ghosts edible for "a
  short time" without saying how long.
- **Options:** One big class that does everything / small pieces that the
  game session connects.
- **Decision:** Three small pieces in `game/`. `PacgumField` places the
  pacgums on every walkable cell except the four corners and the start cell
  (or on `pacgum` of them, chosen with the `random.Random` it is given, in a
  fixed order so a seed always gives the same cells), puts the
  super-pacgums in the corners and returns the event of what `eat` finds.
  The level is cleared when no pacgum is left; the super-pacgums are not
  needed. `Score` adds the points of an event from the config and rejects
  negative points, so the score cannot go down. `FrightenedTimer` counts
  down `frightened_time`; eating another super-pacgum restarts it instead
  of adding time. `frightened_time` is a new config key: 8 seconds by
  default, from 1 to 60, clamped like the other values.
- **Consequences:** The pieces are tested alone and do not know each other.
  The session (#13) connects them: the cells reached by `GridMover` go to
  `eat`, the events go to `Score`, and a `SuperPacgumEaten` starts the
  timer. The ghosts (#20) only read `active`. The range of
  `frightened_time` is provisional and can change after playing the game.

## D-022 — Collisions by exact position, ghosts seen through a protocol

- **Status:** Accepted (2026-11-20)
- **Context:** Issue #12 needs to know when the player and a ghost meet,
  what happens to each, and when the game is over. Comparing cells is not
  enough: the player and a ghost that walk towards each other in a corridor
  can swap cells between two frames without ever sharing one. The ghosts
  (#20) do not exist yet.
- **Options:** Same cell only / same cell or swapped cells / distance
  between the exact positions.
- **Decision:** `GridMover.point` gives the exact place (`Point`, with
  decimals) and `GridMover.place` puts the entity on a cell, stopped and
  with no direction asked. `check_collisions` (`game/collisions.py`) says
  two entities touch when their distance is below `COLLISION_RADIUS`
  (0.5 cells, a parameter). It reads the ghosts through the `GhostBody`
  protocol (`point`, `cell`, `edible`), so it is tested with a fake ghost
  and #20 only has to follow the protocol. The ghosts are checked in
  order: an edible ghost gives a `GhostEaten`, and the check stops at the
  first ghost that is not edible, because the player starts again anyway.
  `Lives` returns `LifeLost` and, with no lives left, `GameOver` after it.
  Losing a life with none left raises `ValueError`.
- **Consequences:** The session (#13) calls `check_collisions` after every
  move, uses `place` to send the player to the start cell and `Score` for
  the points of `GhostEaten`. A very long frame could move an entity
  through another without a check in between, so the session must limit
  `dt`. Ghosts that must go back to their start cell after being eaten are
  handled by #20.

## D-023 — Game session and where the contracts live

- **Status:** Accepted (2026-11-23)
- **Context:** Issue #13 ties the pieces of the game together: movement,
  pacgums, score, frightened mode, collisions, lives, level timer, pause and
  the levels. The ghosts (#20) do not exist yet. Also, `GhostBody` was in
  `collisions.py`, but the session needs it too.
- **Options:** Wait for the ghosts before writing the session / write the
  session now and read the ghosts through `GhostBody`. For the protocol:
  leave it next to the collisions / move it to `game/contracts.py`.
- **Decision:**
  - `Session` (`game/session.py`) follows `GameSession`. Its `update` does,
    in order: move the player and eat what it reaches, tick the frightened
    timer, check the collisions, and then only one of these: a ghost hit
    (lose a life, player back to the start cell), the level is cleared
    (`LevelWon`, then the next level or `Victory`), or the level clock goes
    down (at 0 the player loses a life and the level starts again with the
    same seed). If a ghost hits the player in the same moment the last
    pacgum is eaten, the hit wins.
  - The score is applied to all the events of the update at the end.
  - Level 1 uses the seed of the config. The next ones use a seed drawn
    from a `random.Random(config.seed)` of the session, from 1 up (0 means
    "choose one yourself" for the generator, D-004), so a game can be
    reproduced.
  - `update` cuts `dt` to `MAX_DT` (0.05 s). With the player at 6 cells per
    second, two entities walking towards each other get at most 0.6 cells
    closer per update, less than the 1.0 cell wide area of a collision, so
    one check always lands inside it. In general, the two speeds added
    times `MAX_DT` must stay below twice the collision radius; the ghosts
    (#20) must respect that. This is exact for entities that meet head on
    in a corridor. At a right-angle crossing, a pass at almost the radius
    could fall between two checks, which is not noticeable on the screen.
  - The contract grows: `GameSnapshot` has `player_direction`,
    `player_progress` and `paused`, and `GameSession` has `pause` and
    `resume` (two calls, so pausing twice does not resume).
  - The protocols of a layer live in its `contracts.py`. A protocol can
    start next to the only module that uses it; when a second module needs
    it, it moves to `contracts.py`. `GhostBody` moved there.
- **Consequences:** The session can be played and tested without ghosts and
  without a window. #20 has to move the ghosts in `update` and decide how
  they read `Session.frightened`, which is public for that reason. The
  snapshot still gives the ghosts as cells only: #17 and #20 will need
  their exact place and whether they are edible. `PLAYER_SPEED` (6 cells
  per second) is a starting value to adjust when the game can be played.

## D-024 — Ghosts: states, movement and the chase strategy

- **Status:** Accepted (2026-11-23)
- **Context:** Issue #20 needs the ghosts that the subject describes: they
  move through the corridors, chase the player, run away when they can be
  eaten, and come back to their corner after an eaten. The session (#13)
  already reads them through `GhostBody`, and the personalities of the four
  ghosts come in #21.
- **Options:** Ghosts that move in pixels / ghosts that move with
  `GridMover`, as the player does. For the target: each ghost decides by
  itself / a strategy that only says where to go.
- **Decision:**
  - `Ghost` (`game/ghosts.py`) moves with a `GridMover`, like the player.
    Its states are `GhostState`: `CHASING`, `EDIBLE` and `EATEN`. Its
    `edible` and `in_play` are read from the state, so it follows
    `GhostBody`.
  - A ghost decides its way one cell ahead and keeps the decision until it
    gets there. It never goes back, except in a dead end. Among the best
    ways, a tie is decided with its own `random.Random`, never the global
    module. Chasing minimises the squared distance to the target, and
    running away maximises the distance to the player.
  - The mode changes when the frightened mode starts or ends. A ghost that
    comes back from being eaten is not edible until the next super-pacgum.
  - `eat()` sends the ghost to its corner at once, out of play, for
    `ghost_respawn_time` seconds (config key, 5 seconds by default). `reset()` puts every ghost back in its corner after a life is
    lost.
  - The target comes from a `ChaseStrategy` (`game/contracts.py`). The
    first one, `DirectChase` (`game/ai/direct.py`), goes to the player. #21
    adds one strategy per ghost, without changing `Ghost`.
  - `check_collisions` skips the ghosts that are not in play, so a ghost
    that waits in its corner cannot take a life.
  - The session creates four ghosts per level, one in each corner of the
    maze, and moves them in `update` after the player. The snapshot gives
    each ghost as `GhostView`: exact place and state.
  - Speeds: 5 cells per second chasing and 3 cells per second edible, as
    starting values. Together with the player's 6 cells per second, the
    rule of D-023 still holds: `(6 + 5) × MAX_DT = 0.55 < 1.0`.
- **Consequences:** The ghosts are tested alone and on a real 15×15 maze
  (no wall crossed, turns only in dead ends). The session tests use a
  fake board with sealed corners where the ghosts stay put, and a corridor
  where they reach the player. The chase is the simplest possible: the
  ghosts can all end up on the same path. #21 is where that is improved.
  The speeds are not tested in a real game yet.

## D-025 — One chase strategy per ghost

- **Status:** Accepted (2026-11-24)
- **Context:** Issue #21 gives each ghost its own way of chasing the player,
  as the arcade game did (Blinky, Pinky, Inky and Clyde). The subject leaves
  the behaviour open ("distance-based, random, etc."), and only asks for
  interchangeable strategies. A target can be outside the maze, and one
  strategy (Inky) needs the position of another ghost.
- **Options:** One strategy for all the ghosts / one strategy per ghost, all
  behind the same contract. For Inky: a random target / a deterministic
  target from Blinky's position. For targets outside the maze: leave them /
  move them to the edge.
- **Decision:**
  - `ChaseStrategy` (`game/contracts.py`) only answers "where do I want to
    go?". `Ghost` still finds the way. The strategies are in `game/ai/`:
    - Blinky, top-left: `DirectChase`, the cell of the player.
    - Pinky, top-right: `AmbushChase`, four cells ahead of the player in its
      direction (the player's cell if it is stopped).
    - Clyde, bottom-left: `ShyChase`, the player while it is more than 8
      cells away, and its own corner when it is closer.
    - Inky, bottom-right: `UnpredictableChase`, Blinky's cell reflected
      across a point two cells ahead of the player. It is deterministic,
      like the arcade game, so it is tested without a random seed.
  - Strategies that aim outside the maze move the target to the nearest
    cell of the edge. Inky reads Blinky at index 0 of the ghosts, which is
    the top-left corner, so the order of the corners is part of the rule.
  - The strategy only chooses the target. When a ghost is edible it runs
    away from the player, as decided in D-024, so no strategy is used then.
  - The arcade bug in Pinky's ambush (the target also shifted up and left)
    is not copied: the subject does not ask for it.
- **Consequences:** Each strategy is a small class with its own tests. The
  session gives each ghost its strategy in corner order. Changing a
  personality means changing one class, not `Ghost`. The four ghosts can
  still end up together when the player stands still, and the speeds are
  not yet tested in a real game.

## D-026 — Keep the way to a browser version open, without building it

- **Status:** Proposed (2026-11-24)
- **Context:** A browser version of the game (with `pygbag`) is possible but
  optional. It needs an async main loop, `pygame-ce`, and a different place
  to keep the highscores. The subject asks for a complete game first, and the
  project is presented on Linux (D-019). Windows builds are a late extra.
- **Options:** Build the web version now / leave it out / leave it possible
  and build it at the end. Switch to `pygame-ce` now / keep `pygame` until the
  web work starts.
- **Decision:**
  - The web version is the last step, after the subject is complete. Windows
    builds come after the web decision, and are made on a Windows machine.
  - Until then, keep these cheap choices so the web version does not force a
    rewrite:
    - `game/` reads no real time and no files. Time only arrives as `dt`.
    - The game loop lives in one place in `ui/`, so it can become async
      later (one `await` per frame).
    - Highscores go behind an interface, with a JSON file on desktop. Other
      code does not write `highscores.json` directly.
    - The config is loaded in one place, so a browser build can supply it
      without `sys.argv`.
  - Keep `pygame`, not `pygame-ce`, until the web work starts. The switch is
    small then: change the dependency in `pyproject.toml`, regenerate the
    lock, run the tests. Do not install both, because they share the
    `pygame` module.
  - Browser storage, when needed: localStorage or IndexedDB behind the same
    highscore interface. SQLite in the browser is possible, but it needs
    persistent storage underneath, which is more work than a top 10 needs.
- **Consequences:** The desktop build stays simple now. The web version can
  be added as a second entry point and a second storage adapter. Both need
  a decision of their own when the time comes.

## D-027 — Structure of the UI: scenes, factory and one bridge to the window

- **Status:** Accepted (2026-11-25)
- **Context:** Issue #15 added the game loop and the scenes. The first
  version had the scene contracts, an error screen and the state machine in
  one module (`scenes/base.py`), and the screen factory together with three
  screens (`scenes/screens.py`). The next issues (#16, #17, #18, #23) build
  on this layer and are shared by two developers.
- **Options:** Keep the two modules / one module per role, following the
  rule of D-023 for the contracts.
- **Decision:**
  - `scenes/contracts.py` holds the protocols (`Scene`, `Navigator`,
    `SceneFactory`). The concrete scenes only depend on these protocols and
    on `scenes/text.py`.
  - `scenes/manager.py` is the state machine. Any error of a scene is logged
    as one line, with the traceback only at the `DEBUG` level, and shown on
    `ErrorScene` (`scenes/error.py`) before the game closes.
  - One screen per module: `menu.py`, `message.py`, `playing.py`,
    `pause.py`. The placeholder of the name entry is removed until #23.
  - `scenes/factory.py` (`GameSceneFactory`) is the only scenes module that
    knows the concrete screens and `Session`. Screens are built when they
    are needed, not in advance, so the menu and the highscores can read
    fresh data when they are shown.
  - `scenes/text.py` writes lines of text one under the other, so the
    screens do not repeat pixel positions.
  - The pause screen pauses the session when it opens and resumes it when
    the player goes back: the whole pause is in one class.
  - `GameLoop` receives the three callbacks of the renderer (frame, key,
    quit). `app.py` only builds the pieces and connects them.
  - `backend/__init__.py` hides the pygame welcome message before any
    module imports pygame, and `BackendError` lives in `backend/errors.py`.
- **Consequences:** Each screen can be rewritten in its own file without
  touching the others. A new screen means a new module and one method in
  the factory. Planned next: a view that draws a `GameSnapshot` for #17, and
  the key mapping of `PlayingScene` moved to `ui/input.py` in #16.

## D-028 — Value types and helpers of the game layer in their own place

- **Status:** Accepted (2026-11-25)
- **Context:** A review of the project after D-027 found that
  `game/contracts.py` imported `GhostState` from `ghosts.py` and `Point`
  from `movement.py`, so the contracts depended on implementations and
  `ghosts.py` could not import its own contract without an import cycle.
  `squared_distance` lived in `ghosts.py` but was used by a strategy, the
  same edge clamp was written twice, the session knew the four
  personalities, and `Session.frightened` was still public although only
  the tests used it.
- **Options:** Leave it as it is / move each piece next to what it is.
- **Decision:**
  - `Point` moves to `shared/types.py`, next to `Position`: it is the same
    kind of value and both `game` and `ui` use it.
  - `GhostState` moves to `game/contracts.py`, because it is part of what
    the UI sees of a ghost (`GhostView`). The contracts now depend only on
    `shared`, `events` and `maze.contracts`.
  - `game/geometry.py` holds `squared_distance` and `clamp_to_board`. The
    ghosts and the strategies use it instead of each other.
  - `game/ai/roster.py` returns the strategy of each ghost in corner order,
    with the rule of D-025 written next to it. The session only imports
    the roster.
  - The frightened timer of the session is private. The UI reads the state
    of each ghost in `GhostView`; if it ever needs the time left, it is
    added to `GameSnapshot`. This closes the open point of D-023.
- **Consequences:** No behaviour changes. A test now checks that eating a
  super-pacgum starts the frightened mode in the session, which was not
  tested before.

## D-029 — Sprites: 24-pixel cells and one image per variant

- **Status:** Accepted (2026-11-25)
- **Context:** Issue #19. The renderer can only draw images and text, and
  `pygame.transform` is not allowed (MLX has no equivalent), so an image
  cannot be scaled, rotated or recoloured while the game runs. D-014 left
  the maximum level size to be checked once the cell size was known.
- **Options:** Cells of 24 or 32 pixels. Sprites drawn by hand, in Adobe
  Illustrator, or by our own script. A bitmap font or the default font.
- **Decision:**
  - A cell is **24x24 pixels**, and every sprite is that size. The biggest
    level (40x22) takes 960x528 pixels, so it fits a window of about
    1000x600 with room for the HUD. The window size changes in #17.
  - One wall tile for each combination of walls (`wall_00` to `wall_15`,
    the bits of `Wall`). The closed cell is filled, so the "42" shows.
  - One image per direction and per colour: player (4 directions, 3 mouth
    frames), 4 ghosts (4 directions), edible ghost, eyes, pacgum and
    super-pacgum. 48 files in `assets/sprites/`.
  - The game uses the set made with Adobe Illustrator. The editable file
    is `docs/sprites/pacman_sprites.ai`.
  - A second set drawn by `tools/generate_sprites.py` is kept in
    `docs/sprites/png_script/` for reference. The game does not use it.
  - Text uses the default font of the backend. A bitmap font of our own
    may be considered at the end.
- **Consequences:** The tests check what the code relies on: the 48 names,
  their size and transparency, and the lines of each wall tile, so the
  sprites can be edited and exported again safely. `GhostView` does not
  say where a ghost looks: #17 has to add it to choose its image.

## D-030 — Drawing the game: views that only read the snapshot

- **Status:** Accepted (2026-11-26)
- **Context:** Issue #17 draws the maze, the entities and the HUD. The
  renderer only draws images and text. `Board` does not give the walls of a
  cell, and `GhostView` did not say where a ghost looks. On the biggest
  level a frame draws about 1,800 images.
- **Options:** Draw inside the scenes / separate views. Add the walls to the
  `Board` contract / find them with `can_move`. Guess where a ghost looks
  from its movement / add it to `GhostView`. Keep the images as pygame
  loads them / convert them once with `convert_alpha()`.
- **Decision:**
  - `ui/views/` holds the pieces that only draw: `game_view.py` draws a
    `GameSnapshot`, `hud.py` the line above the maze, `sprite_names.py`
    chooses each image, `sprites.py` loads each image once, and `text.py`
    (moved from `scenes/`) writes lines. The scenes use the views, never
    the other way round.
  - `ui/layout.py` holds the sizes: cells of 24 px and a window of
    1000x640, with a strip of 96 px above the centred maze. (D-029 said
    about 1000x600; two lines of text need a taller window.)
  - The wall tile of a cell comes from `can_move` in the four directions,
    so the `Board` contract does not change. The tiles are found once for
    each maze.
  - `GhostView` has `facing`, the last direction of the ghost, which is
    never empty. The view remembers where the player looked last.
  - The color of a ghost comes from its place in the snapshot, which
    follows the order of the corners (D-025).
  - The pause line goes in the strip above the maze: no text covers the
    maze.
  - `Surface.convert_alpha()` is allowed, only when an image is loaded. It
    matches what `mlx_png_file_to_image` does, and it takes the biggest
    level from 29.7 to 4.3 ms per frame. The README explains why.
  - The boundary test also rejects methods of images and fonts that are not
    in the README table, such as `set_alpha`.
- **Consequences:** The game can be seen and played. The speeds and the
  level time can now be tested with the game in front of us; they are
  adjusted in a later issue.

## D-031 — Difficulty curve and level time

- **Status:** Accepted (2026-11-26)
- **Context:** Issue #58. After playing the game, it was too fast and too
  hard: level 1 could not be cleared.
- **Options:** A separate difficulty module / a function in `ghosts.py`.
  Player at 5.0, 4.5 or 4.0 cells per second. A level time that grows with
  the level / one time in the config file. Keep the maze sizes / make the
  first levels smaller.
- **Decision:**
  - The player moves at 4.0 cells per second on every level.
  - Chasing ghosts go from 2.5 cells per second on level 1 to 3.5 on level
    10, by the same amount on each level, and then stay at 3.5. Edible
    ghosts move at 2.0.
  - The rule is a private function of `ghosts.py`: only the ghosts use it.
    The session gives each ghost the number of its level.
  - A level lasts 240 seconds by default. The time is one value of the
    config file. With a player at 4.0, an estimated route over the biggest
    level takes about 194 s on average and 205 s at worst (30 mazes,
    always going to the nearest uncollected cell, no ghosts).
  - The first six default levels are smaller: level 1 goes from 15x15 to
    15x11. The last four do not change. Sizes are odd.
  - The difficulty comes from the size of the maze, the speed of the ghosts
    and the lives, which are not given back.
- **Consequences:** The player is faster than the ghosts on every one of
  the 10 default levels. The speeds are constants in the code, not config
  keys. The tests compute their timings from the speeds, so the values can
  be tuned. The rule of D-023 still holds: (4.0 + 3.5) × 0.05 is below 1.

## D-032 — Keyboard: the backend reports raw keys, the scenes give them meaning

- **Status:** Proposed (2026-11-30)
- **Context:** Issue #16 adds WASD to move the player. Until now the
  backend only knew the arrows, ENTER, ESC and BACKSPACE. Issue #23 will
  need the same letters as text, to type the player's name.
- **Options:**
  - The backend turns `K_w` into `Key.UP`: four lines, but the name entry
    could never tell W from the up arrow.
  - The backend reports `Key.W`, `Key.A`, `Key.S` and `Key.D` as their own
    keys, and the playing scene maps them to directions.
  - Add the whole alphabet, the digits and a `Key.char` property now.
- **Decision:**
  - The backend only translates pygame codes into `Key` members. It never
    decides what a key means. `Key.W`, `Key.A`, `Key.S` and `Key.D` are new
    members, each with its own value (`"w"`, `"a"`...), so they are not
    aliases of the arrows.
  - Each scene gives the keys their meaning. `DIRECTIONS` in `playing.py`
    maps both the arrows and WASD to a `Direction`.
  - Only the keys the game uses are added (YAGNI). The rest of the letters,
    the digits and the space come with #23.
  - New pygame names: `K_w`, `K_a`, `K_s`, `K_d`. MLX has the same keysyms,
    so the README table and the allowed list of the boundary test are
    updated.
- **Consequences:** Changing the movement keys touches only `DIRECTIONS`.
  A test checks that the letters are not aliases of the arrows. The
  `ui/input.py` module planned in D-027 is not created yet: a later slice of
  #16 decides where the key mapping of all the screens lives.

## D-033 — Key mapping of every screen in `ui/input.py`, one set per use

- **Status:** Proposed (2026-11-30)
- **Context:** Issue #16 asks for the key mapping in one place. Each scene
  had its own keys (`DIRECTIONS` in `playing.py`, `if key is Key.ESCAPE` in
  `pause.py`, `menu.py` and `message.py`), and ESC means a different thing
  on each screen: pause, resume, quit. D-027 planned `ui/input.py`; D-032
  left its shape open.
- **Options:**
  - Named sets of keys, one per use (`PAUSE_KEYS`, `RESUME_KEYS`...).
  - Generic actions (`UP`, `CONFIRM`, `BACK`...) and one table from key to
    action; each scene interprets the action.
  - Keep the keys in each scene and only document them in the README.
- **Decision:**
  - `pacman/ui/input.py` holds `DIRECTIONS` and one `frozenset` of keys for
    each thing a player can do on a screen. The scenes only ask
    `key in PAUSE_KEYS` and never name a `Key` member themselves.
  - One set per use, even when two uses share a key today (ESC pauses the
    game and resumes it), so each one can change alone.
  - Sets even for a single key, so every scene asks the same way and a
    second key is one more element.
  - ESC stays the pause key: no new key is added.
  - Generic actions were not chosen: with one `BACK` action, changing the
    pause key would also change how the menu quits.
- **Consequences:** Changing a key of the game is one line of `input.py`
  (plus the `Key` member and its pygame code if the key is new). A test
  fails if a scene names a `Key` member. Next in #16: the Pause Menu with
  the two options the subject asks for (*Resume*, *Return to the main
  menu*), chosen with the arrows or W/S and ENTER; ESC still resumes. The
  main menu stays in #18 and the end screens in #23.
- **Update (2026-12-01), Pause Menu:** `LEAVE_GAME_KEYS` is gone: ENTER
  in the pause now chooses the selected option. It is replaced by
  `MENU_UP_KEYS` (↑, W), `MENU_DOWN_KEYS` (↓, S) and `CHOOSE_KEYS`
  (ENTER); the selection wraps around. The whole menu is drawn on one line
  of the HUD (`PAUSED   > Resume     Main menu`), because the HUD only has
  room for two lines and no text may be written over the maze (the widest
  maze starts at x = 20). A centred list over the board, on a plain
  background, is possible later but changes existing tests, so it is
  agreed first.

## D-034 — Menus in a plain box over the board, the HUD for instructions

- **Status:** Proposed (2026-12-01). The `menu_box` tile is replaced by the
  9-piece panel of D-040; the rest still holds.
- **Context:** In #16 the pause menu went on one line of the HUD, because
  the HUD only has room for two lines and no text could be written over the
  maze. #18 adds a main menu with four options and an instructions screen,
  and a menu reads better as a vertical list. The `Renderer` port has no
  way to fill a rectangle, and `pygame.draw` and `pygame.transform` have no
  MLX equivalent.
- **Options (where):** keep menus in the HUD / a vertical list in the
  right column of the HUD / a box centred over the board / a taller window
  with a bigger HUD.
- **Options (plain background):** one PNG of the exact size of each box /
  one 24x24 tile repeated in a grid / a new `Renderer` method that creates a
  plain image in memory (allowed: `mlx_new_image` + filling it).
- **Decision:**
  - Interactive menus (the pause menu now, the main menu next) are drawn in
    a box centred in the window, over the board, with a plain dark grey
    background. The HUD is kept for the score line and for instructions of
    the game.
  - The background is the `menu_box` tile (24x24, `(32, 32, 32)`) repeated
    in a grid by `pacman/ui/views/menu_box.py`. It needs no change to the
    `Renderer` port and works for any size; drawing 36 to 64 tiles takes
    about 0.1 ms of the 16.7 ms of a frame.
  - The box is 10 tiles wide (fixed: the renderer cannot measure text) and
    as tall as its lines need, rounded up to whole tiles.
  - The look of the box comes only from its image, so it can be retouched
    later (a border, a shadow) with more tiles, without changing the
    scenes.
- **Consequences:** The test that kept the pause text above the maze now
  checks that each text is in the HUD or inside the box, and that the box
  is below the HUD and inside the window. A line longer than the box would
  come out of its right edge: the width is changed by hand if a menu needs
  it.

## D-035 — Highscores: rules of the table and a file that never stops the game

- **Status:** Proposed (2026-12-04)
- **Context:** The subject asks for a persistent top 10 with names of at
  most 10 "alphanumeric and spaces only" characters and non-negative
  scores, robust to file errors. It does not say what happens on a tie,
  whether a name can be empty or appear twice, which characters count as
  alphanumeric, nor what to do with a missing or broken file. D-026 asks
  for the highscores to sit "behind an interface".
- **Options (rules):** on a tie, the older or the newer score above /
  empty names allowed or not / ASCII or Unicode letters / one row per game
  or one per player (or asking for another name).
- **Options (errors):** raise `HighscoreError` / log a warning and go on
  with an empty table.
- **Decision:**
  - On a tie, the older score stays above: the sort is stable and the new
    score is added last. A tie with the 10th score does not enter.
  - A name has 1 to 10 ASCII letters, digits or spaces, and not only
    spaces. `str.isalnum()` is not used: it accepts letters such as `Á`.
  - The same name can appear several times: the table holds the 10 best
    games, not the 10 best players.
  - The file is a JSON list of `{"name", "points"}` rows, kept in the
    folder the game is run from. A missing file is an empty table with no
    message; a file that cannot be read or is not a list is an empty table
    and a warning; a wrong row is left out with a warning; a failed save
    is a warning. Nothing is raised, so `HighscoreError` is not used.
  - The table is loaded once in `pacman/ui/app.py` and given to the scene
    factory.
  - D-026 is met without a `Protocol`: `pacman/highscore/store.py` is the
    only module that reads or writes the file. A second storage (browser)
    would add the interface then.
- **Consequences:** A broken file is only replaced at the next save, so it
  can still be fixed by hand. The check that rejects `True` as an integer
  is also in `pacman/config/validator.py`; it moves to `shared/` if a third
  copy is needed.

## D-036 — Random mazes after the first level, and their seeds in the log

- **Status:** Proposed (2026-12-09)
- **Context:** Issue #64. The subject asks for a fixed seed on the first
  level and a randomly generated maze on each next level. D-004 said the
  seeds of the next levels would be drawn by us and shown in the log, and
  D-023 drew them from a `random.Random(config.seed)`. So, with one config,
  levels 2 to 10 were the same in every game, and nothing was logged. The
  seeds also went up to 2**31, but the config only accepts 1 to 1,000,000,
  so a seed could not be written back in the config.
- **Options:**
  - Keep the seeds reproducible from the config and change the README.
  - Draw the seeds from a `random.Random()` with no seed: different in each
    game, and still an instance of our own.
  - The same, but with seeds up to 2**31 as before.
- **Decision:**
  - Level 1 uses the `seed` of the config.
  - The seeds of the next levels come from `level_seeds`, a
    `random.Random()` with no seed. `Session` creates it, and a test can
    give its own. `self._rng`, seeded from the config, stays for the
    pacgums and the ghosts.
  - The seeds are drawn from 1 to 999,999, so any of them can be written
    as `seed` in the config.
  - Each level writes `level N: maze seed S, size WxH` in the log at
    `INFO`, also when it restarts after the time ran out. `pac-man.py` sets
    the `pacman` logger to `INFO` so the message is shown.
  - The size is in the message because a maze depends on its seed and its
    size. To play it again: write the seed in `seed` and the size as the
    first item of `levels`.
- **Consequences:** Two games with the same config differ from level 2 on.
  Only the maze can be played again, not the movement of the ghosts. A
  level restarted by the clock keeps its maze. This replaces the way the
  seeds of the next levels were drawn in D-004 and D-023. The test of
  `Session` that compared two runs now gives the same source of seeds.

## D-037 — End screens: the player always types a name, read from key codes

- **Status:** Proposed (2026-12-09)
- **Context:** Issue #23. After game over or victory the subject asks for
  the final score and a way to enter the player's name for the
  highscores. The backend only gives raw keys (D-032), and every function
  we use from pygame needs an equivalent in MLX. pygame's `event.unicode`
  has none: MLX only reports a key code (an X11 keysym).
- **Options:**
  - Choose the letters with the arrows, one by one, as in old arcades.
  - Type with the keyboard, reading `event.unicode`.
  - Type with the keyboard, reading only the key code.
- **Decision:**
  - The name is always asked, even if the score does not enter the top 10:
    `add_score` already drops it, and the rule is simpler. `qualifies` is
    removed from `ranking.py`.
  - `Key` gets SPACE, A to Z and N0 to N9, and is marked `@unique` so two
    keys can never be the same member by mistake. The pygame adapter maps
    `ord(character)` to `Key(character)`: letters, digits and space have
    their ASCII value as key code in pygame and in X11, so an MLX adapter
    can use the same table.
  - `NameEntryScene` shows the title, the score and the name with a `_`
    cursor. Letters are written in capitals, up to 10 characters.
    BACKSPACE deletes, ENTER saves if `is_valid_name` accepts the name
    (trailing spaces removed), ESC goes back to the menu without saving.
  - `SceneFactory.save_score` adds the score, writes the file with
    `save_scores` and returns the highscores screen.
- **Consequences:** WASD keys are letters on this screen, not moves. Only
  ASCII letters, digits and space can be typed, as `is_valid_name` already
  required. Saving with cheats on is left for #24.

## D-038 — Cheat mode: always on, number keys, and no highscore after cheating

- **Status:** Proposed (2026-12-10)
- **Context:** Issue #24. The subject asks for a cheat mode that helps the
  reviewer test all the features of the game easily, and suggests
  invincibility, level skip, ghost freeze, extra lives and a faster player.
  D-037 left saving a score after cheating for this issue.
- **Options:**
  - Turn the cheats on with a key or a setting first / always available.
  - Letters / the number keys, which no screen of the game uses.
  - Save the score of a cheated game / do not save it / save it only if
    the cheat was not a level skip.
  - A cheated game is marked by the game / by the screen.
- **Decision:**
  - The cheats are always available, with no setting and no first step. A
    reviewer presses the key.
  - Number keys `1` to `6`: invincible, skip level, freeze, extra life,
    fast and through walls (a sixth one, to reach any pacgum). `Key` already
    had the digits (D-037); the key of each cheat is in `CHEAT_KEYS` in
    `ui/input.py`. They are digits on the name screen, and cheats in a game.
  - `GameSession.use_cheat(cheat)` is the only way in. Invincible, freeze,
    fast and through walls are turned on and off; skipping a level and
    getting a life happen once. A level is skipped on the next update, so
    its events (`LevelWon`, `Victory`) come out of `update` like any other.
  - Invincible only stops the loss of a life by a ghost. The clock still
    costs one, and edible ghosts can still be eaten. Frozen ghosts can
    still hit the player.
  - The snapshot has `cheats` (what is on) and `cheated` (a cheat was used,
    even if it is off now). A game with `cheated` is not saved in the
    highscores: the end screen shows the title and the score, without a
    name and with a note. The reviewer can still see *Victory* with key `2`
    on every level, and test the highscores by losing a game without
    cheats, or by deleting the file.
  - The HUD writes the cheats that are on, or `CHEATS USED` if none is on
    but one was used. The *Instructions* screen builds its list of cheats
    from `CHEAT_KEYS`.
  - Through walls is `GridMover.through_walls`: the step is allowed to any
    walkable cell next to the current one. The player never leaves the maze
    and never stops inside a wall, because it always goes from the centre of
    a cell to the centre of the next one.
  - With the fast player, the rule of D-023 still holds: (4.0 * 1.5 + 3.5)
    * 0.05 is below 1.
- **Consequences:** The ranking cannot be filled with cheated games. The
  *Instructions* screen lost its "CONTROLS" title to make room for the
  cheats (the window has room for 14 lines). `SceneFactory.finished` has a
  third parameter, `cheated`. The package `README.txt` lists the cheats.

## D-039 — Centred text with an approximate width

- **Status:** Proposed (2026-12-10)
- **Context:** Issue #70 centres the titles and the text of the menus and
  of the screens of text. Centring needs the width of a text. pygame can
  measure it (`Font.size`), but that function is not in the table of
  functions with an MLX equivalent, and MiniLibX has no way to measure a
  text.
- **Options:** add `text_width` to the `Renderer` port (pygame `Font.size`;
  in MLX, characters times the width of its fixed-width font) / guess the
  width from the number of characters.
- **Decision:**
  - The width is guessed: `len(text) * CHARACTER_WIDTH`, with
    `CHARACTER_WIDTH = 11` in `pacman/ui/views/text.py`. Measured on the
    default font at size 24, a capital letter takes 10.7 px on average; on
    the real titles the error is at most 9 px, so a centred title is off
    by 4 or 5 px.
  - `centered_x(text, left, width)` centres one line. `block_x(lines, left,
    width)` centres a block by its longest line, and every line of the
    block starts there, so a list keeps a straight left edge.
  - Titles are centred alone. Menu options, highscore rows and the
    instructions are centred as one block. Help lines (the keys of a
    screen) go at the bottom left, with `draw_help`.
- **Consequences:** No change to the `Renderer` port and nothing to
  discuss for MLX, where the font has a fixed width and the guess would be
  exact. If the font changes, only `CHARACTER_WIDTH` changes.

## D-040 — Space background, HUD bar and a 9-piece panel for the menus

- **Status:** Proposed (2026-12-10)
- **Context:** Issue #70 polishes the look before the build goes to
  itch.io (#26). The menus were a plain grey box over a black window. The
  images cannot be scaled at runtime (`pygame.transform` has no MLX
  equivalent), and the boxes change size: the name entry adds a line for
  its error, and the menus have 3 or 5 lines.
- **Options (panel):** one picture per screen / one 24x24 tile repeated (as
  in D-034) / 9 pieces of 24x24: corners, edges and centre.
- **Decision:**
  - `assets/sprites/menu_background.png` (1000 x 640) is drawn at (0, 0)
    behind the main menu and the game, so the pause shows it too.
    `assets/sprites/hud_background.png` (1000 x 96) is drawn over it, behind
    the text of the HUD. Both are drawn by `pacman/ui/views/background.py`.
  - The menu box (main menu, pause, name entry) is built from 9 pieces,
    `panel_top_left` to `panel_bottom_right` and `panel_center`, each one
    cell (24 x 24). `panel_tile` in `pacman/ui/views/sprite_names.py` names
    the piece of each tile, so the box can have any size in whole tiles.
  - The art is fully opaque except outside the rounded corners: it is not
    yet checked that MiniLibX blends partial alpha.
  - The art follows a written contract (sizes, format, safe areas for the
    text). `tests/test_sprites.py` checks every size against
    `pacman/ui/layout.py`, so a wrong export fails `make test`.
- **Consequences:** `menu_box.png` is gone. If the cell size or the window
  changes, the panel pieces and the backgrounds must be exported again at
  the new size. The name entry, the instructions and the highscores keep a
  black background for now. The images were made with an AI agent and keep
  its C2PA metadata; this is listed in the README *Resources* section.

## D-041 — Own background and big title for each end screen

- **Status:** Proposed (2026-12-10)
- **Context:** The end screens (GAME OVER and VICTORY) were a black window
  with the title written in the box, in the same font and size as every
  other text. The game has one font at one size (MLX has no other), so a
  bigger title cannot be written: it has to be an image. Images cannot be
  scaled at runtime either (D-040), so each one is drawn at its final size.
- **Options (title):** written in the box as before / drawn inside the
  background / a separate PNG with transparency over the background.
- **Decision:**
  - Each ending has a background of the whole window (1480 x 900) and a
    big title, both PNG files of `assets/sprites/`:
    `end_background_gameover` and `title_game_over` (a black hole, as in the
    42 Blackhole), `end_background_victory` and `title_victory` (a
    "VALIDATED" seal with 125, confetti and Pac-Man). The art is pixel art
    with hard edges and no partial alpha; the "42" is our own lettering.
  - `end_art_names` in `pacman/ui/views/sprite_names.py` gives the two names
    of a title (``"GAME OVER"`` or ``"VICTORY"``), or None for any other
    text. `draw_end_art` in `pacman/ui/views/end_screen.py` draws the
    background and then the title, centred with the width of its file.
  - `NameEntryScene` and `MessageScene` (the screen of a game with cheats)
    call it first. With art, the box under it only has the score and the
    name; the box is lower (`BOX_TOP`) so it does not cover the picture, and
    `draw_menu_box` takes a `top` and a number of `columns` for that.
    Without art (another title), the screens look as before.
  - `tests/test_sprites.py` checks the size of the four files, and
    `tests/test_end_screen.py` checks that the widths used to centre the
    titles are the widths of the files.
- **Consequences:** If a title is redrawn with another width, `TITLE_WIDTHS`
  changes with it (a test fails otherwise). Nothing changes in `game/` nor
  in the `Renderer` port. This replaces the black background that D-040
  left on the name entry; the instructions and the highscores keep it.
