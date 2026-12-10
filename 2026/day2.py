from collections import defaultdict
from pathlib import Path

pattern = "roygbv"
input_path = Path(__file__).parent / "inputs" / "day2.txt"
program = input_path.read_text().strip()

pos = 0
total_distance1 = 0
total_distance2 = 0

remaining = defaultdict(int)
for color in program:
    remaining[color] += 1

for target in program:
    seen = set()
    while target not in seen:
        pos += 1
        total_distance1 += 1
        seen.add(pattern[pos % 6])

for _ in program:
    for step in range(6, 0, -1):
        candidate = pattern[(pos + step) % 6]
        if remaining[candidate] > 0:
            remaining[candidate] -= 1
            pos += step
            total_distance2 += step
            break

print(total_distance1)
print(total_distance2)