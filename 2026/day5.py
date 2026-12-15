from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day5.txt"
raw = input_path.read_text().strip()

buttons = [token.strip("[]") for token in raw.split() if token.startswith("[")]


def press(val: int, btn: str, max_val: int | None = None) -> int:
    match btn:
        case "oct":
            nxt = int(oct(val)[2:])
        case "bksp":
            nxt = val // 10
        case s if s.startswith("*"):
            nxt = val * int(s[1:])
        case s if s.startswith("/"):
            nxt = val // int(s[1:])
        case s if "->" in s:
            old, new = s.split("->")
            nxt = int(str(val).replace(old, new))
        case _:
            nxt = int(btn) if val == 0 else int(f"{val}{btn}")

    if max_val is not None and nxt > max_val:
        return val
    return nxt


reachable_p1 = {0}
frontier = {0}
for _ in range(3):
    next_frontier = set()
    for val in frontier:
        for btn in buttons:
            nxt = press(val, btn)
            if nxt not in reachable_p1:
                reachable_p1.add(nxt)
                next_frontier.add(nxt)
    frontier = next_frontier

reachable_p2 = {0}
frontier = {0}
while frontier:
    next_frontier = set()
    for val in frontier:
        for btn in buttons:
            nxt = press(val, btn, max_val=9999)
            if nxt not in reachable_p2:
                reachable_p2.add(nxt)
                next_frontier.add(nxt)
    frontier = next_frontier

print(sum(reachable_p1))
print(sum(reachable_p2))