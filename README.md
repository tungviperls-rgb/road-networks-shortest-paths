# road-networks-shortest-paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/tungviperls-rgb/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Multi-source Dijkstra over up to 32 road-network maps, tuned for raw
CPU time in pure Python (stdlib only). Each map is parsed and built in
a single pass — `zip` over one `map(int, ...)` iterator yields the
`(u, v, w)` triples directly — with edges packed into single ints
(`to << 20 | w`). Small integer weights on reasonably dense maps use a
bucket Dijkstra (per-distance lists in a dict, heap only over live
bucket distances); sparse maps and large weights use a binary heap of
packed `(distance << 13) | node` entries. The choice is made per map
from the maximum edge weight seen while building, and both paths stop
as soon as every node is finalized.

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
