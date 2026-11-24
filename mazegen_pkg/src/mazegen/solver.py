from collections.abc import Callable

Coord = tuple[int, int]


def get_next_valid_cells(
    maze: list[list[int]],
    visited_cells: set[Coord],
    prev_cells_dict: dict[Coord, Coord],
    cells_to_check: set[Coord],
    to_print: list[tuple[int, int]],
    animation: Callable[[list[tuple[int, int]]], None] | None = None,
) -> set[Coord]:
    """Return valid adjacent cells not blocked by walls or visited.

    Args:
        maze: 2D list of each cells' wall info.
        visited_cells: Set of cells' coordinates already visited.
        prev_cells_dict: Mapping of each cell's coordinates to the
            previous cell's coordinates used to reach it.
        cells_to_check: Set of cells' coordinates to be checked.

    Returns:
        Set of adjacent cells' coordinates that are valid.
    """
    next_valid_cells: set[Coord] = set()
    maze_width = len(maze[0])
    maze_height = len(maze)
    for current_cell in cells_to_check:
        current_cell_x = current_cell[0]
        current_cell_y = current_cell[1]
        maze_wall = maze[current_cell_y][current_cell_x]
        direction_offset = ((0, -1), (1, 0), (0, 1), (-1, 0))
        for i, (dx, dy) in enumerate(direction_offset):
            next_cell: Coord = (current_cell_x + dx, current_cell_y + dy)
            # Check if the cell is out of bound
            if not (
                0 <= next_cell[0] < maze_width
                and 0 <= next_cell[1] < maze_height
            ):
                continue

            # Check if there is wall in between
            if (maze_wall >> i) & 1:
                continue

            # Check if the cell is visited
            if next_cell in visited_cells:
                continue

            next_valid_cells.add(next_cell)
            visited_cells.add(next_cell)
            prev_cells_dict[next_cell] = current_cell

            to_print.append(next_cell)
            animation(to_print) if animation else None

    return next_valid_cells


def breadth_first_search(
    entry: Coord,
    exit: Coord,
    maze: list[list[int]],
    animation: Callable[[list[tuple[int, int]]], None] | None = None,
) -> tuple[str, list[tuple[int, int]]] | None:
    """Algorithm breadth first search used to solve the maze

    Args:
        entry: `(x, y)` coordinates of the maze entry.
        exit: `(x, y)` coordinates of the maze exit.
        maze: 2D-list of the wall-condition of each coordinates.

    Return:
        A string of directions for the shortest path from entry to exit
    """

    prev_cells_dict: dict[Coord, Coord] = {}
    visited_cells: set[Coord] = {entry}
    to_print: list[tuple[int, int]] = []
    next_valid_cells: set[Coord] = get_next_valid_cells(
        maze=maze,
        visited_cells=visited_cells,
        prev_cells_dict=prev_cells_dict,
        cells_to_check={entry},
        animation=animation,
    )

    # to_print.extend(sorted(next_valid_cells))
    # animation(to_print) if animation else None

    # get a connection from entry to exit
    while (exit not in visited_cells) and next_valid_cells:
        last_visited: set[Coord] = next_valid_cells
        next_valid_cells = get_next_valid_cells(
            maze=maze,
            visited_cells=visited_cells,
            prev_cells_dict=prev_cells_dict,
            cells_to_check=last_visited,
            animation=animation,
            to_print=to_print
        )

    # return None if there is no available path
    if exit not in visited_cells:
        return None

    # get the path from entry to exit
    path_to_exit: list[Coord] = [exit]
    current_cell: Coord = exit
    while current_cell != entry:
        current_cell = prev_cells_dict[current_cell]
        path_to_exit.append(current_cell)
    path_to_exit = list(reversed(path_to_exit))

    # convert the path into string of directions
    direction_str_by_offset = {
        (0, -1): "N",
        (1, 0): "E",
        (0, 1): "S",
        (-1, 0): "W",
    }
    direction_str: str = "".join(
        direction_str_by_offset[(next_x - curr_x, next_y - curr_y)]
        for (curr_x, curr_y), (next_x, next_y) in zip(
            path_to_exit, path_to_exit[1:]
        )
    )

    return (direction_str, path_to_exit)


