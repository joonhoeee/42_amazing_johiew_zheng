*This project has been created as part of the 42 curriculum by zheng, johiew.*

# `mazegen`

## Description

`mazegen` is a reusable Python package for generating, displaying, solving, and
writing grid mazes. It is the library component of A-Maze-ing, a 42 curriculum
project.

The package provides:

- A `MazeGenerator` supporting recursive backtracking and hunt-and-kill.
- Perfect mazes and imperfect mazes with additional open passages.
- Optional animation callbacks during maze generation and solving.
- A bidirectional breadth-first shortest-path solver.
- ANSI-colour terminal rendering and hexadecimal text-file output.
- Configuration loading and an interactive terminal prompt.

The package requires Python 3.10 or later, depends on Pydantic 2 or later, and
is distributed under the MIT license.

## Instructions

### Build and install

From the repository root, build the wheel and install it:

```sh
make build
python3 -m pip install ./mazegen-1.0.0-py3-none-any.whl
```

For development, install the package in editable mode instead:

```sh
python3 -m pip install -e ./mazegen_pkg
```

### Generate and solve a maze

Import functionality from the package's submodules:

```python
from mazegen.generator import MazeGenerator
from mazegen.header_file import StrategyType
from mazegen.solver import two_way_breadth_first_search

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    output_file="maze.txt",
    speed=0.05,
    seed=42,
    perfect=True,
    strategy=StrategyType.DEPTH_FIRST_SEARCH,
)
generator.generate()

result = two_way_breadth_first_search(
    generator.entry,
    generator.exit,
    generator.maze,
)
if result is None:
    raise RuntimeError("No route connects the entry and exit")
directions, path_cells = result
print(directions)
```

`MazeGenerator` requires `width`, `height`, `entry`, `exit`, `output_file`, and
`speed` (the delay in seconds an animation callback can use between frames).
Optional settings are `seed` (default `None`), `perfect` (default `False`),
`color` (default `0`), `color_42` (default ANSI code `96`), and `strategy`
(default `StrategyType.DEPTH_FIRST_SEARCH`).

`two_way_breadth_first_search` returns `None` when no route is found. Otherwise
it returns `(directions, path_cells)`: the direction string uses `N`, `E`, `S`,
and `W`, and `path_cells` is an ordered list of `(x, y)` coordinates.

### Render and save

The display function returns a string; print it to render the maze in a
terminal. Its optional `highlight` parameter accepts `(x, y)` coordinates,
such as the cells from a solution path.

```python
from mazegen.display import output as render_maze
from mazegen.output import output_maze

print(render_maze(generator, highlight=path_cells))
output_maze(generator, directions)
```

`output_maze` writes one lowercase hexadecimal digit per cell, a blank line,
the entry coordinates, and the exit coordinates. If `directions` is supplied,
it appends the route string after those coordinates.

### Use the configuration loader

`load_config()` reads the file named by the first command-line argument
(`sys.argv[1]`); it does not take a filename argument. If the file is missing
or a value is invalid, it prints an error and exits the program. The config
has one `KEY=VALUE` pair per line, with `#`-prefixed comment lines; unknown
keys are ignored. Required keys are:

| Key | Format |
| --- | --- |
| `WIDTH` | Integer from 2 to 50. |
| `HEIGHT` | Integer from 2 to 50. |
| `ENTRY` | Entry coordinates as `x,y`. |
| `EXIT` | Exit coordinates as `x,y`, different from the entry. |
| `OUTPUT_FILE` | Filename ending in `.txt`, 4 to 20 characters from letters, digits, `_`, `.` and `-`; cannot start with `.` or `-`. |
| `PERFECT` | Boolean value. |

Optional keys:

| Key | Values | Default |
| --- | --- | --- |
| `SEED` | Integer from 0 to 9999 | `42` |
| `SPEED` | Animation frame delay in seconds, from 0.001 to 0.1 | `0.05` |
| `STRATEGY` | `depth_first_search` or `hunt_and_kill` | `depth_first_search` |

