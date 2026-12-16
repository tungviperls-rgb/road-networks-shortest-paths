import os
import sys
from heapq import heapify, heappop, heappush

INF = 1 << 62


def dijkstra_heap(adj, hubs, n):
    # Edges are packed as (to << 20) | w (w <= 10^6 < 2^20) and heap
    # entries as (distance << 13) | node (node < 5000 < 8192), so the
    # hot loops only ever move single ints around.
    dist = [INF] * n
    heap = []
    for h in hubs:
        if dist[h]:
            dist[h] = 0
            heap.append(h)
    heapify(heap)
    count = 0
    dist_sum = 0
    pop = heappop
    push = heappush
    while heap:
        entry = pop(heap)
        u = entry & 8191
        d = entry >> 13
        if d != dist[u]:
            continue
        count += 1
        dist_sum += d
        if count == n:
            break
        for e in adj[u]:
            v = e >> 20
            nd = d + (e & 1048575)
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 13) | v)
    return count, dist_sum


def dijkstra_bucket(adj, hubs, n):
    # Bucket Dijkstra for small integer weights: nodes wait in a dict
    # of per-distance lists and the heap only holds distances that
    # currently have a bucket, so most relaxations are a dict append
    # instead of a heap push. Finalized nodes get dist = -1, which
    # also makes every later relaxation into them fail its check.
    dist = [INF] * n
    buckets = {0: []}
    for h in hubs:
        if dist[h]:
            dist[h] = 0
            buckets[0].append(h)
    heap = [0]
    count = 0
    dist_sum = 0
    pop = heappop
    push = heappush
    while heap:
        d = pop(heap)
        bucket = buckets.get(d)
        if bucket is None:
            continue
        while bucket:
            u = bucket.pop()
            if dist[u] != d:
                continue
            dist[u] = -1
            count += 1
            dist_sum += d
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    other = buckets.get(nd)
                    if other is None:
                        buckets[nd] = [v]
                        push(heap, nd)
                    else:
                        other.append(v)
        del buckets[d]
        if count == n:
            break
    return count, dist_sum


def solve(data):
    toks = data.split()
    if not toks:
        return ""
    out_lines = []
    pos = 1
    for _ in range(int(toks[0])):
        n = int(toks[pos])
        m = int(toks[pos + 1])
        s = int(toks[pos + 2])
        pos += 3
        hubs = list(map(int, toks[pos:pos + s]))
        pos += s
        adj = [[] for _ in range(n)]
        # Convert and build in one pass: zip over a single map iterator
        # yields (u, v, w) triples without an intermediate int list,
        # and parsing one map at a time keeps the working set small.
        it = map(int, toks[pos:pos + 3 * m])
        pos += 3 * m
        max_w = 0
        for u, v, w in zip(it, it, it):
            adj[u].append((v << 20) | w)
            if w > max_w:
                max_w = w
        # Small weights on a reasonably dense map: bucket Dijkstra
        # wins. Sparse maps (chains) and large weights: packed heap.
        if max_w <= 128 and m >= 2 * n:
            count, dist_sum = dijkstra_bucket(adj, hubs, n)
        else:
            count, dist_sum = dijkstra_heap(adj, hubs, n)
        out_lines.append(f"{count} {dist_sum}")
    return "\n".join(out_lines) + "\n"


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
        result = solve(data)
        if not os.path.isdir(out_dir):
            os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "wb") as f:
            f.write(result.encode())
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
