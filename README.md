*This project has been created as part of the 42 curriculum by johiew, zheng.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, generates a maze, shows it in the terminal, and writes it to a file
using a hexadecimal wall representation. The maze generation logic is
packaged as a reusable module called `mazegen`, so it can be installed and
imported in other projects.

**Goal:** build a maze generator that is reproducible (seeded), valid (every
wall is consistent between neighbouring cells, the border is closed, the
whole maze is connected) and usable both as a program and as a library.

**Overview**

1. `a_maze_ing.py` parses and validates the config file.
2. `MazeGenerator` carves the maze with the chosen algorithm, around a
   fully closed "42" pattern.
3. A BFS solver finds the shortest path from the entry to the exit.
4. The maze is displayed in the terminal, optionally animated while it is
   generated, and a prompt lets the user act on it once it is finished.
5. The maze, the entry, the exit and the shortest path are written to the
   output file.

### Features

- Two generation algorithms: recursive backtracker and hunt and kill.
- Perfect mode (exactly one path between entry and exit) and the default
  non-perfect mode (loops allowed).
- Reproducible mazes through a seed.
- A visible "42" drawn with fully closed cells.
- Terminal display with block characters, wall colours and an optional
  generation animation.
- Interactive prompt after the maze is generated.
- Shortest path found with BFS.
- Reusable `mazegen` package, installable as a wheel.

[TODO: list the options your prompt offers (for example regenerate, show or
hide the path, change colours, quit) and how the animation is switched on.]

## Instructions

### Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/)
- `make`

### Installation

```
make install
```

### Running

```
make run
```

This runs `uv run python3 a_maze_ing.py config.txt`. To use another configuration
file:

```
uv run python3 a_maze_ing.py my_config.txt
```

### Other Makefile rules

| Rule         | What it does                                                    |
|--------------|-----------------------------------------------------------------|
| `make install` | Installs the dependencies                                     |
| `make run`     | Runs the program with the default `config.txt`                |
| `make debug`   | Runs the program under Python's debugger (`pdb`)              |
| `make clean`   | Removes caches and temporary files                            |
| `make lint`    | Runs `flake8` and `mypy` with the flags required by the subject |
| `make build`   | Builds the `mazegen` wheel                                    |

## Config file

The configuration file contains one `KEY=VALUE` pair per line. Lines starting
with `#` are comments and are ignored.

| Key           | Required | Description                                      | Example                |
|---------------|----------|--------------------------------------------------|------------------------|
| `WIDTH`       | yes      | Maze width in cells                              | `WIDTH=50`             |
| `HEIGHT`      | yes      | Maze height in cells                             | `HEIGHT=30`            |
| `ENTRY`       | yes      | Entry coordinates `x,y`                          | `ENTRY=0,0`            |
| `EXIT`        | yes      | Exit coordinates `x,y`                           | `EXIT=49,29`           |
| `OUTPUT_FILE` | yes      | Name of the file the maze is written to          | `OUTPUT_FILE=output_maze.txt` |
| `PERFECT`     | yes      | `True` for a perfect maze (one path), else loops | `PERFECT=True`         |

[TODO: if the config also accepts `SEED` and `STRATEGY` (or other keys), add
a row for each one here with its allowed values and its default.]

Example:

```
# default configuration
WIDTH=50
HEIGHT=30
ENTRY=0,0
EXIT=49,29
OUTPUT_FILE=output_maze.txt
PERFECT=True
```

The file is parsed and validated with Pydantic. Invalid values (missing keys,
wrong types, entry or exit outside the maze, entry equal to exit, an entry or
exit inside the "42" pattern) produce an error message instead of a crash.

### Output file format

The maze is written with one hexadecimal digit per cell, one row per line.
Each digit encodes the closed walls of the cell:

| Bit         | Direction |
|-------------|-----------|
| 0 (LSB)     | North     |
| 1           | East      |
| 2           | South     |
| 3           | West      |

A bit set to 1 means the wall is closed. For example `A` (binary `1010`)
means the east and west walls are closed. After the rows, an empty line is
followed by three lines: the entry coordinates, the exit coordinates and the
shortest path from entry to exit written with `N`, `E`, `S` and `W`.

## Maze generation algorithms

The generator offers two algorithms, selected through the `strategy`
parameter.

### Recursive backtracker

A depth-first search that starts at a random cell, repeatedly moves to a
random unvisited neighbour while removing the wall between them, and
backtracks when it is stuck. It is implemented iteratively with an explicit
stack, so large mazes do not hit Python's recursion limit.

### Hunt and kill

A random walk that carves until it reaches a dead end, then "hunts" by
scanning the grid for an unvisited cell next to a visited one, and starts
walking again from there.

### Why these algorithms

