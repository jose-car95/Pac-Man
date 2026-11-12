# Vendored packages

These wheels are installed by `make install` (see `[tool.uv.sources]` in
`pyproject.toml`). Do not modify them.

| File | What it is |
|---|---|
| `mazegenerator-2.1.0-py3-none-any.whl` | A-Maze-ing package assigned to us by another group. Used **as-is**, as required by the subject. Only `pacman/maze/` may import it. |
| `mlx-2.2-py3-none-any.whl` | Official 42 MiniLibX Python binding, **Ubuntu build** (ships `libmlx.so`, needs X11/xcb). **Optional**: not installed by default since we use pygame (D-009). Kept to be able to switch back: `uv sync --extra mlx`. |

## Note about the MLX file name

42 distributes this wheel as `mlx-2.2-py3-ubuntu-any.whl`. That name is not a
valid wheel tag, so `uv`/`pip` refuse it. The wheel's own metadata
(`mlx-2.2.dist-info/WHEEL`) declares `Tag: py3-none-any`, so the file was
renamed to match it. Its content is unchanged.
