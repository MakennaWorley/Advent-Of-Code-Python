import heapq
import math
from collections import deque
from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day10.txt"
raw_regions = input_path.read_text().strip().split("\n\n")

DIRECTION_OFFSETS: dict[str, tuple[int, int]] = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}

UNREACHABLE_DISTANCE = 10**9


def parse_region(
    block: str,
) -> tuple[
    int,
    int,
    set[tuple[int, int]],
    tuple[tuple[int, int], ...],
    frozenset[tuple[int, int]],
]:
    grid = [list(line.strip()) for line in block.splitlines() if line.strip()]
    rows = len(grid)
    cols = len(grid[0])

    crystals: set[tuple[int, int]] = set()
    robots: list[tuple[int, int]] = []
    shelters: set[tuple[int, int]] = set()

    for row in range(rows):
        for col in range(cols):
            tile = grid[row][col]
            if tile == "#":
                crystals.add((row, col))
            elif tile == "@":
                robots.append((row, col))
            elif tile == "S":
                shelters.add((row, col))

    return rows, cols, crystals, tuple(sorted(robots)), frozenset(shelters)


def map_shelter_distances(
    rows: int,
    cols: int,
    crystals: set[tuple[int, int]],
    shelter: tuple[int, int],
) -> dict[tuple[int, int], int]:
    """Return the shortest path distance from a shelter to every reachable tile."""
    distances: dict[tuple[int, int], int] = {shelter: 0}
    frontier: deque[tuple[int, int]] = deque([shelter])

    while frontier:
        curr_row, curr_col = frontier.popleft()
        next_distance = distances[(curr_row, curr_col)] + 1

        for dr, dc in DIRECTION_OFFSETS.values():
            adj_row, adj_col = curr_row + dr, curr_col + dc
            adj_pos = (adj_row, adj_col)
            if (
                0 <= adj_row < rows
                and 0 <= adj_col < cols
                and adj_pos not in crystals
                and adj_pos not in distances
            ):
                distances[adj_pos] = next_distance
                frontier.append(adj_pos)

    return distances


def find_min_assignment_cost(cost_matrix: list[list[int]]) -> int:
    """Return the minimum total cost to assign each robot to a distinct shelter."""
    count = len(cost_matrix)
    row_potential = [0] * (count + 1)
    col_potential = [0] * (count + 1)
    matched_row = [0] * (count + 1)
    previous_col = [0] * (count + 1)

    for robot_idx in range(1, count + 1):
        matched_row[0] = robot_idx
        curr_col = 0
        min_slack = [float("inf")] * (count + 1)
        visited_cols = [False] * (count + 1)

        while True:
            visited_cols[curr_col] = True
            curr_row = matched_row[curr_col]
            delta = float("inf")
            next_col = 0

            for col in range(1, count + 1):
                if not visited_cols[col]:
                    reduced_cost = (
                        cost_matrix[curr_row - 1][col - 1]
                        - row_potential[curr_row]
                        - col_potential[col]
                    )
                    if reduced_cost < min_slack[col]:
                        min_slack[col] = reduced_cost
                        previous_col[col] = curr_col
                    if min_slack[col] < delta:
                        delta = min_slack[col]
                        next_col = col

            for col in range(count + 1):
                if visited_cols[col]:
                    row_potential[matched_row[col]] += delta
                    col_potential[col] -= delta
                else:
                    min_slack[col] -= delta

            curr_col = next_col
            if matched_row[curr_col] == 0:
                break

        while True:
            prev_col = previous_col[curr_col]
            matched_row[curr_col] = matched_row[prev_col]
            curr_col = prev_col
            if curr_col == 0:
                break

    return int(-col_potential[0])


def find_minimum_instructions(
    rows: int,
    cols: int,
    crystals: set[tuple[int, int]],
    initial_robots: tuple[tuple[int, int], ...],
    shelters: frozenset[tuple[int, int]],
) -> int:
    """Return the fewest single-robot moves required to place all robots on shelters."""
    shelter_distance_maps = [
        map_shelter_distances(rows, cols, crystals, shelter)
        for shelter in shelters
    ]

    def estimate_remaining_moves(positions: tuple[tuple[int, int], ...]) -> int:
        cost_matrix = [
            [
                distance_map.get(robot_pos, UNREACHABLE_DISTANCE)
                for distance_map in shelter_distance_maps
            ]
            for robot_pos in positions
        ]
        return find_min_assignment_cost(cost_matrix)

    start_state = tuple(sorted(initial_robots))
    priority_queue: list[tuple[int, int, tuple[tuple[int, int], ...]]] = [
        (estimate_remaining_moves(start_state), 0, start_state)
    ]
    fewest_moves_to_state: dict[tuple[tuple[int, int], ...], int] = {start_state: 0}

    while priority_queue:
        _, neg_moves, current_positions = heapq.heappop(priority_queue)
        moves_so_far = -neg_moves

        if moves_so_far > fewest_moves_to_state.get(current_positions, UNREACHABLE_DISTANCE):
            continue

        if all(pos in shelters for pos in current_positions):
            return moves_so_far

        occupied_positions = set(current_positions)
        for idx, (curr_row, curr_col) in enumerate(current_positions):
            for dr, dc in DIRECTION_OFFSETS.values():
                adj_row, adj_col = curr_row + dr, curr_col + dc
                adj_pos = (adj_row, adj_col)
                if (
                    0 <= adj_row < rows
                    and 0 <= adj_col < cols
                    and adj_pos not in crystals
                    and adj_pos not in occupied_positions
                ):
                    next_positions = tuple(
                        sorted(
                            current_positions[:idx]
                            + (adj_pos,)
                            + current_positions[idx + 1 :]
                        )
                    )
                    next_moves = moves_so_far + 1
                    if next_moves < fewest_moves_to_state.get(
                        next_positions, UNREACHABLE_DISTANCE
                    ):
                        fewest_moves_to_state[next_positions] = next_moves
                        priority = next_moves + estimate_remaining_moves(next_positions)
                        heapq.heappush(priority_queue, (priority, -next_moves, next_positions))

    raise ValueError("No valid sequence of moves places all robots into shelters.")


