from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day7.txt"
lines = input_path.read_text().splitlines()

rules: dict[str, tuple] = {}

for line in lines:
    if not line.strip():
        continue
    # e.g., "A is at 10606,13707", "B is +17,-161 from A", "D is between E and B"
    name, rest = line.strip().split(" is ")
    match rest.split():
        case ["at", xy]:
            x, y = map(int, xy.split(","))
            rules[name] = ("at", x, y)
        case [dxy, "from", ref]:
            dx, dy = map(int, dxy.split(","))
            rules[name] = ("from", dx, dy, ref)
        case ["between", ref1, "and", ref2]:
            rules[name] = ("between", ref1, ref2)

memo: dict[str, tuple[int, int]] = {}


def resolve(name: str) -> tuple[int, int]:
    if name in memo:
        return memo[name]

    match rules[name]:
        case ("at", x, y):
            pos = (x, y)
        case ("from", dx, dy, ref):
            rx, ry = resolve(ref)
            pos = (rx + dx, ry + dy)
        case ("between", ref1, ref2):
            x1, y1 = resolve(ref1)
            x2, y2 = resolve(ref2)
            pos = ((x1 + x2) // 2, (y1 + y2) // 2)

    memo[name] = pos
    return pos


sx, sy = resolve("SHOVEL")
print(f"{sx},{sy}")