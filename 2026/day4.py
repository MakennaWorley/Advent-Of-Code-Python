from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day4.txt"
lines = input_path.read_text().splitlines()


def min_instructions(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        for offset in range(period):
            known = {ch for ch in barcode[offset::period] if ch != "?"}
            if len(known) > 1:
                break
        else:
            return period

    return len(barcode)


part1 = sum(min_instructions(line.strip()) for line in lines if line.strip())

giant_barcode = "".join(line.strip() for line in lines)
part2 = min_instructions(giant_barcode)

print(part1)
print(part2)