region_instruction_counts = [
    find_minimum_instructions(*parse_region(block))
    for block in raw_regions
    if block.strip()
]
total_instruction_product = math.prod(region_instruction_counts)
print(total_instruction_product)

def build_robot_moves(
    rows: int,
    cols: int,
    crystals: set[tuple[int, int]],
    start: tuple[int, int],
) -> dict[tuple[int, int], tuple[tuple[int, int], ...]]:
    """Return where a lone robot ends up for each direction, from every tile it can reach."""
    moves: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
    frontier: list[tuple[int, int]] = [start]

    while frontier:
        curr_row, curr_col = frontier.pop()
        if (curr_row, curr_col) in moves:
            continue
        destinations = []
        for dr, dc in DIRECTION_OFFSETS.values():
            adj_row, adj_col = curr_row + dr, curr_col + dc
            if (
                0 <= adj_row < rows
                and 0 <= adj_col < cols
                and (adj_row, adj_col) not in crystals
            ):
                destinations.append((adj_row, adj_col))
            else:
                destinations.append((curr_row, curr_col))
        moves[(curr_row, curr_col)] = tuple(destinations)
        frontier.extend(destinations)

    return moves


def map_broadcasts_to_shelter(
    moves: dict[tuple[int, int], tuple[tuple[int, int], ...]],
    shelters: frozenset[tuple[int, int]],
) -> dict[tuple[int, int], int]:
    """Return the fewest instructions that put a lone robot on a shelter from each tile."""
    reverse_moves: dict[tuple[int, int], list[tuple[int, int]]] = {pos: [] for pos in moves}
    for pos, destinations in moves.items():
        for destination in destinations:
            reverse_moves[destination].append(pos)

    start_tiles = [pos for pos in moves if pos in shelters]
    distances: dict[tuple[int, int], int] = {pos: 0 for pos in start_tiles}
    frontier: deque[tuple[int, int]] = deque(start_tiles)

    while frontier:
        pos = frontier.popleft()
        for prev_pos in reverse_moves[pos]:
            if prev_pos not in distances:
                distances[prev_pos] = distances[pos] + 1
                frontier.append(prev_pos)

    return distances


def find_minimum_broadcasts(
    rows: int,
    cols: int,
    crystals: set[tuple[int, int]],
    initial_robots: tuple[tuple[int, int], ...],
    shelters: frozenset[tuple[int, int]],
) -> int:
    """Return the fewest broadcast instructions required to place all robots on shelters.

    Every robot sits in its own sealed-off pocket, so robots never block each other
    and each one can be tracked on its own.
    """
    robot_moves = [build_robot_moves(rows, cols, crystals, robot) for robot in initial_robots]
    robot_distances = [map_broadcasts_to_shelter(moves, shelters) for moves in robot_moves]

    def estimate_remaining_instructions(positions: tuple[tuple[int, int], ...]) -> int:
        return max(
            distances.get(pos, UNREACHABLE_DISTANCE)
            for pos, distances in zip(positions, robot_distances)
        )

    priority_queue: list[tuple[int, int, tuple[tuple[int, int], ...]]] = [
        (estimate_remaining_instructions(initial_robots), 0, initial_robots)
    ]
    fewest_instructions_to_state: dict[tuple[tuple[int, int], ...], int] = {initial_robots: 0}

    while priority_queue:
        _, neg_instructions, current_positions = heapq.heappop(priority_queue)
        instructions_so_far = -neg_instructions

        if instructions_so_far > fewest_instructions_to_state[current_positions]:
            continue

        if all(pos in shelters for pos in current_positions):
            return instructions_so_far

        for direction_idx in range(len(DIRECTION_OFFSETS)):
            next_positions = tuple(
                moves[pos][direction_idx] for pos, moves in zip(current_positions, robot_moves)
            )
            next_instructions = instructions_so_far + 1
            if next_instructions < fewest_instructions_to_state.get(
                next_positions, UNREACHABLE_DISTANCE
            ):
                fewest_instructions_to_state[next_positions] = next_instructions
                priority = next_instructions + estimate_remaining_instructions(next_positions)
                heapq.heappush(priority_queue, (priority, -next_instructions, next_positions))

    raise ValueError("No valid broadcast sequence places all robots into shelters.")


region_broadcast_counts = [
    find_minimum_broadcasts(*parse_region(block))
    for block in raw_regions
    if block.strip()
]
total_broadcast_product = math.prod(region_broadcast_counts)
print(total_broadcast_product)
