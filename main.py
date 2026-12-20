"""32 Road Networks: Fastest Python Shortest Paths (v4).

Multi-source Dijkstra per map, stdlib only.  GC disabled (many int
lists, no cycles); small weights use a distance-bucket dict or
for-loop Dial buckets by sampled max weight; large inputs parse via
the C JSON scanner with split fallback.  Lean: recompiled each run.
"""

import gc
import os
import sys

gc.disable()

INF = 10 ** 15


class _ScanCtx:
    """Attribute bag the C JSON scanner reads its options from."""

    object_hook = object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    memo = {}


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


def _dial(adj, dist, hubs):
    """Dial, weights <= 255, codes (v<<8)|w: 256 circular buckets
    iterated by for-loop (zero-weight appends land in the current
    bucket), empty levels skipped via bytearray.find."""
    buckets = [[] for _ in range(256)]
    nonempty = bytearray(256)
    find = nonempty.find
    buckets[0].extend(hubs)
    nonempty[0] = 1
    cur = 0
    idx = 0
    while True:
        bucket = buckets[idx]
        for u in bucket:
            if dist[u] != cur:
                continue
            for code in adj[u]:
                v = code >> 8
                nd = cur + (code & 255)
                if nd < dist[v]:
                    dist[v] = nd
                    bi = nd & 255
                    buckets[bi].append(v)
                    nonempty[bi] = 1
        buckets[idx] = []
        nonempty[idx] = 0
        nxt = find(1, idx + 1)
        if nxt >= 0:
            cur += nxt - idx
            idx = nxt
        else:
            nxt = find(1, 0, idx)
            if nxt < 0:
                return
            cur += 256 - idx + nxt
            idx = nxt


def _bucket(adj, dist, hubs, wbits, wmask):
    """Bucket-dict Dijkstra: heap over distinct distances only,
    nodes iterated in bulk; wins when distances collide a lot.
    Current bucket stays in the dict, so zero-weight relaxations
    append to the list being iterated."""
    from heapq import heappop, heappush

    buckets = {0: hubs[:]}
    bheap = [0]
    get = buckets.get
    push = heappush
    pop = heappop
    while bheap:
        d = pop(bheap)
        bucket = buckets[d]
        for u in bucket:
            if d != dist[u]:
                continue
            for e in adj[u]:
                v = e >> wbits
                nd = d + (e & wmask)
                if nd < dist[v]:
                    dist[v] = nd
                    b = get(nd)
                    if b is None:
                        buckets[nd] = [v]
                        push(bheap, nd)
                    else:
                        b.append(v)
        del buckets[d]


def _heap(adj, dist, hubs, wbits, wmask):
    """Packed-int binary-heap Dijkstra for large weights."""
    from heapq import heapify, heappop, heappush

    n = len(dist)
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


def _sparse(adj, dist, hubs, wbits, wmask):
    """Bucket Dijkstra over dict adjacency (very sparse maps);
    counts reachable/total during the search, no O(n) pass."""
    from heapq import heappop, heappush

    buckets = {0: hubs[:]}
    bheap = [0]
    get = buckets.get
    aget = adj.get
    push = heappush
    pop = heappop
    done = bytearray(len(dist))
    cnt = 0
    total = 0
    while bheap:
        d = pop(bheap)
        bucket = buckets[d]
        for u in bucket:
            if done[u] or d != dist[u]:
                continue
            done[u] = 1
            cnt += 1
            total += d
            for e in aget(u, ()):
                v = e >> wbits
                nd = d + (e & wmask)
                if nd < dist[v]:
                    dist[v] = nd
                    b = get(nd)
                    if b is None:
                        buckets[nd] = [v]
                        push(bheap, nd)
                    else:
                        b.append(v)
        del buckets[d]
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
        try:
            bytes(ws)  # C-speed proof that every weight fits in 8 bits
            small = True
        except ValueError:
            small = False
        if small:
            wbits = 8
        else:
            max_w = max(ws)
            wbits = 16 if max_w <= 65535 else max_w.bit_length()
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
            cnt, total = _sparse(adj, dist, uniq, wbits, wmask)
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
        if small:
            # Sampled max weight (<=256 probes) picks the search:
            # bucket-dict when distances collide a lot, else Dial.
            step = m // 256 or 1
            if max(ws[::step]) <= 96 or m >= 6 * n:
                _bucket(adj, dist, uniq, 8, 255)
            else:
                _dial(adj, dist, uniq)
        else:
            _heap(adj, dist, uniq, wbits, wmask)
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
        with open(f"{in_dir}/{name}", "rb") as f:
            data = f.read()
        result = solve_bytes(data)
        try:
            with open(f"{out_dir}/{name[:-3]}.out", "w") as f:
                f.write(result)
        except FileNotFoundError:
            os.makedirs(out_dir, exist_ok=True)
            with open(f"{out_dir}/{name[:-3]}.out", "w") as f:
                f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_bytes(data))


if __name__ == "__main__":
    main()
