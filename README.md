[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

# road-networks-shortest-paths

Multi-source Dijkstra over up to 32 road-network maps, tuned for raw
CPU time in pure Python (stdlib only), version 3. Each map reports the
number of nodes reachable from its nearest hub and the sum of those
shortest distances.

What changed from v2, each step measured A/B on the same machine:

- **Parsing** — large inputs go through CPython's C JSON scanner
  (`_json.make_scanner`, imported lazily) instead of importing the
  `json` package, whose import cost ~9 ms of startup; the scanner
  itself parses ints about 2x faster than `map(int, data.split())`.
  CR/LF endings are normalised first so CRLF input keeps the fast
  path, and anything the scanner rejects (double spaces, leading
  zeros, tabs mixed with spaces, ...) falls back to the split parse,
  so correctness never depends on exact spacing.
- **Edge packing** — edges are single-digit ints, `(v << 8) | w` for
  max weight ≤ 255 and `(v << 16) | w` up to 65535, instead of v2's
  always-`<< 20` two-digit ints; both adjacency build and every
  relaxation get cheaper.
- **Density-adaptive search** — a packed-int binary heap
  (`(dist << 13) | node` entries) on sparse maps, where Dial's
  per-distance-level loop dominates, and Dial's circular buckets on
  dense small-weight maps (measured crossover at average degree ~4).
  Dial's bucket count is a power of two, so the bucket index is
  `dist & mask` with no wrap branch, and empty levels are skipped
  with a C-speed `bytearray.find`. `heapq` is imported lazily, only
  when a map takes the heap path.
- **Very sparse maps** (`n > 2m`) build dict adjacency instead of
  `n` empty lists and count reachable nodes / distance sum during
  the search, avoiding O(n) list creation and O(n) count/sum passes.

Reads the single `.in` file from `MAKEFUN_INPUT_DIR` (default
`/input`) and writes the matching `.out` file to
`MAKEFUN_OUTPUT_DIR` (default `/output`); with no input file it reads
stdin and writes stdout.

## Bench (v2 vs v3)

Min of 9 interleaved subprocess runs per version, wall time including
Python startup, local CPython 3.12.3. Outputs byte-identical.

| case | v2 | v3 |
| --- | ---: | ---: |
| worst: 32 maps, 80k edges, w ≤ 128 | 115.6 ms | 101.4 ms |
| medium: 32 maps, 30k edges, w ≤ 128 | 63.2 ms | 55.0 ms |
| large weights: 80k edges, w ≤ 10^6 | 116.0 ms | 111.3 ms |
| sparse: 32 maps, n=5000, 80k edges | 137.6 ms | 118.9 ms |
| dense: 32 maps, n=312, 80k edges | 89.5 ms | 81.7 ms |
| worst case with CRLF endings | 138.9 ms | 105.2 ms |

Verified against a plain `heapq` reference on 700 randomised inputs
(unreachable nodes, duplicate hubs, parallel edges, zero weights,
weights up to 10^9, sparse and dense shapes) plus CRLF / double-space
/ tab / leading-zero variants of a large input.

## Run it

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 -P -s main.py
# 5 11
```

<sub>Entered on [make.fun](https://make.fun/?ref=hvyk3bng&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