def two_way_breadth_first_search(
    entry: Coord,
    exit: Coord,
    maze: list[list[int]],
    animation: Callable[[list[tuple[int, int]]], None] | None = None,
) -> tuple[str, list[Coord]] | None:
    """Algorithm using two-way, from both entry and exit breadth first search
    to solve the maze

    Args:
        entry: `(x, y)` coordinates of the maze entry.
        exit: `(x, y)` coordinates of the maze exit.
        maze: 2D-list of the wall-condition of each coordinates.

    Return:
        A string of directions for the shortest path from entry to exit
    """
    if entry == exit:
        return "", [entry]

    prev_cells_dict_from_entry: dict[Coord, Coord] = {}
    prev_cells_dict_from_exit: dict[Coord, Coord] = {}
    visited_cells_from_entry: set[Coord] = {entry}
    visited_cells_from_exit: set[Coord] = {exit}
    to_print: list[tuple[int, int]] = [entry, exit]

    next_valid_cells_from_entry: set[Coord] = get_next_valid_cells(
        maze=maze,
        visited_cells=visited_cells_from_entry,
        prev_cells_dict=prev_cells_dict_from_entry,
        cells_to_check={entry},
        animation=animation,
        to_print=to_print
    )
    next_valid_cells_from_exit: set[Coord] = get_next_valid_cells(
        maze=maze,
        visited_cells=visited_cells_from_exit,
        prev_cells_dict=prev_cells_dict_from_exit,
        cells_to_check={exit},
        animation=animation,
        to_print=to_print
    )

    meet: Coord | None = None
    while (
        next_valid_cells_from_entry
        and next_valid_cells_from_exit
        and meet is None
    ):
        last_visited_from_entry: set[Coord] = next_valid_cells_from_entry
        next_valid_cells_from_entry = get_next_valid_cells(
            maze=maze,
            visited_cells=visited_cells_from_entry,
            prev_cells_dict=prev_cells_dict_from_entry,
            cells_to_check=last_visited_from_entry,
            animation=animation,
            to_print=to_print
        )
        meet = next(
            (
                cell
                for cell in visited_cells_from_entry
                if cell in visited_cells_from_exit
            ),
            None,
        )

        if meet is None:
            last_visited_from_exit: set[Coord] = next_valid_cells_from_exit
            next_valid_cells_from_exit = get_next_valid_cells(
                maze=maze,
                visited_cells=visited_cells_from_exit,
                prev_cells_dict=prev_cells_dict_from_exit,
                cells_to_check=last_visited_from_exit,
                animation=animation,
                to_print=to_print
            )
            meet = next(
                (
                    cell
                    for cell in visited_cells_from_entry
                    if cell in visited_cells_from_exit
                ),
                None,
            )

    if meet is None:
        return None

    path_from_entry: list[Coord] = [meet]
    current_cell: Coord = meet
    while current_cell != entry:
        current_cell = prev_cells_dict_from_entry[current_cell]
        path_from_entry.append(current_cell)
    path_from_entry = list(reversed(path_from_entry))

    path_from_exit: list[Coord] = [meet]
    current_cell = meet
    while current_cell != exit:
        current_cell = prev_cells_dict_from_exit[current_cell]
        path_from_exit.append(current_cell)

    path_from_entry.extend(path_from_exit[1:])

    direction_str_by_offset = {
        (0, -1): "N",
        (1, 0): "E",
        (0, 1): "S",
        (-1, 0): "W",
    }
    direction_str: str = "".join(
        direction_str_by_offset[(next_x - curr_x, next_y - curr_y)]
        for (curr_x, curr_y), (next_x, next_y) in zip(
            path_from_entry, path_from_entry[1:]
        )
    )

    return (direction_str, path_from_entry)
