from fractions import Fraction
from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day7.txt"
lines = input_path.read_text().splitlines()

equations: list[tuple[dict[str, Fraction], tuple[Fraction, Fraction]]] = []

for line in lines:
    if not line.strip():
        continue
    name, rest = line.strip().split(" is ")
    match rest.split():
        case ["at", xy]:
            x, y = map(int, xy.split(","))
            coeffs, rhs = {name: 1}, (x, y)
        case [dxy, "from", ref]:
            dx, dy = map(int, dxy.split(","))
            coeffs, rhs = {name: 1, ref: -1}, (dx, dy)
        case ["between", ref1, "and", ref2]:
            coeffs = {name: 2}
            coeffs[ref1] = coeffs.get(ref1, 0) - 1
            coeffs[ref2] = coeffs.get(ref2, 0) - 1
            rhs = (0, 0)
    equations.append(
        ({k: Fraction(v) for k, v in coeffs.items() if v}, tuple(map(Fraction, rhs)))
    )

pivots: dict[str, tuple[dict[str, Fraction], tuple[Fraction, Fraction]]] = {}


def eliminate(coeffs, rhs, var, row):
    factor = coeffs[var]
    pc, (px, py) = row
    new = dict(coeffs)
    for k, v in pc.items():
        new[k] = new.get(k, 0) - factor * v
        if new[k] == 0:
            del new[k]
    return new, (rhs[0] - factor * px, rhs[1] - factor * py)


for coeffs, rhs in equations:
    for var, row in pivots.items():
        if var in coeffs:
            coeffs, rhs = eliminate(coeffs, rhs, var, row)
    if not coeffs:
        continue
    var = next(iter(coeffs))
    scale = coeffs[var]
    coeffs = {k: v / scale for k, v in coeffs.items()}
    rhs = (rhs[0] / scale, rhs[1] / scale)
    for other, row in pivots.items():
        if var in row[0]:
            pivots[other] = eliminate(*row, var, (coeffs, rhs))
    pivots[var] = (coeffs, rhs)

coeffs, (x, y) = pivots["X"]
assert coeffs == {"X": 1}, "X is not uniquely determined"
print(f"{x},{y}")
