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
            print("(Enter) Run with new settings")
            print("(1) Color")
            print("(2) Change maze settings")
            print("(w) Toggle animation")
            print("(e) Toggle path")
            print("(r) Gen random seed")
            print("(q) Exit")
            print(f"\033[{maze.height * 2 + 10};1H\033[J", end="")
            user_input1: str = input("Input: ")
            if user_input1 == "q":
                sys.exit()
            elif user_input1 == "r":
                maze.seed = maze.rng.randint(0, 9999)
            elif user_input1 == "e":
                print("\033[2J\033[H", end="")
                if show_path:
                    print(display.output(maze))
                    show_path = False
                else:
                    print(display.output(maze, solve_path))
                    show_path = True
            elif user_input1 == "1":
                while True:
                    print(f"\033[{maze.height * 2 + 3};1H\033[J", end="")
                    print("=== Color ===")
                    print("(1) Cycle maze's wall color")
                    print("(2) 42's color")
                    print("(3) Back")
                    user_input1 = input("Input: ")
                    if user_input1 == "1":
                        maze.color = (maze.color + 1) % 8
                        print("\033[H", end="")
                        print(display.output(maze, solve_path))
                    elif user_input1 == "2":
                        print(f"\033[{maze.height * 2 + 5};1H\033[J", end="")
                        text: str = input(
                            "Color (red / green / yellow / blue"
                            " white / cyan / purple): "
                        )
                        maze.color_42 = Colour42[text.strip().upper()].value
                        print("\033[H", end="")
                        print(display.output(maze, solve_path))
                    elif user_input1 == "3":
                        break
                    else:
                        pass
            elif user_input1 == "2":
                while True:
                    print(f"\033[{maze.height * 2 + 3};1H\033[J", end="")
                    print("=== Maze ===")
                    print("(1) Change maze type")
                    print("(2) Change maze algorithm")
                    print("(3) Change maze seed")
                    print("(4) Back")
                    user_input1 = input("Input: ")
                    if user_input1 == "1":
                        if maze.perfect:
                            maze.perfect = False
                            break
                        else:
                            maze.perfect = True
                            break
                    elif user_input1 == "2":
                        maze.strategy = maze.strategy.next()
                        break
                    elif user_input1 == "3":
                        print(f"\033[{maze.height * 2 + 4};1H\033[J", end="")
                        maze.seed = int(input("Seed: "))
                        break
                    elif user_input1 == "4":
                        break
                    else:
                        pass
            elif user_input1 == "5":
                print(f"\033[{maze.height * 2 + 5};1H\033[J", end="")
                maze.seed = int(input("Seed: "))
            elif user_input1 == "w":
                if animate:
                    animate = False
                else:
                    animate = True
            elif user_input1 == "":
                break
            else:
                print(f"\033[{maze.height * 2 + 11};1H\033[J", end="")
                print("Invalid input, try again!")
        except Exception as e:
            print(e)

    return animate
