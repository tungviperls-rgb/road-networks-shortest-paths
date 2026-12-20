[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

# road-networks-shortest-paths

Multi-source Dijkstra over up to 32 road-network maps, tuned for raw
CPU time in pure Python (stdlib only), version 4. Each map reports the
number of nodes reachable from its nearest hub and the sum of those
shortest distances.

Bounty: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

What changed from v3, each step measured A/B on the same machine:

- **GC disabled** — the process builds hundreds of thousands of int
  lists (adjacency, buckets, distances) and no reference cycles, so
  cyclic-GC scans are pure overhead: measured 4–19% of solve time
  depending on shape (worst on sparse/medium inputs). `gc` is already
  loaded at interpreter startup, so disabling it is free.
- **Bucket-dict search** for small weights — a dict of
  distance → node list with a heap only over distinct distances, and
  each bucket's nodes iterated in bulk. It beats both the packed-int
  heap and Dial when distances collide a lot (small weights, dense
  maps). The current bucket stays in the dict while processed, so
  zero-weight relaxations append to the list being iterated.
- **For-loop Dial** — Dial's 256 circular buckets are now iterated
  with a for-loop and replaced, instead of `pop()` per node; empty
  levels are still skipped with a C-speed `bytearray.find`.
- **Sampled search choice** — `bytes(ws)` proves every weight fits in
  8 bits at C speed (about 2x faster than `max(ws)`), and a sampled
  max weight (≤256 probes) picks bucket-dict vs Dial; the sample can
  only affect speed, never correctness. Large weights keep the
  packed-int binary heap; very sparse maps (`n > 2m`) keep dict
  adjacency and count reachable/total during a bucket search.
- **Parsing** unchanged from v3: large inputs go through CPython's C
  JSON scanner (`_json.make_scanner`, imported lazily), CRLF endings
  normalised first, anything the scanner rejects falls back to the
  split parse, so correctness never depends on exact spacing.

Reads the single `.in` file from `MAKEFUN_INPUT_DIR` (default
`/input`) and writes the matching `.out` file to
`MAKEFUN_OUTPUT_DIR` (default `/output`); with no input file it reads
stdin and writes stdout.

## Bench (v3 vs v4)

Min of 11 interleaved subprocess runs per version, wall time including
Python startup, local CPython 3.12.3. Outputs byte-identical.

| case | v3 | v4 |
| --- | ---: | ---: |
| worst: 32 maps, n=625, 80k edges, w ≤ 128 | 94.2 ms | 91.1 ms |
| 32 maps, n=1000, 80k edges, w ≤ 128 | 108.4 ms | 93.9 ms |
| sparse: 32 maps, n=5000, 80k edges | 102.8 ms | 83.6 ms |
| dense: 32 maps, n=312, 80k edges, w ≤ 128 | 81.2 ms | 78.5 ms |
| medium: 32 maps, 30k edges, w ≤ 128 | 52.8 ms | 47.9 ms |
| large weights: 80k edges, w ≤ 10^6 | 116.9 ms | 107.2 ms |
| small weights: 80k edges, w ≤ 10 | 88.7 ms | 85.4 ms |
| w ≤ 255, 80k edges | 98.2 ms | 95.5 ms |
| single map n=5000, 25k edges, w ≤ 128 | 51.5 ms | 48.0 ms |

Verified against a plain `heapq` reference on 700 randomised inputs
(unreachable nodes, duplicate/out-of-range hubs, S=0, parallel edges,
self-loops, zero weights, weights up to 10^9, sparse and dense shapes)
plus CRLF / double-space / tab / leading-zero variants of a large
input; sample input gives `5 11`.

## Run it

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 -P -s main.py
# 5 11
```

<sub>Entered on [make.fun](https://make.fun/?ref=hvyk3bng&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
