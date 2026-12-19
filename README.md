[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

# road-networks-shortest-paths

Multi-source Dijkstra over up to 32 road-network maps, tuned for raw
CPU time in pure Python (stdlib only), version 2. The whole input is
parsed in one pass — large inputs go through the C JSON scanner with a
split-parse fallback for irregular whitespace — and edge columns are
split with strided slices. Edges are packed into single ints. Small
integer weights (max ≤ 256) use Dial's circular bucket array with a
bytearray of non-empty buckets and C-speed jumps over empty distance
levels; larger weights use a binary heap of packed
`(distance << shift) | node` entries. Reachable count and distance sum
come from C-level `count`/`sum` over the distance list.

Reads the single `.in` file from `MAKEFUN_INPUT_DIR` (default
`/input`) and writes the matching `.out` file to `MAKEFUN_OUTPUT_DIR`
(default `/output`); with no input file it reads stdin and writes
stdout.

## Run it

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 -P -s main.py
# 5 11
```

<sub>Entered on [make.fun](https://make.fun/?ref=hvyk3bng&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
