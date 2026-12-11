# Acceptance test plan

Manual tests run on the packaged game before each milestone closes and
before the defense. Status: ⬜ not run, ✅ pass, ❌ fail (link the bug issue).

## Launch and configuration

| ID | Test | Expected | Status |
|---|---|---|---|
| AT-01 | `python3 pac-man.py` (no argument) | Usage message, no traceback | ⬜ |
| AT-02 | Two arguments | Usage message, no traceback | ⬜ |
| AT-03 | Missing config file | Clear error, no traceback | ⬜ |
| AT-04 | Invalid JSON | Clear error, no traceback | ⬜ |
| AT-05 | Comment lines starting with `#` | Ignored | ⬜ |
| AT-06 | Invalid or missing value | Default used, message logged, game runs | ⬜ |
| AT-07 | Unknown key | Ignored | ⬜ |

## Maze and levels

| ID | Test | Expected | Status |
|---|---|---|---|
| AT-10 | Level 1 twice with the same seed | Same maze | ⬜ |
| AT-11 | Levels 2+ | Different random mazes | ⬜ |
| AT-12 | Super-pacgums | One in each corner | ⬜ |
| AT-13 | Ghost start | One ghost in each corner | ⬜ |
| AT-14 | Player start | Middle of the maze | ⬜ |
| AT-15 | At least 10 levels | Game won after the last one | ⬜ |

## Gameplay

| ID | Test | Expected | Status |
|---|---|---|---|
| AT-20 | Arrows and WASD | Player moves, never through walls | ⬜ |
| AT-21 | Eat pacgum / super-pacgum / edible ghost | Score +X / +Y / +Z | ⬜ |
| AT-22 | Touched by a ghost | Lose a life, respawn in the middle | ⬜ |
| AT-23 | Lose all lives | Game over screen | ⬜ |
| AT-24 | Time limit reached | Lose a life, level restarts (D-003) | ⬜ |
| AT-25 | Pause / resume / back to menu | Timer stops while paused | ⬜ |
| AT-26 | Eaten ghost | Respawns in its corner after a while | ⬜ |
| AT-27 | Cheat mode (each feature) | Works as documented | ⬜ |

## Highscores and UI

| ID | Test | Expected | Status |
|---|---|---|---|
| AT-30 | Name entry | Max 10 chars, alphanumeric and spaces only | ⬜ |
| AT-31 | Top 10 | Kept sorted, persisted between runs | ⬜ |
| AT-32 | Missing or corrupted highscore file | No crash, file recreated | ⬜ |
| AT-33 | Main menu entries | Start, Highscores, Instructions, Exit | ⬜ |
| AT-34 | HUD | Score, lives, level, remaining time | ⬜ |

## Packaging

| ID | Test | Expected | Status |
|---|---|---|---|
| AT-40 | Install from itch.io on a clean machine | Game starts and is fully playable | ✅ (itch app and browser download, on a developer's Linux machine, 2026-12-11; still to repeat on a school computer) |
| AT-41 | Rebuild the package from the repository | Same result | ✅ (`make build`, 2026-12-09) |

## Bugs found and fixed

| Bug issue | Found by test | Fixed in PR |
|---|---|---|
| | | |
