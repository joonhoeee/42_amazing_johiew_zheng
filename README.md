*This project has been created as part of the 42 curriculum by zheng, johiew.*

# A-Maze-ing

## Description

A-Maze-ing is a configurable maze generator and solver written in Python. It
generates a maze, renders it in the terminal, finds a shortest route between
the configured entry and exit, and writes the maze and entry/exit coordinates
to a text file.

The project is also structured as a reusable `mazegen` Python package. Maze
generation is separated from configuration loading, terminal display, user
interaction, output formatting, and path finding.

Features include:

- Recursive backtracking and hunt-and-kill generation strategies.
- Perfect mazes, with one route between connected cells, or imperfect mazes
  with additional passages and loops.
- Repeatable results using a configurable random seed.
- A closed-cell pattern spelling "42" in mazes larger than 8 by 6 cells.
- An ANSI-colour terminal display, optional generation/solver animation, and
  interactive controls for maze settings and path visibility.
- A shortest-path solver using bidirectional breadth-first search.

## Instructions

### Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/)
- `make`

### Install and run

From the repository root, install the project dependencies and run the
program:

```sh
make install
make run
```

`make run` starts `a_maze_ing.py` with the repository's `config.txt`. Edit
that file before running to change the maze settings. The generated maze is
printed in the terminal and saved to the file named by `OUTPUT_FILE`.

The program takes the config file path as its only argument, so another file
can be used by running it directly:

```sh
uv run python3 a_maze_ing.py <config file>
```

Other useful Make targets:

| Command | Purpose |
| --- | --- |
| `make debug` | Run the program with Python's `pdb` debugger. |
| `make lint` | Run `flake8` and `mypy` using the project settings. |
| `make lint-strict` | Run `flake8` and `mypy --strict`. |
| `make build` | Build the `mazegen` package into a wheel and source archive. |
| `make fix` | Format `mazegen_pkg` with Ruff and apply its safe lint fixes. |
| `make clean` | Remove Python caches and package build artifacts. |

### Interactive controls

After generating a maze, use the prompt to change the settings and regenerate:

| Input | Action |
| --- | --- |
| `1` | Open colour settings to cycle the wall colour or change the "42" pattern colour. |
| `2` | Open maze settings to change perfect/imperfect mode, the algorithm, or the seed. The change applies to the next generated maze. |
| `w` | Toggle generation and solving animation. |
| `e` | Show or hide the solution path. |
| `r` | Choose a random seed. |
| Enter | Generate another maze with the current settings. |
| `q` | Quit. |

## Configuration file

The program reads the config file given as its command-line argument. Use one
`KEY=VALUE` pair per line. Blank lines are skipped, and a line whose first
character is `#` is treated as a comment; a `#` after leading spaces or at the
end of a line is not. Keys and values are trimmed of surrounding whitespace,
and keys other than those listed below are ignored.

