*This project has been created as part of the 42 curriculum by jose-car, <login2>.*

# Pac-Man

> Work in progress. Sections marked *TODO* are filled in as the
> corresponding milestone is completed.

## Description

A Python recreation of the classic Pac-Man arcade game: procedurally
generated mazes, four ghosts with their own behaviour, at least ten levels,
scoring, a persistent top 10 and a graphical interface built on MiniLibX.

## Instructions

Requirements: Linux with X11, Python 3.10+, [uv](https://docs.astral.sh/uv/).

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
