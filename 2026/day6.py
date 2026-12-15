import math
from collections import defaultdict, deque
from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day6.txt"
lines = input_path.read_text().splitlines()

graph = defaultdict(set)
for line in lines:
    if not line.strip():
        continue
    node, neighbors = line.strip().split("-")
    for nb in neighbors.split(","):
        graph[node].add(nb)
        graph[nb].add(node)

n = math.isqrt(len(graph))


def bfs_distances(start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        curr = queue.popleft()
        for nxt in graph[curr]:
            if nxt not in dist:
                dist[nxt] = dist[curr] + 1
                queue.append(nxt)
    return dist


corners = [node for node, nbs in graph.items() if len(nbs) == 2]
corner_dists = [bfs_distances(c) for c in corners]

middle_light = next(
    node for node in graph if all(d[node] == n - 1 for d in corner_dists)
)
print(middle_light)

c00 = corners[0]
d00 = bfs_distances(c00)
c0n = next(c for c in corners if d00[c] == n - 1)
d0n = bfs_distances(c0n)

grid_pos = {}
for node in graph:
    r = (d00[node] + d0n[node] - (n - 1)) // 2
    c = d00[node] - r
    grid_pos[node] = (r, c)

targets = {
    "1": (47, 30),
    "2": (29, 59),
    "3": (56, 35),
}

r1, c1 = grid_pos["1"]
r2, c2 = grid_pos["2"]
r3, c3 = grid_pos["3"]

dr2, dc2 = r2 - r1, c2 - c1
dr3, dc3 = r3 - r1, c3 - c1

x1, y1 = targets["1"]
dx2, dy2 = targets["2"][0] - x1, targets["2"][1] - y1
dx3, dy3 = targets["3"][0] - x1, targets["3"][1] - y1

det = dr2 * dc3 - dr3 * dc2
ux = (dx2 * dc3 - dx3 * dc2) // det
vx = (dr2 * dx3 - dr3 * dx2) // det
uy = (dy2 * dc3 - dy3 * dc2) // det
vy = (dr2 * dy3 - dr3 * dy2) // det

r_target, c_target = grid_pos["2026"]
final_x = x1 + (r_target - r1) * ux + (c_target - c1) * vx
final_y = y1 + (r_target - r1) * uy + (c_target - c1) * vy

print(f"{final_x},{final_y}")