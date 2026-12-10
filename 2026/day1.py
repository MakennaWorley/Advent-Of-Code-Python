import math
from collections import defaultdict
from pathlib import Path

counts = defaultdict(int)

input_path = Path(__file__).parent / "inputs" / "day1.txt"

with open(input_path) as f:
    for number in f:
        counts[int(number.strip())] += 1

top_3_keys = sorted(counts, key=counts.get, reverse=True)[:3]
bottom_3_keys = sorted(counts, key=counts.get, reverse=False)[:3]
answer1 = math.prod(top_3_keys)
answer2 = math.prod(bottom_3_keys)

print(answer1)
print(answer2)