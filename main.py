"""32 Road Networks: Fastest Python Shortest Paths (v2).

Multi-source Dijkstra from all hubs of each map.  Small edge weights use
Dial's algorithm with a circular bucket array (size max_w + 1) plus a
bytearray of non-empty buckets so empty distance levels are skipped with a
C-speed find() instead of a Python scan; large weights use a binary heap of
packed ints ((dist << shift) | node) to avoid tuple comparisons.  Adjacency
edges are packed ints ((v << wbits) | w).  The whole input is parsed in one
C-driven pass: list(map(int, data.split())), then strided slices split the
edge columns without per-token Python work.
"""

import os
import sys
from heapq import heapify, heappop, heappush

INF = 10 ** 15
# Dial's bucket array costs max_w + 1 lists per map; up to this weight the
# O(1) bucket push/pop beats heap sifting on dense maps.
DIAL_MAX_W = 256


def _dial(adj, dist, hubs, max_w, wbits, wmask):
    """Dial's algorithm: circular buckets, distances in [cur, cur+max_w].

    No pending-entry counter: after each distance level the next non-empty
    bucket is found with a C-speed bytearray find(), and the search failing
    is the termination condition.
    """
    size = max_w + 1
    buckets = [[] for _ in range(size)]
    nonempty = bytearray(size)
    buckets[0].extend(hubs)
    nonempty[0] = 1
    cur = 0
    idx = 0
    while True:
        bucket = buckets[idx]
        while bucket:
            u = bucket.pop()
            if dist[u] != cur:
                continue
            for code in adj[u]:
                v = code >> wbits
                w = code & wmask
                nd = cur + w
                if nd < dist[v]:
                    dist[v] = nd
                    bi = idx + w
                    if bi >= size:
                        bi -= size
                    buckets[bi].append(v)
                    nonempty[bi] = 1
        nonempty[idx] = 0
        nxt = nonempty.find(1, idx + 1)
        if nxt >= 0:
            cur += nxt - idx
            idx = nxt
        else:
            nxt = nonempty.find(1, 0, idx)
            if nxt < 0:
                return
            cur += size - idx + nxt
            idx = nxt


def _heap(adj, dist, hubs, n, wbits, wmask):
    """Binary-heap Dijkstra with packed-int heap entries."""
    shift = 13 if n <= 8192 else (n - 1).bit_length()
    nmask = (1 << shift) - 1
    heap = hubs[:]
    heapify(heap)
    push = heappush
    pop = heappop
    while heap:
        code = pop(heap)
        u = code & nmask
        d = code >> shift
        if d != dist[u]:
            continue
        for e in adj[u]:
            v = e >> wbits
            nd = d + (e & wmask)
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << shift) | v)


_WS_TO_COMMA = bytes.maketrans(b" \n\t\r", b",,,,")


def solve_bytes(data):
    if len(data) > 524288:
        # Large input: the C JSON scanner parses ints ~2x faster than
        # map(int, split) once whitespace becomes commas; the saving beats
        # the json import cost only above ~512 KiB, hence the threshold.
        # Irregular whitespace (double spaces, CRLF) makes invalid JSON
        # and falls back to the split parse, so correctness never depends
        # on the input's exact spacing.
        try:
            from json import loads
            nums = loads(b"[" + data.translate(_WS_TO_COMMA).strip(b",") + b"]")
        except ValueError:
            nums = list(map(int, data.split()))
    else:
        nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    total_nums = len(nums)
    out = []
    append_out = out.append
    for _ in range(t):
        if pos + 2 >= total_nums:
            break
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        us = nums[pos:end:3]
        vs = nums[pos + 1:end:3]
        ws = nums[pos + 2:end:3]
        pos = end
        max_w = max(ws) if ws else 0
        wbits = 20 if max_w < 1048576 else max_w.bit_length()
        wmask = (1 << wbits) - 1
        adj = [[] for _ in range(n)]
        for u, v, w in zip(us, vs, ws):
            adj[u].append((v << wbits) | w)
        dist = [INF] * n
        uniq = []
        for h in hubs:
            if 0 <= h < n and dist[h]:
                dist[h] = 0
                uniq.append(h)
        if uniq and m:
            if max_w <= DIAL_MAX_W:
                _dial(adj, dist, uniq, max_w, wbits, wmask)
            else:
                _heap(adj, dist, uniq, n, wbits, wmask)
        unreachable = dist.count(INF)
        total = sum(dist) - INF * unreachable
        append_out(f"{n - unreachable} {total}")
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    in_files = sorted(name for name in names if name.endswith(".in"))
    if in_files:
        name = in_files[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve_bytes(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_bytes(data))


if __name__ == "__main__":
    main()
