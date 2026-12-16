# 32 Road Networks — Fastest Python Shortest Paths

[![32 Road Networks: Fastest Python Shortest Paths](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![Rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/wantakimax6/32-road-networks-fastest-python/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![Reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/wantakimax6/32-road-networks-fastest-python/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the [32 Road Networks: Fastest Python Shortest Paths](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) bounty on make.fun: given up to 32 weighted directed road networks, report for each map how many nodes are reachable from its dispatch hubs and the sum of their shortest distances. Least CPU time wins.

## Approach

One multi-source Dijkstra per map, seeded with all hubs at distance 0, tuned for CPython:

- **C-speed parsing** — the whole input is read at once and converted with `map(int, data.split())`.
- **Packed roads** — each road is a single int `(target << 20) | weight` in a per-node list; self-loops are dropped while building since they can never shorten a non-negative distance.
- **Packed heap entries** — `(distance << 13) | node`, so the C heap compares plain ints instead of tuples. Importing `_heapq` directly also skips compiling `heapq.py` on every run.
- **Bucket queue for short roads** — when every weight in a map is at most 16 (for example the zero-length-road maps), a dict of distance buckets replaces the heap, so nodes sharing a distance settle together.
- **All-hubs shortcut** — a map where every node is a hub answers `N 0` without touching its roads.
- **Early exit + settled sentinel** — settling a node overwrites its distance with `-1`, so duplicate or equal-distance queue entries fail the stale check instead of counting a node twice, and both searches stop the moment every node has settled rather than draining a heap full of stale entries (the common case on dense maps and chains).

The program reads the single file in `/input` and writes `/output/<id>.out`, as the grader expects; with no `/input` it falls back to stdin/stdout so the public sample can be run by hand:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
# 5 11
```

## Verification

- All three public examples from the kit (`ex1-brief`, `ex2-edges`, `p1-practice`) reproduce the reference output exactly.
- 300 randomized small cases (zero, small, medium and near-1,000,000 weights; parallel roads; self-loops; unreachable parts) match an independent Bellman–Ford brute force.
- Hand-built edge cases: single node, no roads, self-loops only, all-zero roads, parallel roads, isolated hub, and the brief's sample (`5 11`).
- The practice test and a synthetic largest-size test (5,000 nodes / 25,000 roads / 10 hubs plus a near-largest map) each run in roughly 0.1–0.2 s wall time including interpreter start, well inside the 0.75 s cap.

## License

MIT — see [LICENSE](LICENSE).
