from pydantic import BaseModel, Field, ValidationError, model_validator
import sys
from mazegen.header_file import StrategyType


class Config(BaseModel):
    """Store maze configuration values.

    Attributes:
        width: Width of the maze.
        height: Height of the maze.
        entry: `(x, y)` coordinates of the maze entry.
        exit: `(x, y)` coordinates of the maze exit.
        output_file: Output filename.
        perfect: Whether the maze is perfect.

    Optional Argument Attributes:
        strategy: Type of strategy used to generate the maze.
        seed: Seed of the maze.
    """

    # Required attributes
    width: int = Field(ge=2, le=50)
    height: int = Field(ge=2, le=50)
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str = Field(
        pattern=r"^[A-Za-z0-9_.-]+$", min_length=4, max_length=20
    )
    perfect: bool

    # Optional argument attributes
    strategy: StrategyType = StrategyType.DEPTH_FIRST_SEARCH
    seed: int = Field(ge=0, le=9999, default=42)
    speed: float = Field(ge=0.001, le=0.1, default=0.05)

    @model_validator(mode="after")
    def check_entry(self) -> "Config":
        """Validate that the entry coordinates are inside the maze."""
        x, y = self.entry
        if x >= self.width or y >= self.height:
            raise ValueError(
                f"Entry {self.entry} must be within width={self.width} "
                f"and height={self.height}"
            )
        if x < 0 or y < 0:
            raise ValueError(
                f"Entry {self.entry} must be positive value."
            )
        return self

    @model_validator(mode="after")
    def check_exit(self) -> "Config":
        """Validate that exit coordinates are inside the maze
        and do not overlap the entry.
        """
        x_exit, y_exit = self.exit
        x_entry, y_entry = self.entry
        if (x_exit == x_entry) and (y_exit == y_entry):
            raise ValueError(
                f"Exit {self.exit} cannot be the same coordiantes as "
                f"entry {self.entry}"
            )
        if x_exit >= self.width or y_exit >= self.height:
            raise ValueError(
                f"Exit {self.exit} must be within width={self.width} "
                f"and height={self.height}"
            )
        if x_exit < 0 or y_exit < 0:
            raise ValueError(
                f"Entry {self.exit} must be positive value."
            )
        return self

    @model_validator(mode="after")
    def check_output_file(self) -> "Config":
        """Validate that the output file ended with '.txt'"""
        if self.output_file[-4:] != ".txt":
            raise ValueError(
                f"Output file {self.output_file} must ended with '.txt'"
            )
        if self.output_file.startswith(('.', '-')):
            raise ValueError(
                f"Output file {self.output_file} cannot start with "
                "'.' or '-'"
            )
        return self


def remove_comments(file_content: list[str]) -> list[str]:
    """Remove comments that starts with '#' in config.txt

    Args:
        file_content: a list of strings read from the config.txt

    Returns:
        a list of strings without comments.
    """
    new_content: list[str] = []
    for line in file_content:
        if line.startswith("#"):
            continue
        else:
            new_content.append(line)
    return new_content


def load_config() -> Config:
    """Load the values from config.txt with exception handling

    Returns:
        A class of Config
    """
    try:
        with open(sys.argv[1]) as fd:
            file_content = fd.read().splitlines()
        file_content = remove_comments(file_content)
        config_dict: dict[str, str] = {}
        for line in file_content:
            if line == "":
                continue
            key, value = line.split("=", maxsplit=1)
            config_dict[key.strip()] = value.strip()

        config_values: dict[str, object] = {
            "width": config_dict["WIDTH"],
            "height": config_dict["HEIGHT"],
            "entry": config_dict["ENTRY"].split(","),
            "exit": config_dict["EXIT"].split(","),
            "output_file": config_dict["OUTPUT_FILE"],
            "perfect": config_dict["PERFECT"],
        }
        if config_dict.get("SEED"):
            config_values["seed"] = config_dict["SEED"]
        if config_dict.get("STRATEGY"):
            config_values["strategy"] = config_dict["STRATEGY"]
        if config_dict.get("SPEED"):
            config_values["speed"] = config_dict["SPEED"]

        config = Config.model_validate(config_values)
    except FileNotFoundError as file_error:
        print(
            f"File Not Found, {file_error.strerror}: '{file_error.filename}'"
        )
        sys.exit(1)
    except ValueError as e:
        print(f'Value Error: config format {e}')
        sys.exit()
    except ValidationError as validation_error:
        for detail in validation_error.errors():
            if detail["loc"]:
                error_type = str(detail["loc"][0])
                print(f"{error_type.capitalize()}-", end="")
            msg = detail["msg"].removeprefix("Value error,")
            print(msg)
            sys.exit(1)
    return config
