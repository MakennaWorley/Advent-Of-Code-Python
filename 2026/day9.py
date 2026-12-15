from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day9.txt"
damaged_board = [
    list(line.strip())
    for line in input_path.read_text().splitlines()
    if line.strip()
]

rows = len(damaged_board)
cols = len(damaged_board[0])

TRACE_PORTS: dict[str, set[str]] = {
    "|": {"N", "S"},
    "-": {"E", "W"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"},
}

NEIGHBOR_OFFSETS: dict[str, tuple[int, int, str]] = {
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
    "E": (0, 1, "W"),
    "W": (0, -1, "E"),
}

BASE_PRINT_MICROSECONDS: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

expected_circuit_length = sum(
    tile != "#" for row in damaged_board for tile in row
)


def get_valid_traces(board: list[list[str]], row: int, col: int) -> list[str]:
    required_ports: set[str] = set()
    blocked_ports: set[str] = set()

    for direction, (dr, dc, opposite_port) in NEIGHBOR_OFFSETS.items():
        adj_row, adj_col = row + dr, col + dc
        if not (0 <= adj_row < rows and 0 <= adj_col < cols):
            blocked_ports.add(direction)
            continue

        neighbor_tile = board[adj_row][adj_col]
        if neighbor_tile == "#":
            blocked_ports.add(direction)
        elif neighbor_tile in TRACE_PORTS:
            if opposite_port in TRACE_PORTS[neighbor_tile]:
                required_ports.add(direction)
            else:
                blocked_ports.add(direction)

    return [
        trace_shape
        for trace_shape, ports in TRACE_PORTS.items()
        if required_ports.issubset(ports) and ports.isdisjoint(blocked_ports)
    ]


def has_disconnected_subloop(board: list[list[str]]) -> bool:
    """Return True if any closed trace loop excludes other trace tiles on the board."""
    checked_tiles: set[tuple[int, int]] = set()

    for row in range(rows):
        for col in range(cols):
            tile = board[row][col]
            if tile not in TRACE_PORTS or (row, col) in checked_tiles:
                continue

            segment_tiles: set[tuple[int, int]] = set()
            frontier = [(row, col)]
            is_closed_loop = True

            while frontier:
                curr_row, curr_col = frontier.pop()
                if (curr_row, curr_col) in segment_tiles:
                    continue
                segment_tiles.add((curr_row, curr_col))
                curr_tile = board[curr_row][curr_col]

                for direction in TRACE_PORTS[curr_tile]:
                    dr, dc, _ = NEIGHBOR_OFFSETS[direction]
                    next_row, next_col = curr_row + dr, curr_col + dc
                    next_tile = board[next_row][next_col]
                    if next_tile == ".":
                        is_closed_loop = False
                    elif (next_row, next_col) not in segment_tiles:
                        frontier.append((next_row, next_col))

            checked_tiles |= segment_tiles
            if is_closed_loop and len(segment_tiles) < expected_circuit_length:
                return True

    return False


def deduce_forced_traces(board: list[list[str]]) -> bool:
    """Fill every damaged tile with only one legal trace shape. Return False if invalid."""
    progress_made = True
    while progress_made:
        progress_made = False
        for row in range(rows):
            for col in range(cols):
                if board[row][col] != ".":
                    continue
                valid_options = get_valid_traces(board, row, col)
                if not valid_options:
                    return False
                if len(valid_options) == 1:
                    board[row][col] = valid_options[0]
                    progress_made = True

    return not has_disconnected_subloop(board)


def reconstruct_full_circuit(board: list[list[str]]) -> list[list[str]] | None:
    if not deduce_forced_traces(board):
        return None

    most_constrained_cell = None
    fewest_options = None

    for row in range(rows):
        for col in range(cols):
            if board[row][col] == ".":
                options = get_valid_traces(board, row, col)
                if not options:
                    return None
                if fewest_options is None or len(options) < len(fewest_options):
                    most_constrained_cell = (row, col)
                    fewest_options = options
                    if len(fewest_options) == 2:
                        break
        if fewest_options is not None and len(fewest_options) == 2:
            break

    if most_constrained_cell is None:
        return board

    row, col = most_constrained_cell
    for candidate_shape in fewest_options:
        branched_board = [line[:] for line in board]
        branched_board[row][col] = candidate_shape
        completed_board = reconstruct_full_circuit(branched_board)
        if completed_board is not None:
            return completed_board

    return None


def calculate_print_microseconds(board: list[list[str]]) -> int:
    total_microseconds = 0
    for row in range(rows):
        for col in range(cols):
            tile = board[row][col]
            if tile in BASE_PRINT_MICROSECONDS:
                position_factor = 1 + row + (1000 * col)
                total_microseconds += BASE_PRINT_MICROSECONDS[tile] * position_factor
    return total_microseconds


partially_repaired_board = [line[:] for line in damaged_board]
deduce_forced_traces(partially_repaired_board)
partial_print_time = calculate_print_microseconds(partially_repaired_board)
print(partial_print_time)

fully_repaired_board = reconstruct_full_circuit([line[:] for line in damaged_board])
full_print_time = calculate_print_microseconds(fully_repaired_board)
print(full_print_time)