| Key | Required | Format and constraints | Default |
| --- | --- | --- | --- |
| `WIDTH` | Yes | Integer from 2 to 50, inclusive. | — |
| `HEIGHT` | Yes | Integer from 2 to 50, inclusive. | — |
| `ENTRY` | Yes | `x,y` coordinates of the entry cell, inside the maze. | — |
| `EXIT` | Yes | `x,y` coordinates of the exit cell, inside the maze; must differ from the entry. | — |
| `OUTPUT_FILE` | Yes | Output filename ending in `.txt`; 4 to 20 characters from letters, digits, `_`, `.` and `-`; cannot start with `.` or `-`. | — |
| `PERFECT` | Yes | `True` or `False` (case-insensitive through Pydantic's boolean parsing). | — |
| `SEED` | No | Integer from 0 to 9999 used to initialize the random number generator. | `42` |
| `SPEED` | No | Delay in seconds between animation frames, from 0.001 to 0.1. | `0.05` |
| `STRATEGY` | No | `depth_first_search` or `hunt_and_kill`. | `depth_first_search` |

Coordinates are zero-based: `0,0` is the top-left cell and `WIDTH-1,HEIGHT-1`
is the bottom-right cell. The entry and exit must be within the maze, so
negative or out-of-range coordinates are rejected. When the "42" pattern is
present, neither endpoint can occupy one of its cells.

If the file is missing or a value is invalid, the program prints an error and
stops without generating a maze.

Example `config.txt`:

```ini
# Maze dimensions in cells
WIDTH=50
HEIGHT=30

# Entry and exit coordinates (x,y)
ENTRY=0,0
EXIT=49,29

OUTPUT_FILE=output_maze.txt
PERFECT=True

# Optional
SPEED=0.05
SEED=42
STRATEGY=depth_first_search
```

The configuration is parsed and validated with Pydantic. The defaults for
`SEED`, `SPEED` and `STRATEGY` apply when those optional lines are omitted.

## Output file format

The output file contains one lowercase hexadecimal character per cell and one
line per maze row. Each character represents the cell's closed walls as a
four-bit value:

| Bit | Direction |
| --- | --- |
| 0 (least significant bit) | North |
| 1 | East |
| 2 | South |
| 3 (most significant bit) | West |

A set bit means that wall is closed. For example, hexadecimal `a` (`1010` in
binary) means the east and west walls are closed. After the maze rows, the file
contains a blank line, the entry coordinates, and the exit coordinates. The output
writer appends a final line of `N`, `E`, `S`, and `W` steps when given a route.
The command-line program passes the shortest-route result to the writer, so the
solution is both written and displayed in the terminal.

## Maze generation algorithms

The strategy is selected with the `STRATEGY` config key or through the
interactive prompt.

### Recursive backtracker (`depth_first_search`)

This depth-first search starts at a seeded-random cell and repeatedly carves
through a randomly selected unvisited neighbour. When it reaches a dead end,
it backtracks until it finds another unvisited neighbour. The implementation
uses an explicit stack rather than Python recursion.

### Hunt and kill (`hunt_and_kill`)

This algorithm walks randomly through unvisited neighbouring cells until it
reaches a dead end. It then scans the grid for an unvisited cell adjacent to
the visited region, connects it to that region, and resumes the random walk.
It finishes when no such cell remains.

### Why these algorithms

Both algorithms are well-known, produce a spanning tree when perfect mode is
enabled, and are straightforward to observe during animation. Recursive
backtracking is compact and creates long, winding passages. Hunt and kill
provides a second approach with a different traversal pattern and demonstrates
how generation strategies can share the same maze representation. A seeded
random-number generator makes either strategy repeatable for the same
configuration.

In imperfect mode, the generator also opens eligible additional internal
walls while processing dead ends, adding loops to the carved passages. The
openings are chosen with the same seeded random-number generator, so a given
seed and configuration reproduce the same imperfect maze.

The "42" pattern is represented by fully closed cells and excluded from maze
carving when the dimensions are greater than 8 by 6. Smaller mazes omit the
pattern.

## Reusable code

The `mazegen` package in `mazegen_pkg/` contains the maze generator, terminal
renderer, configuration loader, output writer, prompt, and path-finding
functions. The core generator can be used without the command-line program's
interactive display:

```python
from mazegen.generator import MazeGenerator
from mazegen.header_file import StrategyType
from mazegen.solver import two_way_breadth_first_search

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    output_file="maze.txt",
    seed=42,
    perfect=True,
    strategy=StrategyType.DEPTH_FIRST_SEARCH,
    speed=0.05
)
maze.generate()

solution = two_way_breadth_first_search(maze.entry, maze.exit, maze.maze)
if solution is not None:
    directions, cells = solution
    print(directions)
```

`MazeGenerator` requires `width`, `height`, `entry`, `exit`, `output_file`, and
`speed`; the other arguments are optional. When the "42" pattern is present and
an endpoint overlaps it, `generate()` prints a message and exits the program.

`two_way_breadth_first_search` returns `None` if no route exists; otherwise it
returns a pair containing the shortest route as direction letters and the
ordered list of `(x, y)` cells on that route.

The grid is available as `maze.maze[y][x]`, where each cell is an integer from
0 to 15 using the wall bits described above. `maze.cells_42` contains the
pattern coordinates as `(y, x)` pairs. The package can be built with `make build`;
the resulting wheel can be installed with
`pip install ./mazegen-1.0.0-py3-none-any.whl`.

## Team and project management

### Roles

- **johiew:** maze generation algorithms, terminal display, post-generation
  prompt, and hexadecimal maze output.
- **zheng:** configuration parsing and Pydantic validation, config loading,
  and breadth-first search solver.

### Planning and how it evolved

The work was organized around the project's main responsibilities: generate a
valid maze, load and validate its settings, solve it, then display and export
the result. The first implementation combined generation and printing. As the
reusability requirement became central, the generator was separated from the
display and other application concerns and packaged in `mazegen`. The team
then brought the configuration, solver, output format, and interactive
features together around the shared maze representation. The final scope also
includes the second generation strategy, seed control, animation, and
solution-path visibility.

### What worked well and what could be improved

Separating generation from rendering made the maze logic reusable, while a
shared wall-bit representation let the generator, solver, and output writer
work with the same data. Dividing implementation responsibilities also gave
the team clear ownership of major components.

For a future iteration, the team would define and automate integration tests
earlier, especially for boundary coordinates, both generation strategies,
perfect versus imperfect mazes, and consistency of reciprocal walls. Agreeing
on the package API and config schema before implementing the separate
components would also reduce integration rework.

### Tools used

- Git and GitHub for version control and collaboration.
- VS Code for editing and debugging.
- `uv` for dependency management, workspace integration, and package builds.
- `make` for common install, run, lint, build, and clean commands.
- Pydantic for configuration validation.
- `flake8` and `mypy` for linting and type checking; Ruff for formatting.

## Resources

- [Jamis Buck's maze algorithms articles](https://www.jamisbuck.org/mazes/) —
  explanations of maze-generation algorithms, including recursive backtracking
  and hunt and kill.
- [Python `random` documentation](https://docs.python.org/3/library/random.html) —
  seeded pseudo-random number generation.
- [Python `collections` documentation](https://docs.python.org/3/library/collections.html) —
  standard-library data structures used in algorithm implementations.
- [ANSI escape code reference](https://gist.github.com/JBlond/2fea43a3049b38287e5e9cefc87b2124) —
  terminal colour and cursor-control sequences.
- [Bottom-half block character reference](https://theasciicode.com.ar/extended-ascii-code/bottom-half-block-ascii-code-220.html) —
  character reference for the block-style terminal rendering.
- [Pydantic documentation](https://docs.pydantic.dev/) —
  model validation used for configuration values.

### How AI was used

AI assistance (Claude) was used as a tutor and for development-tool support. It
helped explain bitmask wall encoding, iterative depth-first search, ANSI
terminal codes, and Python typing; interpret import, `mypy`, and `flake8`
errors; and provide guidance while setting up the `uv` workspace, project
configuration, Makefile, and package build. AI assistance was also used to
draft and organize this README. The team reviewed the resulting documentation
against the source code. The project algorithms and application features were
implemented and tested by the team.
