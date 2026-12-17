# Roadmap

We worked with a Kanban board on GitHub Projects (Backlog → Ready → In
progress → In review → Done) and six milestones, without sprints
(decision D-006). There was no external deadline, so no end dates were
planned: what we planned was the **order** of the milestones and the
**split of the tasks**. This page shows that plan, what really happened,
and the risks we watched.

## Timeline

The project started on 2026-11-11. Each bar goes from the first to the last
issue closed in the milestone.

```mermaid
gantt
    title Milestones (actual dates)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    M0 Bootstrap                  :done, m0, 2026-11-11, 2026-11-12
    M1 Config and maze            :done, m1, 2026-11-12, 2026-11-18
    M2 Game logic                 :done, m2, 2026-11-18, 2026-11-23
    M4 Ghosts, highscores, cheats :done, m4, 2026-11-23, 2026-12-09
    M3 Rendering and scenes       :done, m3, 2026-11-24, 2026-12-10
    M5 Packaging and docs         :active, m5, 2026-12-09, 2026-12-12
```

| Milestone | Goal | Planned order | Finished | Notes |
|---|---|---|---|---|
| M0 Bootstrap | Repository, tooling, contracts between layers | 1 | 2026-11-12 | |
| M1 Config and maze | Config loader, maze adapter, Board, tests | 2 | 2026-11-18 | Packaging spike done here, as planned, to test the riskiest part early |
| M2 Game logic | Playable rules without graphics, fully tested | 3 | 2026-11-23 | |
| M3 Rendering and scenes | pygame backend, game loop, menus, HUD, pause | 4 | 2026-12-10 | Main work done on 2026-12-02; the visual polish (#70) came later |
| M4 Ghosts, highscores, cheats | Ghost AI, persistent top 10, cheat mode | 5 | 2026-12-09 | The ghosts were done before M3: they only need the game layer |
| M5 Packaging and docs | PyInstaller build on itch.io, README, project docs | 6 | open | |

**Planned vs. actual.** The order changed once: M3 and M4 ran at the same
time. Because the contracts between the layers were written first (M0), the
ghost AI could be built and tested without any graphics while the screens
were being made.

## Tasks per milestone

All the issues were created on 2026-11-12, at the start of the project, and
each one got the label `owner:jose` or `owner:abel` with its **planned
owner**: the initial split of the work, by layer (see [team.md](team.md)).
The issues added later got their owner when they were created.

### M0 Bootstrap

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #2 | Simplify PR template and finish GitHub setup script | José | 2026-11-12 |
| #3 | Define the contracts between layers | José | 2026-11-12 |
| #30 | Accept decision D-004 and name the task owners | José | 2026-11-12 |
| #32 | Switch the graphics library to pygame | José | 2026-11-12 |
| #35 | Add the subject PDFs and VS Code settings | José | 2026-11-12 |

### M1 Config and maze

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #4 | Load the JSON config file with comments | José | 2026-11-13 |
| #5 | Validate values with defaults and clamping | José | 2026-11-17 |
| #6 | Board model | José | 2026-11-17 |
| #7 | Adapter for the assigned mazegenerator package | José | 2026-11-17 |
| #8 | Packaging spike: empty pygame window on itch.io | Abel | 2026-11-18 |
| #9 | Run the CI workflow on every pull request | José | 2026-11-17 |
| #40 | Record the config decisions (D-013 to D-016) | José | 2026-11-17 |

### M2 Game logic

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #10 | Player movement | José | 2026-11-18 |
| #11 | Pacgums, super-pacgums and scoring | José | 2026-11-19 |
| #12 | Lives and collisions | José | 2026-11-20 |
| #13 | Game session and level flow | José | 2026-11-23 |

### M3 Rendering and scenes

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #14 | Pygame renderer adapter | Abel | 2026-11-24 |
| #15 | Game loop and scene manager | Abel | 2026-11-25 |
| #16 | Keyboard input | Abel | 2026-12-01 |
| #17 | Draw the maze, entities and HUD | Abel | 2026-11-26 |
| #18 | Main menu, instructions and pause screens | Abel | 2026-12-02 |
| #19 | Sprites and font assets | José | 2026-11-25 |
| #70 | Visual polish of the menus | Abel | 2026-12-10 |

### M4 Ghosts, highscores, cheats

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #20 | Ghost states and movement | José | 2026-11-23 |
| #21 | One chase strategy per ghost | José | 2026-11-23 |
| #22 | Persistent top 10 | Abel | 2026-12-04 |
| #23 | Game over, victory, name entry and highscores screens | Abel | 2026-12-09 |
| #24 | Cheat mode | José | 2026-12-09 |

### M5 Packaging and docs

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #25 | PyInstaller spec and build script | Abel | 2026-12-09 |
| #26 | Publish the game on itch.io | Abel | 2026-12-11 |
| #27 | Complete the README | Both | 2026-12-10 |
| #28 | Project management evidence | Both | open |
| #79 | Clean references and simplify before the defense | Abel | open |

### Added during the project

| Issue | Task | Initial owner | Closed |
|---|---|---|---|
| #54 | Move value types and helpers to their place | José | 2026-11-25 |
| #58 | Difficulty curve and level time | José | 2026-11-26 |
| #60 | Restyle the game sprites | José | 2026-11-30 |
| #64 | Random mazes after the first level | José | 2026-12-09 |
| #74 | Bigger maze cells | José | 2026-12-10 |
## Risks

The risks we identified at the start, and what happened with them.
Probability and impact: Low / Medium / High.

| ID | Risk | Prob. | Impact | Mitigation | Outcome |
|---|---|---|---|---|---|
| R-01 | Packaging with PyInstaller for itch.io fails | Low | High | Early spike in M1: an empty pygame window packaged and uploaded to itch.io (#8) | The spike worked on 2026-11-18; the real build (#25) and its upload (#26) followed the same recipe. Installed from itch.io (itch app and browser zip) it starts and plays on a developer's Linux machine (2026-12-11); the school computers are still to check |
| R-02 | The assigned maze generator misbehaves (tiny sizes, "42" pattern, global `random`) | High | Medium | One adapter that validates every maze and retries with the next seed (D-004, D-018); our code never uses the global `random` | Handled: the game never receives an invalid maze |
| R-03 | A new version of the generator changes its interface | Low | Medium | Only one module imports it; its tests fail at once if the interface changes | Did not happen |
| R-04 | Using a pygame function with no MLX equivalent | Medium | High | Table of allowed functions in the README; only `pacman/ui/backend/` imports pygame; review checklist; tests | Handled: images are prepared before the game, never scaled while it runs |
| R-05 | A traceback reaches the player during the defense | Medium | High | Own errors per layer, a global `try/except` in the entry point and an error screen | Handled, with tests for bad configs and files |
| R-06 | One of us cannot explain part of the code (recode) | Medium | High | Every change explained in its pull request; docstrings everywhere | Ongoing until the defense |
| R-07 | Copyrighted sprites or fonts on a public platform | Low | Medium | Our own sprites and the default font of pygame | Handled |
