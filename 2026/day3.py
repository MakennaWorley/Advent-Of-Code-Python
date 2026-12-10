from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day3.txt"
grid = input_path.read_text().splitlines()

trees = {
    (r, c)
    for r, line in enumerate(grid)
    for c, ch in enumerate(line)
    if ch == "#"
}

aligned_squares = 0
all_squares_x4 = 0

for r1, c1 in trees:
    for r2, c2 in trees:
        if (r1, c1) == (r2, c2):
            continue

        dr = r2 - r1
        dc = c2 - c1

        if dr == 0 and dc > 0:
            if (r1 + dc, c1) in trees and (r2 + dc, c2) in trees:
                aligned_squares += 1

        p3 = (r2 - dc, c2 + dr)
        p4 = (r1 - dc, c1 + dr)
        if p3 in trees and p4 in trees:
            all_squares_x4 += 1

print(aligned_squares)
print(all_squares_x4 // 4)