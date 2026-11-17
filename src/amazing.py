from mazegen import MazeGenerator
import display
from output import output_maze
import time
import random
import subprocess
import sys


def main() -> None:
    prompt: bool = True
    loop: bool = True
    animate: bool = False
    delay = 0.05
    seed: int = random.randint(0, 9999)
    width: int = 40
    height: int = 25
    start: tuple[int, int] = (0, 0)
    end: tuple[int, int] = ((width - 1), (height - 1))
    perfect = False
    while True:
        seed = random.randint(0, 9999)
        generator = MazeGenerator(
            width, height, start, end, "output_maze.txt", seed, perfect
        )

        def my_draw(y: int, x: int) -> None:
            frame = display.output(generator, highlight=(y, x))
            print("\033[H" + frame, end="", flush=True)
            time.sleep(delay)

        if animate:
            generator.generate(my_draw)
        else:
            generator.generate()
        print("\033[2J\033[H", end="")
        print(display.output(generator))
        output_maze(generator)
        result = subprocess.run(
            ["make", "check"], capture_output=True, text=True
        )
        print(result.stdout)
        time.sleep(5.0)
        if not loop:
            break
        if prompt:
            print(f"\033[{height * 2 + 9};1H\033[J", end="")
            print(f"1. Seed number: {seed} Enter '1' to change seed.")
            maze_type = "Perfect" if perfect else "Imperfect"
            print(f"2. Maze type: {maze_type} Enter '2' to change type.")
            print("3. Press 3 to change wall's color")
            print("4. Press 4 to change 42's color")
            print("Press enter to generate same maze again")
            print("Enter '67' to generate random maze")
            print("Enter 'exit' to quit")
            while True:
                print(f"\033[{height * 2 + 17};1H\033[J", end="")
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
                    generator.color = (generator.color + 1) % 5
                    print("\033[2J\033[H", end="")
                    print(display.output(generator))
                elif user_input1 == "4":
                    print(f"\033[{height * 2 + 18};1H\033[J", end="")
                    generator.color_42 = int(input("Color: "))
                    print(display.output(generator))
                else:
                    continue


if __name__ == "__main__":
    main()
