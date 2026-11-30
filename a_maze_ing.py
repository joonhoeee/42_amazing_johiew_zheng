from mazegen.generator import MazeGenerator
from mazegen import display
from mazegen.output import output_maze
from mazegen.prompt import instruction
from mazegen.load_config import load_config
from mazegen.solver import two_way_breadth_first_search
import time
import sys


def main() -> None:

    if len(sys.argv) != 2:
        print('Usage: python3 a_maze_ing.py <config file>')
        sys.exit()

    def my_draw(highlight: list[tuple[int, int]]) -> None:
        frame = display.output(generator, highlight=highlight)
        print("\033[H" + frame, end="", flush=True)
        time.sleep(generator.speed)

    config = load_config()
    generator = MazeGenerator(
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit=config.exit,
        output_file=config.output_file,
        seed=config.seed,
        perfect=config.perfect,
        strategy=config.strategy,
        speed=config.speed,
    )

    while True:
        print("\033[2J\033[H", end="")

        if generator.animate:
            generator.generate(my_draw)
        else:
            generator.generate()

        answer: str | None = None
        if generator.animate:
            result = two_way_breadth_first_search(
                generator.entry, generator.exit, generator.maze, my_draw
            )
        else:
            result = two_way_breadth_first_search(
                generator.entry, generator.exit, generator.maze
            )
        try:
            if result is None:
                raise Exception
            else:
                answer, solve_path = result
                output_maze(generator, answer)
        except Exception:
            print("No valid path to exit")
            sys.exit()
        print("\033[2J\033[H", end="")
        print(display.output(generator, solve_path))

        instruction(
            generator, solve_path
        )


if __name__ == "__main__":
    main()
