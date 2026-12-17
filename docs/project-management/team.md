# Team organisation

How the two of us organised the work: who planned to do what, the tools we
used, how we made decisions, how we handled issues and bugs, and the
problems we found on the way.

## Members

| Name | Login | Planned focus |
|---|---|---|
| José | jose-car | Tooling, configuration, maze adapter and `Board`, game rules, ghost AI, sprites |
| Abel | amolina | pygame backend, game loop and scenes, keyboard input, HUD, menus, highscores, packaging |

The split follows the layers of the architecture: José started from the
bottom (configuration, maze, rules) and Abel from the top (window, screens,
packaging). The task list of each milestone, with the planned owner of each
issue, is in [roadmap.md](roadmap.md#tasks-per-milestone).

The split was a **starting point, not ownership**. Whoever was free took
the next issue in **Ready**, assigned it to themselves and moved it to
**In progress**. That way nobody waited for the other, and two people never
worked on the same issue at the same time.

Two things made this possible:

- **Contracts first.** In M0 we wrote the interfaces between the layers
  (`Renderer`, `MazeProvider`, the game session and its events) as Python
  protocols (D-012). After that, each layer could be built and tested on its
  own, with fakes in place of the others.
- **Every change is explained.** The defense includes a recode, so each
  pull request says what changes and why, and both of us can follow it.

## Tools

| Tool | What we used it for |
|---|---|
| GitHub Issues | One issue per task, written from a template (feature, bug or task) with acceptance criteria |
| Labels | `type:` (feature, bug, task), `area:` (config, maze, game, ai, ui, highscore, packaging, docs), `priority:` and `owner:` |
| Milestones | Six stages of the project, from M0 to M5 ([roadmap.md](roadmap.md)) |
| GitHub Projects | Kanban board: Backlog → Ready → In progress → In review → Done |
| GitHub Actions | Lint (`flake8`, `mypy`) and tests (`pytest`) on every pull request |
| Git hooks | `commit-msg` checks the commit format; `pre-push` blocks pushes to `main` |
| Makefile and uv | The same commands for both of us: `make install`, `run`, `lint`, `test`, `build` |
| Claude Code | Shared rules in `CLAUDE.md` and commands for the workflow (see the README, *Resources*) |

## Workflow

One issue → one branch → one pull request.

1. Take an issue from **Ready** and create its branch:
   `<type>/<issue>-<short-description>`, for example
   `feat/12-config-loader`.
2. Commit with Conventional Commits and the layer as scope:
   `feat(maze): add board validation`.
3. Open a pull request with the template. It closes its issue
   (`Closes #12`) and explains what changes and why.
4. The CI must be green before merging.
5. Merge with **Squash and merge**: each issue becomes one commit in
   `main`.

`main` only changes through pull requests. The repository is private on
GitHub Free, which cannot enforce branch protection, so a `pre-push` hook
blocks direct pushes (D-005).

## How decisions were made

- **Small decisions** (a name, the shape of a function) were made in the
  discussion of the pull request.
- **Design or process decisions** were written in
  [decisions.md](decisions.md): the context, the options we considered,
  the one we chose and why. An entry starts as *Proposed* and becomes
  *Accepted* when both of us agree. When a later decision replaces an
  earlier one, the old entry stays and says which one replaces it.
- Things that needed both of us were talked over in a call, and written
  down afterwards in the issue, the pull request or `decisions.md`.

## How issues and bugs were handled

- **New work** found during a task became a new issue in **Backlog**
  instead of growing the current pull request. Examples: the difficulty
  curve (#58) and the bigger maze cells (#74).
- **A bug** became an issue with the `type:bug` label, a description of the
  problem and its acceptance criteria. It was fixed in its own `fix/`
  branch, with tests for the fixed behaviour. Example: #64, every game
  showed the same mazes.

## Quality

- Automated tests for every layer with `pytest`: rules, configuration,
  maze, highscores, and the screens with a fake renderer.
- `flake8` and `mypy` clean, checked by the CI on every pull request.
- Before merging a change to the screens, we ran the game and checked it.
- The package is built with `make build` and run from its zip. The early
  spike (#8) was also run on a clean environment, without Python.

## Blocking points and conflicts

| Date | What happened | How it was solved |
|---|---|---|
| 2026-11-11 | GitHub Free cannot protect `main` in a private repository | A `pre-push` hook that blocks direct pushes, and pull requests for everything (D-005) |
| 2026-11-12 | MLX was the first choice, but it made packaging for itch.io risky | pygame, limited to functions that have an equivalent in MLX, behind the `Renderer` port so MLX can come back with one new file (D-009) |
| 2026-11-17 | The assigned maze generator breaks with tiny sizes, leaves out the "42" pattern below 14x10, reseeds the global `random` and prints to the terminal | An adapter that checks every maze and retries with the next seed, minimum maze sizes in the config, our own `random.Random` objects, and the generator output sent to the log (D-004, D-018) |
| 2026-12-04 | Every game showed the same mazes after the first level | Random seeds after level 1, each one written in the log so a maze can be repeated (#64, D-036) |
| 2026-12-10 | MLX cannot measure the width of a text, so text could not be centred exactly | An approximate width per character, measured on the font we use (D-039) |
| 2026-12-10 | The maze cells were made bigger (#74) while the visual polish of the menus (#70) was open: the two branches had conflicts | `main` merged into the polish branch, the conflicts solved together and its images resized to the new cell size before the merge |
| 2026-12-10 | After the resize, the game stopped on the menu because one image was missing | The game showed a clear error instead of a traceback. The image was restored; the sprite tests check that every image the game uses exists |
