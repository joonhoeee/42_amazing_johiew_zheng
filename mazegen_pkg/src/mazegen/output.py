"""Write a maze grid and its endpoints in the project's text format."""

from .generator import MazeGenerator


def output_maze(maze: MazeGenerator, directions: str | None) -> None:
    """Write the maze and endpoint coordinates to its configured output file.

    Each cell is written as one lowercase hexadecimal digit encoding its
    closed walls. If ``directions`` is provided, it is appended after the
    entry and exit coordinates as a sequence of direction letters.

    Args:
        maze: Generated maze, endpoints, and destination path.
        directions: Optional route string using ``N``, ``E``, ``S``, and
            ``W``.
    """
    with open(f"{maze.output_file}", "w") as fd:
        for y in range(maze.height):
            output: list[str] = []
            for x in range(maze.width):
                hex: str = "0123456789abcdef"
                output.append(hex[maze.maze[y][x]])
            output1 = "".join(output)
            fd.write(output1 + "\n")

        fd.write("\n")
        x1, y1 = maze.entry
        x2, y2 = maze.exit
        fd.write(f"{x1},{y1}\n")
        fd.write(f"{x2},{y2}\n")
        fd.write(directions) if directions else None
