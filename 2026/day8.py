from pathlib import Path

input_path = Path(__file__).parent / "inputs" / "day8.txt"
lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]

seed = ""
start = 0
length = 0

for line in lines:
    key, val = line.split(": ")
    match key:
        case "Seed":
            seed = val
        case "Password start":
            start = int(val)
        case "Password length":
            length = int(val)

s = seed
target_len = start - 1 + length
step = 1

while len(s) < target_len:
    chunk = s[step - 1 : 2 * step - 1]
    s += chunk[::-1]
    step += 1

password = s[start - 1 : target_len]
print(password)

start_p2 = start + 100_000_000_000_000
max_idx = start_p2 - 1 + length - 1

s = seed
lengths = [len(s)]
step = 1

while len(s) < 2 * step - 1 and lengths[-1] <= max_idx:
    s += s[step - 1 : 2 * step - 1][::-1]
    lengths.append(len(s))
    step += 1

curr_len = lengths[-1]
while curr_len <= max_idx:
    curr_len += step
    lengths.append(curr_len)
    step += 1

password_chars = []
for offset in range(length):
    idx = start_p2 - 1 + offset
    n = len(lengths) - 1

    while idx >= len(s):
        while lengths[n - 1] > idx:
            n -= 1
        prev_len = lengths[n - 1]
        k = idx - prev_len
        idx = (2 * n - 2) - k

    password_chars.append(s[idx])

print("".join(password_chars))