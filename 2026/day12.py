import heapq
import re
from collections import deque
from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day12.txt"
raw_rooms = re.split(r'\n(?=Room ")', input_path.read_text().strip())

ROOT_ROOM = "T"
EXPANSIONS = 8

SIDES = ("L", "R", "T", "B")
SIDE_STEPS: dict[str, tuple[int, int, str]] = {
    "L": (0, -1, "R"),
    "R": (0, 1, "L"),
    "T": (-1, 0, "B"),
    "B": (1, 0, "T"),
}

DoorDistances = dict[str, dict[str, int | None]]

templates: dict[str, list[str]] = {}
layouts: dict[str, list[str]] = {}

for block in raw_rooms:
    header, *body = block.strip().splitlines()
    body = [line for line in body if line.strip()]
    half = len(body) // 2
    name = header.split('"')[1]
    templates[name] = body[:half]
    layouts[name] = body[half:]


def map_door_distances(layout: list[str]) -> DoorDistances:
    """Return the shortest walking distance between the middle doors of a mundane room."""
    size = len(layout)
    mid = size // 2
    doors = {"L": (mid, 0), "R": (mid, size - 1), "T": (0, mid), "B": (size - 1, mid)}
    distances: DoorDistances = {}

    for side, door in doors.items():
        seen = {door: 0}
        frontier: deque[tuple[int, int]] = deque([door])

        while frontier:
            curr_row, curr_col = frontier.popleft()
            for dr, dc, _ in SIDE_STEPS.values():
                adj_row, adj_col = curr_row + dr, curr_col + dc
                if (
                    0 <= adj_row < size
                    and 0 <= adj_col < size
                    and layout[adj_row][adj_col] == "."
                    and (adj_row, adj_col) not in seen
                ):
                    seen[(adj_row, adj_col)] = seen[(curr_row, curr_col)] + 1
                    frontier.append((adj_row, adj_col))

        distances[side] = {other: seen.get(pos) for other, pos in doors.items()}

    return distances


def expand_door_distances(room_distances: dict[str, DoorDistances]) -> dict[str, DoorDistances]:
    """Return the door distances of every room after one more recursive expansion.

    Each room becomes a grid of smaller rooms. Paths only need to enter and leave
    those smaller rooms through their middle doors, so we can search the grid using
    the door distances we already know for the smaller rooms.
    """
    expanded: dict[str, DoorDistances] = {}

    for name, template in templates.items():
        size = len(template)
        mid = size // 2
        doors = {"L": (mid, 0), "R": (mid, size - 1), "T": (0, mid), "B": (size - 1, mid)}
        expanded[name] = {}

        for start_side, (start_row, start_col) in doors.items():
            best: dict[tuple[int, int, str], int] = {(start_row, start_col, start_side): 0}
            priority_queue = [(0, start_row, start_col, start_side)]

            while priority_queue:
                dist, row, col, side = heapq.heappop(priority_queue)
                if dist > best[(row, col, side)]:
                    continue

                inside = room_distances[template[row][col]][side]
                for other_side, walk in inside.items():
                    state = (row, col, other_side)
                    if walk is not None and dist + walk < best.get(state, dist + walk + 1):
                        best[state] = dist + walk
                        heapq.heappush(priority_queue, (dist + walk, row, col, other_side))

                dr, dc, adj_side = SIDE_STEPS[side]
                adj_row, adj_col = row + dr, col + dc
                state = (adj_row, adj_col, adj_side)
                if (
                    0 <= adj_row < size
                    and 0 <= adj_col < size
                    and dist + 1 < best.get(state, dist + 2)
                ):
                    best[state] = dist + 1
                    heapq.heappush(priority_queue, (dist + 1, adj_row, adj_col, adj_side))

            expanded[name][start_side] = {
                end_side: 0 if end_side == start_side else best.get((*end_pos, end_side))
                for end_side, end_pos in doors.items()
            }

    return expanded


door_distances = {name: map_door_distances(layout) for name, layout in layouts.items()}
for _ in range(EXPANSIONS + 1):
    door_distances = expand_door_distances(door_distances)

print(door_distances[ROOT_ROOM]["L"]["R"])
