# Notes on the assigned maze generator

Package: `mazegenerator` 2.1.0 (`vendor/mazegenerator-2.1.0-py3-none-any.whl`),
MIT license. Findings from testing it on 2026-11-11 with sizes from 10x10
to 40x30 and several seeds.

## Real interface

```python
from mazegenerator import MazeGenerator

gen = MazeGenerator(size=(width, height), perfect=False, seed=42)
gen.maze           # list[list[int]], indexed maze[y][x]
gen.shortest_path  # str of N/E/S/W, or False (not needed by Pac-Man)
gen.generate(seed) # regenerate in place
```

The maze is generated inside the constructor.

Wall bits per cell: `1` = North, `2` = East, `4` = South, `8` = West
(bit set = wall closed). Cells of the "42" pattern have value `15`
(closed on all sides, not walkable).

## What works well

- All open cells are connected, for every size and seed tested.
- Walls are coherent between neighbouring cells; the border is closed.
- The four corners are always open.
- Many loops (around 100 in a 21x21 maze).
- Same seed gives the same maze; `seed=0` gives a random one.
- Only 2 dead ends, always at the same place: the two pockets inside the
  "2" of the "42" pattern. Ghosts must be able to turn back there.

## Pitfalls our adapter must handle

| Problem | How we handle it |
|---|---|
| Its README example `MazeGenerator(width=20, height=20)` raises `TypeError` | Use the real signature `size=(w, h)` |
| Docs say entry/exit are `(row, col)`; the code returns `(x, y)` | Convert coordinates only inside the adapter |
| On even sizes the geometric centre is inside the "42" | Player starts on the open cell nearest to the centre |
| It calls `random.seed(...)` on the **global** `random` module | Our code never uses global `random`; always own `random.Random` instances |
| It prints warnings with `print` | Capture with `contextlib.redirect_stdout` and send to our logger |
| Tiny sizes break it: `(0, 5)` raises `IndexError`, `(1, 1)` returns 2x2 | Clamp sizes in the config and wrap the call in `try/except` |
| Below 14x10 there is no "42" pattern (it prints a warning) | Minimum level size is 14x10, smaller values are clamped (D-004) |
| No type information (`py.typed` missing): values are `Any` for mypy | The adapter validates the shape and converts to our own types |
| With `seed=0` we cannot know which seed was used | For random levels we draw our own seed (>= 1) and pass it, so it can be logged and reproduced |

## Validation after each generation

Shape matches the requested size, walls are coherent, all open cells are
connected, corners and start cell are open. On failure: retry with another
seed a few times, then show a clean error (never a traceback).