[TODO: confirm or edit. A draft:] Both produce perfect mazes, which is what
`PERFECT=True` requires. The recursive backtracker gives long winding
corridors and few but long dead ends, and it is simple to implement and to
animate. Hunt and kill gives a similar look without keeping a stack, and
having two algorithms shows that the generator can be extended by adding a
strategy. They are both described in Jamis Buck's maze series (see
Resources).

### Non-perfect mode

[TODO: describe how the maze is made non-perfect: for example, which walls
are removed after the perfect maze is built, how dead ends are handled, and
how the open corners, the open centre and the "no 3x3 open area" rule are
respected.]

### The "42" pattern

Cells forming a "42" are kept fully closed and are excluded from carving, so
the pattern is visible in the display. If the maze is too small to contain
the pattern, it is omitted and an error message is printed.

## Reusable code

The maze generation is available as the `mazegen` package. It does not
depend on the display, the prompt or the config parsing, so it can be used
without them.

- **Source:** `mazegen_pkg/` (package code, documentation and license)
- **Built package:** `mazegen-1.0.0-py3-none-any.whl` at the root of the
  repository

### Building and installing

```
make build
pip install ./mazegen-1.0.0-py3-none-any.whl
```

(or `uv add ./mazegen-1.0.0-py3-none-any.whl` inside a uv project)

### Basic usage

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    seed=42,
    perfect=True,
    # plus any other required arguments of your constructor
)
maze.generate()
```

[TODO: check this example against your real constructor and fix the argument
names, the default values and the method that starts generation.]

### Custom parameters

| Parameter | Meaning                                               |
|-----------|-------------------------------------------------------|
| `width`, `height` | Size of the maze in cells                     |
| `entry`, `exit`   | `(x, y)` coordinates of the entry and the exit |
| `seed`    | Seed of the random generator. The same seed and parameters give the same maze |
| `perfect` | `True` for a single path, `False` for a maze with loops |
| `strategy`| Algorithm used to carve the maze                      |

### Accessing the maze and the solution

- `maze.maze` is a `list[list[int]]` indexed as `maze.maze[y][x]`. Each cell
  is an integer from 0 to 15 using the same bits as the output file
  (North = 1, East = 2, South = 4, West = 8). A bit set to 1 means the wall is
  closed.
- `maze.cells_42` is the set of `(x, y)` coordinates of the "42" pattern.
- [TODO: show how to get the solution, for example the call to the BFS solver
  and what it returns: the string of `N`/`E`/`S`/`W` moves and the list of
  cells on the shortest path.]

## Team and project management

### Roles

- **johiew:** maze generation (recursive backtracker and hunt and kill), the
  terminal display, the prompt shown after generation, and the hexadecimal
  output file.
- **zheng:** configuration parsing and validation with Pydantic, loading the
  config, and the BFS solver.

### Planning and how it evolved

The first version mixed generation and printing in the same code. Once we
read the requirements about reusability, we rewrote the generator from
scratch so that it only builds the maze, and moved the display, the prompt
and the parsing into separate modules.

[TODO: add your original plan, the order in which you worked, the milestones
and what changed along the way.]

### What worked well and what could be improved

[TODO: write your own assessment. Ideas to consider: what you would do
differently in the structure of the code, in the way you split the work, or
in the testing.]

### Tools used

- Git and GitHub for version control
- `uv` for the environment, dependencies and building the package
- `make` for installation, running, linting and cleaning
- `flake8` and `mypy` for linting and type checking, `ruff` for formatting
- Pydantic for validating the configuration
- VS Code as the editor

## Resources

- [Jamis Buck, "Mazes for Programmers" blog series](https://www.jamisbuck.org/mazes/)
  – descriptions of maze generation algorithms, including the recursive
  backtracker and hunt and kill.
- [ANSI escape codes reference (gist)](https://gist.github.com/JBlond/2fea43a3049b38287e5e9cefc87b2124)
  – colour and cursor escape sequences used by the terminal display.
- [Bottom half block, extended ASCII code 220](https://theasciicode.com.ar/extended-ascii-code/bottom-half-block-ascii-code-220.html)
  – reference for the block characters used to draw the maze.

### How AI was used

[TODO: edit so it is accurate for both of you.] An AI assistant (Claude) was
used as a tutor and for tooling help:

- explaining concepts (bitmask wall encoding, iterative depth-first search,
  ANSI escape codes, Python typing);
- debugging error messages and tracebacks (imports, `mypy` and `flake8`
  errors);
- setting up the tooling: `uv` workspace, `pyproject.toml`, the Makefile and
  building the `mazegen` wheel;
- drafting this README.

The generation algorithms, the display, the prompt, the output file, the
parser and the solver were written by the team members, who reviewed and
tested everything they kept.