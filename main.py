"""32 Road Networks: Fastest Python Shortest Paths.

For each map, run one multi-source Dijkstra from all hubs at once and
report how many nodes are reachable and the sum of their shortest
distances.

Speed choices (CPU time is the score):
  * The whole input is parsed in C with map(int, data.split()).
  * Roads are stored as one packed int per road, (target << 20) | weight,
    which fits because target < 5000 and weight <= 1,000,000 < 2**20.
    Self-loops are dropped while building: with non-negative weights a
    road from a node to itself can never shorten any distance.
  * Heap entries are one packed int, (distance << 13) | node, so the
    C heap in _heapq compares plain ints instead of tuples.  Importing
    _heapq directly also skips compiling heapq.py on every run.
  * When every road in a map is short (weight <= 16, e.g. the
    zero-length-road maps), a bucket queue keyed by distance replaces
    the heap: nodes sharing a distance settle together and the heap
    only ever holds distinct distances.
  * Settling a node overwrites its distance with -1.  Distances are
    never negative, so no later road can "improve" a settled node,
    and a duplicate entry for it (a repeated hub, an equal-distance
    heap entry) fails the stale-entry check instead of counting the
    node twice or relaxing its roads again.
  * Both searches stop as soon as every node has settled instead of
    draining the queue: on dense maps and chains most of what is left
    in the heap at that point is stale entries for nodes whose final
    distance was found long before, and popping them is pure waste.
"""

import os
from _heapq import heappop, heappush

# The grader mounts exactly one input file in /input and reads the
# answer from /output/<same id>.out.  When /input is absent (running
# the public sample by hand) fall back to stdin/stdout.
try:
    _name = os.listdir("/input")[0]
    with open("/input/" + _name, "rb") as _f:
        _data = _f.read()
    _out_path = "/output/" + _name.rsplit(".", 1)[0] + ".out"
except OSError:
    import sys

    _data = sys.stdin.buffer.read()
    _out_path = None

_nums = list(map(int, _data.split()))
_pos = 1
_lines = []

for _ in range(_nums[0]):
    _n, _m, _s = _nums[_pos], _nums[_pos + 1], _nums[_pos + 2]
    _pos += 3
    _hubs = _nums[_pos:_pos + _s]
    _pos += _s

    if _s == _n and len(set(_hubs)) == _n:
        # Every node is a hub: all reachable at distance 0, and the
        # roads never need to be looked at.  (The set check keeps the
        # shortcut honest if a hub were ever listed twice; it only
        # runs when S == N, so it costs nothing on ordinary maps.)
        _pos += 3 * _m
        _lines.append("%d 0" % _n)
        continue

    _adj = [[] for _ in range(_n)]
    _end = _pos + 3 * _m
    _seg = _nums[_pos:_end]
    _pos = _end
    _max_w = 0
    for _u, _v, _w in zip(_seg[0::3], _seg[1::3], _seg[2::3]):
        if _u != _v:
            _adj[_u].append((_v << 20) | _w)
            if _w > _max_w:
                _max_w = _w

    _inf = 1 << 62
    _dist = [_inf] * _n
    _count = 0
    _total = 0

    if _max_w <= 16:
        # Bucket queue: dict from distance to the nodes settling there,
        # plus a small heap of the distinct distances present.
        for _h in _hubs:
            _dist[_h] = 0
        _buckets = {0: list(_hubs)}
        _keys = [0]
        while _keys and _count < _n:
            _d = heappop(_keys)
            _bucket = _buckets.get(_d)
            if _bucket is None:
                continue
            _i = 0
            while _i < len(_bucket) and _count < _n:
                _u = _bucket[_i]
                _i += 1
                if _dist[_u] != _d:
                    continue
                _dist[_u] = -1
                _count += 1
                _total += _d
                for _e in _adj[_u]:
                    _v = _e >> 20
                    _nd = _d + (_e & 1048575)
                    if _nd < _dist[_v]:
                        _dist[_v] = _nd
                        _b = _buckets.get(_nd)
                        if _b is None:
                            _buckets[_nd] = [_v]
                            heappush(_keys, _nd)
                        else:
                            _b.append(_v)
            del _buckets[_d]
    else:
        _heap = []
        for _h in _hubs:
            _dist[_h] = 0
            _heap.append(_h)
        _heap.sort()
        while _heap and _count < _n:
            _x = heappop(_heap)
            _d = _x >> 13
            _u = _x & 8191
            if _d != _dist[_u]:
                continue
            _dist[_u] = -1
            _count += 1
            _total += _d
            for _e in _adj[_u]:
                _v = _e >> 20
                _nd = _d + (_e & 1048575)
                if _nd < _dist[_v]:
                    _dist[_v] = _nd
                    heappush(_heap, (_nd << 13) | _v)

    _lines.append("%d %d" % (_count, _total))

_result = "\n".join(_lines) + "\n"
if _out_path is None:
    import sys

    sys.stdout.write(_result)
else:
    with open(_out_path, "w") as _f:
        _f.write(_result)
