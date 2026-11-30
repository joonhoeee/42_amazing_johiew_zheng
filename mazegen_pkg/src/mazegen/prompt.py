"""Provide interactive controls for maze settings and display options."""

import sys
from .generator import MazeGenerator
from . import display
from .header_file import Colour42


def instruction(
    maze: MazeGenerator, animate: bool, solve_path: list[tuple[int, int]]
) -> bool:
    """Prompt the user to adjust settings, redraw the maze, or quit.

    The prompt can toggle maze type, generation strategy, animation, and
    solution visibility; update the seed and terminal colours; or return to
    the caller to generate another maze.

    Args:
        maze: Generated maze whose settings may be changed.
        animate: Current animation setting.
        solve_path: Solution cells as ``(x, y)`` coordinates.

    Returns:
        The possibly updated animation setting.
    """

    show_path: bool = True

    while True:
        try:
            print(f"\033[{maze.height * 2 + 2};1H\033[J", end="")
            maze_type = "Perfect" if maze.perfect else "Imperfect"
            print(
                f"Seed number: {maze.seed} Maze type: {maze_type} "
                f"MazeGen: {maze.strategy.name} Animation: {animate}"
            )
            print(
                "(1) Wall colour (2) 42's colour (3) Chg maze type "
                "(4) Chg MazeGen algo (5) Chg maze's seed 0-9999 "
                "(6) On/off animation"
                " (r) Gen random seed (Enter) Run with new settings "
                "(s) On/Off path (q) Exit"
            )
            print(f"\033[{maze.height * 2 + 4};1H\033[J", end="")
            user_input1: str = input("Input: ")
            if user_input1 == "q":
                sys.exit()
            elif user_input1 == "r":
                maze.seed = maze.rng.randint(0, 9999)
            elif user_input1 == "s":
                print("\033[2J\033[H", end="")
                if show_path:
                    print(display.output(maze))
                    show_path = False
                else:
                    print(display.output(maze, solve_path))
                    show_path = True
            elif user_input1 == "1":
                maze.color = (maze.color + 1) % 8
                print("\033[2J\033[H", end="")
                print(display.output(maze, solve_path))
            elif user_input1 == "2":
                print(f"\033[{maze.height * 2 + 5};1H\033[J", end="")
                text: str = input(
                    "Color (red / green / yellow / blue"
                    " white / cyan / purple): "
                )
                maze.color_42 = Colour42[text.strip().upper()].value
                print("\033[2J\033[H", end="")
                print(display.output(maze, solve_path))
            elif user_input1 == "3":
                if maze.perfect:
                    maze.perfect = False
                else:
                    maze.perfect = True
            elif user_input1 == "4":
                maze.strategy = maze.strategy.next()
            elif user_input1 == "5":
                print(f"\033[{maze.height * 2 + 5};1H\033[J", end="")
                maze.seed = int(input("Seed: "))
            elif user_input1 == "6":
                if animate:
                    animate = False
                else:
                    animate = True
            else:
                break
        except Exception as e:
            print(e)

    return animate
