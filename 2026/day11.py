import re
from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day11.txt"
lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]

INSTRUCTION_PATTERN = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?"
)


def run_program(item_number: int) -> int:
    acc = item_number
    for line in lines:
        match = INSTRUCTION_PATTERN.fullmatch(line)
        add, subtract_from, comparison, limit = match.groups()

        if comparison == "<" and not acc < int(limit):
            continue
        if comparison == ">" and not acc > int(limit):
            continue

        acc = acc + int(add) if add is not None else int(subtract_from) - acc
    return acc


print(run_program(2026))


INFINITY = 10**30
TARGET_ITEM = 2026

possible_values: list[tuple[int, int]] = [(TARGET_ITEM, TARGET_ITEM)]

for line in reversed(lines):
    match = INSTRUCTION_PATTERN.fullmatch(line)
    add, subtract_from, comparison, limit = match.groups()

    run_low, run_high = -INFINITY, INFINITY
    if comparison == "<":
        run_high = int(limit) - 1
    elif comparison == ">":
        run_low = int(limit) + 1

    previous_ranges: list[tuple[int, int]] = []
    for low, high in possible_values:
        if add is not None:
            before_low, before_high = low - int(add), high - int(add)
        else:
            before_low, before_high = int(subtract_from) - high, int(subtract_from) - low

        before_low, before_high = max(before_low, run_low), min(before_high, run_high)
        if before_low <= before_high:
            previous_ranges.append((before_low, before_high))

        if low < run_low:
            previous_ranges.append((low, min(high, run_low - 1)))
        if high > run_high:
            previous_ranges.append((max(low, run_high + 1), high))

    merged_ranges: list[tuple[int, int]] = []
    for low, high in sorted(previous_ranges):
        if merged_ranges and low <= merged_ranges[-1][1] + 1:
            merged_ranges[-1] = (merged_ranges[-1][0], max(merged_ranges[-1][1], high))
        else:
            merged_ranges.append((low, high))
    possible_values = merged_ranges

print(sum(high - low + 1 for low, high in possible_values))
