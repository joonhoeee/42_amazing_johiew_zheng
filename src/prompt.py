import sys
from mazegen_pkg.src.mazegen.generator import MazeGenerator
import random
from src import display
from src.load_config import StrategyType


def instruction(
    maze: MazeGenerator, seed: int, strategy: StrategyType, perfect: bool
) -> tuple[int, StrategyType, bool]:
    print(f"\033[{maze.height * 2 + 9};1H\033[J", end="")
    print(f"1. Enter '1' to change seed.  Seed number: {maze.seed}")
    maze_type = "Perfect" if maze.perfect else "Imperfect"
    print(f"2. Enter '2' to change type. Maze type: {maze_type}")
    print("3. Press 3 to change wall's color")
    print("4. Press 4 to change 42's color")
    print(f"5. Press 5 to change generator. Current algo: {maze.strategy}")
    print("Press enter to generate same maze again")
    print("Enter '67' to generate random maze")
    print("Enter 'exit' to quit")
    while True:
        try:
            print(f"\033[{maze.height * 2 + 18};1H\033[J", end="")
            user_input1: str = input("Input: ")
            if not user_input1:
                break
            elif user_input1 == "67":
                seed = random.randint(0, 9999)
                break
            elif user_input1 == "exit":
                sys.exit()
            elif user_input1 == "1":
                seed = int(input("Seed: "))
                break
            elif user_input1 == "2":
                if maze_type == "Perfect":
                    perfect = False
                    break
                else:
                    perfect = True
                    break
            elif user_input1 == "3":
                maze.color = (maze.color + 1) % 8
                print("\033[2J\033[H", end="")
                print(display.output(maze))
            elif user_input1 == "4":
                print(f"\033[{maze.height * 2 + 18};1H\033[J", end="")
                maze.color_42 = int(input("Color: "))
                print(display.output(maze))
            elif user_input1 == "5":
                strategy = strategy.next()
                break
            else:
                break
        except Exception as e:
            print(e)

    return seed, strategy, perfect
