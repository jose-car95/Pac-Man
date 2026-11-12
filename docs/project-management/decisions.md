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

- **Status:** Proposed
- **Context:** See [maze-generator-notes.md](../maze-generator-notes.md).
- **Decision:**
  - Minimum accepted level size 10x10 (smaller values are clamped);
    recommended at least 14x10 so the "42" pattern is drawn.
  - Player starts on the open cell nearest to the centre.
  - Level 1 uses the configured seed; next levels use a seed drawn by us
    (>= 1) so any maze can be reproduced.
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