Example:

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
SPEED=0.05
STRATEGY=depth_first_search
```

Coordinates are zero-based, with `(0, 0)` at the top-left. The valid range is
`0 <= x < WIDTH` and `0 <= y < HEIGHT`; the config validators reject anything
outside it. When a "42" pattern is generated (width greater than 8 and height
greater than 6), `generate()` also rejects endpoints that overlap its pattern
cells by printing a message and exiting the program.

## Maze representation and algorithms

The generated maze is available as `generator.maze[y][x]`, a list of rows
containing integer wall masks. A set bit means the corresponding wall is
closed:

| Bit | Direction |
| --- | --- |
| 0 (least significant bit) | North |
| 1 | East |
| 2 | South |
| 3 (most significant bit) | West |

`generator.cells_42` is the set of `(y, x)` grid positions used for the closed
"42" pattern.

### Generation strategies

- **Recursive backtracker** (`depth_first_search`) carves to a random
  unvisited neighbour and backtracks when stuck. It uses an explicit stack
  rather than Python recursion.
- **Hunt and kill** (`hunt_and_kill`) makes a random walk until it reaches a
  dead end, then scans for an unvisited cell beside the visited area and
  resumes carving.

Both strategies are included to provide distinct, well-known traversal
approaches using the same wall representation. Recursive backtracking is
simple to animate and tends to create long winding corridors; hunt and kill
adds another traversal pattern without requiring a backtracking stack.

With `perfect=True`, generation avoids adding extra passages. With
`perfect=False`, the generator may open additional walls to introduce loops.
All random choices, including the extra passages of imperfect mode, come
from the generator's seeded random-number generator, so the same seed and
settings reproduce the same maze in either mode.

To animate, pass a callback to `generate()`. The callback receives a list of
newly reached `(x, y)` coordinates:

```python
def draw_frame(cells: list[tuple[int, int]]) -> None:
    print("Visited:", cells)


generator.generate(animation=draw_frame)
```

## Reusable components

The package can be used as a library without running the full interactive
application:

- `mazegen.generator`: maze construction and generation strategies.
- `mazegen.solver`: shortest-path search.
- `mazegen.display`: terminal rendering.
- `mazegen.output`: text-file serialization.
- `mazegen.load_config`: Pydantic config model and `config.txt` loader.
- `mazegen.prompt`: interactive maze settings prompt.
- `mazegen.header_file`: generation-strategy and "42" colour enums.

The components share the wall-mask grid, so a maze can be generated with
`MazeGenerator`, solved with a solver function, rendered with `display.output`,
and saved with `output.output_maze`.

## Team and project management

### Roles

- **johiew:** maze generation algorithms, terminal display, interactive
  prompt, and hexadecimal output.
- **zheng:** configuration parsing and validation, config loading, and the
  breadth-first search solver.

### Planning and how it evolved

The initial implementation combined maze generation and printing. The design
was later separated into reusable generation, display, configuration,
solving, and output components. The package brings those components together
behind a shared maze representation.

### What worked well and what could be improved

Separating generation from rendering made the generator usable independently,
and agreeing on a shared wall-mask representation allowed the solver and
output writer to consume the same data. For future work, integration tests
could be introduced earlier for the public package API, invalid configuration
values, and both maze strategies.

### Tools used

Git and GitHub were used for version control and collaboration; VS Code for
editing and debugging; `uv` and `make` for environment management and package
builds; Pydantic for config validation; and `flake8`, `mypy`, and Ruff for
code quality checks and formatting.

## Resources

- [Jamis Buck's maze algorithms articles](https://www.jamisbuck.org/mazes/) —
  background on recursive backtracking and hunt-and-kill generation.
- [Python `random` documentation](https://docs.python.org/3/library/random.html) —
  random number generation and seeds.
- [Pydantic documentation](https://docs.pydantic.dev/) — model validation.
- [ANSI escape code reference](https://gist.github.com/JBlond/2fea43a3049b38287e5e9cefc87b2124) —
  terminal colour and cursor-control sequences.
- [MIT License](./LICENSE.md) — license terms for this package.

### How AI was used

AI assistance (Claude) was used as a tutor and for development-tool support:
to explain bitmask wall encoding, maze algorithms, ANSI terminal codes, and
Python typing; to help interpret import, `mypy`, and `flake8` errors; and to
provide guidance on project tooling and package builds. AI assistance was
also used to draft and organize the project documentation. The team reviewed
the documentation against the source code and implemented the package
functionality.