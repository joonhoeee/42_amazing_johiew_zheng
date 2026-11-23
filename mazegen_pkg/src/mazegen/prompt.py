import sys
from .generator import MazeGenerator
from . import display
from .load_config import StrategyType


def instruction(
    maze: MazeGenerator,
    animate: bool,
    solve_path: list[tuple[int, int]]
) -> bool:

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
                " (Enter) Run with new settings "
                "(r) Gen random seed (q) Exit"
            )
            print(f"\033[{maze.height * 2 + 4};1H\033[J", end="")
            user_input1: str = input("Input: ")
            if not user_input1:
                break
            elif user_input1 == "q":
                sys.exit()
            elif user_input1 == "r":
                maze.seed = maze.rng.randint(0, 9999)
            elif user_input1 == "1":
                maze.color = (maze.color + 1) % 8
                print("\033[2J\033[H", end="")
                print(display.output(maze, solve_path))
            elif user_input1 == "2":
                print(f"\033[{maze.height * 2 + 5};1H\033[J", end="")
                maze.color_42 = int(input("Color: "))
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
