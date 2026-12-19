"""32 Road Networks: Fastest Python Shortest Paths (v3).

Multi-source Dijkstra from all hubs of each map (stdlib only).  Vs v2:
large inputs parse via CPython's C JSON scanner (_json, imported lazily
so small inputs pay neither its import nor json's ~9 ms) with CRLF
normalisation and split-parse fallback; edges pack as (v<<8)|w or
(v<<16)|w single-digit ints instead of v2's <<20; packed-int heap on
sparse maps, power-of-two Dial buckets on dense small-weight maps
(measured crossover at average degree ~4); dict adjacency plus
in-search counting when n > 2m.  Kept lean: this file is recompiled on
every run, so its size is part of the measured CPU time.
"""

import os
import sys

INF = 10 ** 15
DIAL_MIN_DEGREE = 4
DIAL_MAX_W = 255


class _ScanCtx:
    """Attribute bag the C JSON scanner reads its options from."""

    __slots__ = ("object_hook", "object_pairs_hook", "parse_int",
                 "parse_float", "parse_constant", "strict", "memo")

    def __init__(self):
        self.object_hook = None
        self.object_pairs_hook = None
        self.parse_int = int
        self.parse_float = float
        self.parse_constant = float
        self.strict = True
        self.memo = {}


_WS_TO_COMMA = bytes.maketrans(b" \n\t", b",,,")


def _parse(data):
    """Parse all whitespace-separated ints in *data* into a list."""
    if len(data) > 4096:
        try:
            from _json import make_scanner
            if b"\r" in data:
                data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            text = b"[" + data.translate(_WS_TO_COMMA).strip(b",") + b"]"
            return make_scanner(_ScanCtx())(text.decode("ascii"), 0)[0]
        except (ValueError, StopIteration, ImportError):
            pass  # irregular spacing / no _json: split parse below
    return list(map(int, data.split()))


def _dial8(adj, dist, hubs, max_w):
    """Dial's algorithm for max_w <= 255; adjacency codes are (v<<8)|w.

    Circular buckets, count a power of two above max_w so the bucket for
    a distance is ``dist & mask``.  A bytearray of non-empty buckets lets
    empty distance levels be skipped with a C-speed find().
    """
    size = 1
    while size <= max_w:
        size <<= 1
    mask = size - 1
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
                v = code >> 8
                nd = cur + (code & 255)
                if nd < dist[v]:
                    dist[v] = nd
                    bi = nd & mask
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
    """Binary-heap Dijkstra; adjacency codes are (v<<wbits)|w and heap
    entries are packed ints (dist<<shift)|node."""
    from heapq import heapify, heappop, heappush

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


def _heap_sparse(adj, dist, hubs, n, wbits, wmask):
    """Heap Dijkstra over dict adjacency for very sparse maps.

    Returns (reachable, total) counted as nodes are finalised, so no
    O(n) pass over dist is needed when most nodes are unreachable.
    """
    from heapq import heapify, heappop, heappush

    shift = 13 if n <= 8192 else (n - 1).bit_length()
    nmask = (1 << shift) - 1
    done = bytearray(n)
    heap = hubs[:]
    heapify(heap)
    push = heappush
    pop = heappop
    get = adj.get
    cnt = 0
    total = 0
    while heap:
        code = pop(heap)
        u = code & nmask
        d = code >> shift
        if done[u] or d != dist[u]:
            continue
        done[u] = 1
        cnt += 1
        total += d
        for e in get(u, ()):
            v = e >> wbits
            nd = d + (e & wmask)
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << shift) | v)
    return cnt, total


def solve_bytes(data):
    nums = _parse(data)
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
        dist = [INF] * n
        uniq = []
        for h in hubs:
            if 0 <= h < n and dist[h]:
                dist[h] = 0
                uniq.append(h)
        if not uniq:
            append_out("0 0")
            pos = end
            continue
        if not m:
            append_out(f"{len(uniq)} 0")
            pos = end
            continue
        us = nums[pos:end:3]
        vs = nums[pos + 1:end:3]
        ws = nums[pos + 2:end:3]
        pos = end
        max_w = max(ws)
        if max_w <= 255:
            wbits = 8
        elif max_w <= 65535:
            wbits = 16
        else:
            wbits = max_w.bit_length()
        wmask = (1 << wbits) - 1
        if n > 2 * m:
            # Very sparse: dict adjacency, count during the search.
            adj = {}
            for u, v, w in zip(us, vs, ws):
                lst = adj.get(u)
                if lst is None:
                    adj[u] = [(v << wbits) | w]
                else:
                    lst.append((v << wbits) | w)
            cnt, total = _heap_sparse(adj, dist, uniq, n, wbits, wmask)
            append_out(f"{cnt} {total}")
            continue
        adj = [[] for _ in range(n)]
        if wbits == 8:
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v << 8) | w)
        elif wbits == 16:
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v << 16) | w)
        else:
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v << wbits) | w)
        if max_w <= DIAL_MAX_W and m >= DIAL_MIN_DEGREE * n:
            _dial8(adj, dist, uniq, max_w)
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
