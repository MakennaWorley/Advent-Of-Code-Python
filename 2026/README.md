## 2026 Advent Of Code Overview

This was my third year of Advent of Code, and it had 12 days again. This year leaned heavily on mathematical
modeling and on search problems whose naive state space was far too large to explore directly. I solved the early days
on my own, and used AI assistance for Day 7 Part 2, Day 10, Day 11 Part 2, and Day 12, mostly to find the key
insight that makes each of them tractable.

### Brute Force
Exhaustively enumerate all possibilities where inputs are small and pruning is unnecessary.

Days: 3, 4

Techniques:
- Pairwise enumeration of every tree, checking the remaining square corners with set lookups (Day 3)
- Rotating the vector between two trees by 90 degrees to find tilted squares, then dividing by 4 to remove duplicates (Day 3)
- Trying every possible period and offset until all known characters agree (Day 4)

Why used: Both inputs were small enough that checking every candidate was fast, and the hash set lookups kept the pair
enumeration cheap.

---

### Counting / Hashing
Summarize the input with a frequency table instead of working on the raw values.

Day: 1

Techniques:
- Frequency counting with `defaultdict`
- Sorting keys by count to take the most and least common values

Why used: The answer only depends on how many times each value appears, so counting removes the need to look at the
input order at all.

---

### Simulation / State Machines
Deterministic simulations where state evolves step-by-step.

Days: 2 (Part 1), 8 (Part 1), 11 (Part 1)

Techniques:
- Walking a pointer around a fixed ring until a target color appears (Day 2)
- Growing a string by repeatedly appending a reversed chunk until it is long enough (Day 8)
- Running an instruction list over a single accumulator with optional conditions (Day 11)

Why used: The problems define mechanical processes whose result is easiest to get by running them directly.

---

### Greedy Algorithms
Make locally optimal decisions that lead to correct global results.

Day: 2 (Part 2)

Techniques:
- Always taking the largest available step whose color still has remaining uses

Why used: Taking the biggest step first is never worse here, so a single pass gives the optimal result.

---

### Heuristic / Guided Brute Force
Search-based solutions that reduce the brute-force space using heuristics, pruning, or randomness.

Day: 9

Techniques:
- Constraint propagation: filling any damaged tile that has exactly one legal trace shape
- Minimum-remaining-values (MRV) heuristic to pick the next tile to guess
- Backtracking with copies of the board
- Pruning when a tile has no options or a closed sub-loop leaves out other trace tiles

Why used: Guessing every damaged tile independently explodes quickly. Forced deductions and picking the most
constrained tile first keep the search small.

---

### Graph Search / Shortest Path
Explicit graph traversal using BFS, Dijkstra, A*, or augmented state graphs.

Days: 5, 6 (Part 1), 10

Techniques:
- Level-by-level BFS over reachable numbers, with button presses as edges and a cap to keep the space finite (Day 5)
- BFS from every corner node to find the middle node that is equidistant from all of them (Day 6)
- A* over sorted robot positions, using a minimum-cost assignment (Hungarian algorithm) as the heuristic (Day 10 Part 1)
- Breaking A* ties toward deeper states so the search dives to the goal instead of expanding every equally good state (Day 10)
- Reverse BFS from the shelters to get exact per-robot distances, used as the A* estimate for broadcast mode (Day 10 Part 2)

Why used: These problems are naturally about reachability or fewest-steps transitions. Day 10 in particular had a huge
joint state space, so a strong heuristic mattered more than the search itself.

---

### Dynamic Programming / Memoization
Avoid recomputation by caching overlapping subproblems.

Days: 7 (Part 1), 12

Techniques:
- Memoized recursive resolution of locations that depend on other locations (Day 7)
- Bottom-up tables of door-to-door distances for every room type, rebuilt once per recursive expansion (Day 12)
- Dijkstra over a grid of smaller rooms, using the previous level's table as edge weights (Day 12)
- Only tracking the doors in the middle of each side, since the best paths enter and leave rooms through them (Day 12)

Why used: Day 12's fully expanded map is trillions of cells wide. Building distances level by level makes the cost depend
on the number of expansions instead of the size of the map.

---

### Math / Algebra
Replace search or simulation with direct calculation.

Days: 6 (Part 2), 7 (Part 2), 8 (Part 2), 11 (Part 2)

Techniques:
- Recovering grid coordinates from BFS distances to two corners, then mapping them onto real coordinates by solving a 2x2
  linear system with determinants (Day 6)
- Treating every instruction as a linear equation and solving all of them together with Gauss-Jordan elimination over exact
  `Fraction`s, which resolves locations that only depend on each other in cycles (Day 7)
- Mapping an index around 10^14 back into the short string by repeatedly folding it through the mirrored segments (Day 8)
- Working backwards from the target item through each instruction, tracking every possible accumulator value as merged
  ranges and counting by range length (Day 11)

Why used: In each case the straightforward approach (following rules one at a time, building the string, running every
starting value) is either impossible or far too slow. Treating the problem as equations, index arithmetic, or ranges makes
the answer direct.
