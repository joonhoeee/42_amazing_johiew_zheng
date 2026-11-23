from enum import Enum


class StrategyType(Enum):
    """Enumerator for strategy type"""

    DEPTH_FIRST_SEARCH = "depth_first_search"
    HUNT_AND_KILL = "hunt_and_kill"

    def next(self) -> "StrategyType":
        strategies = list(self.__class__)
        next_index = (strategies.index(self) + 1) % len(strategies)
        return strategies[next_index]


class Colour42(Enum):
    """Enumerator for cell 42 colours"""

    RED = 91
    GREEN = 92
    YELLOW = 93
    BLUE = 94
    BLACK = 90
    PURPLE = 95
    CYAN = 96
    WHITE = 97
