# Minimum Spanning Tree Blitz — fastest solver

![bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)
![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/YunobiAirdrop/makefun-mst-blitz/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/YunobiAirdrop/makefun-mst-blitz/reward.svg)

Entry for the [Minimum Spanning Tree Blitz bounty](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
on make.fun.

`main.py` (Python 3.13, standard library only) reads the graph from the sole
file in `/input`, computes the exact total weight of a minimum spanning tree
(or `-1` when disconnected), and writes it to the matching file in `/output`.

Approach: bulk-parse all integers at once, pack each edge into a single
integer `(w << 32) | (u << 16) | v` so sorting is a plain integer sort, then
run Kruskal with union-find (path halving, union by size), stopping as soon
as `n - 1` edges are taken. Weights and the total stay exact Python integers
throughout, so answers beyond 2^63 are written in full.

MIT licensed; see `LICENSE`.
