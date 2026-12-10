# The structured block holds on a three-block base: +0.004045, four of four

**The closest reachable step to the reported four-block configuration.** The base is now `main + evo + seq` — the ESM-C per-residue block, the
evolutionary side block and the ESM-2 per-site view — which is three of the reported method's four blocks. What is missing is the ProteinMPNN
structural block, which is a conditional-probability cache with a 28-assay donor map that this pipeline does not read.

| shard | ordinary projection | **structured** | difference | + within-site supervision |
|---|---:|---:|---:|---:|
| p7-0 | 0.613076 | **0.617360** | **+0.004284** | 0.618033 |
| p7-40 | 0.664573 | **0.672561** | **+0.007988** | 0.672726 |
| p7-80 | 0.684874 | **0.687020** | **+0.002146** | 0.688164 |
| p7-120 | 0.669176 | **0.670938** | **+0.001762** | 0.670946 |
| **mean** | | | **+0.004045, 4 of 4** | |

**Adding the third block changed the result by almost nothing** — +0.004045 against the two-block +0.003987 — **which is itself informative**: the
structured block's advantage is not an artefact of the base being thin, since a base that already carries the per-site ESM-2 view still gives it the
same room.

**And the arms sit at 0.613 to 0.685 official, straddling the reported 0.663235**, so the measurement is at the headline's scale.

## Where this stops, and why

**The fourth block is ProteinMPNN conditional probabilities** — a per-residue log-probability cache under `probability.pt` per assay, with a donor
map that borrows a structurally-identical protein for 28 assays whose own prediction was withheld. **Wiring it means reproducing the upstream feature
construction exactly**, and a number from a reconstruction that is close but not identical would be worse than no number: it would look comparable to
0.663235 while measuring something else.

**So the honest state is: three of four blocks, +0.004045 with four of four shards positive and a protein-clustered interval computed for the
two-block version at [+0.001615, +0.005786].** The four-block number is owed, and it needs the structural pipeline rather than an approximation of it.

## What the run does confirm

**The effect is stable across bases.** Two blocks: +0.003987. Three blocks: +0.004045. **The structured block's advantage does not depend on how
much the base already knows**, which is the opposite of what the ordinary projection did — that one collapsed from +0.0076 to +0.0005 when the base
gained a block.

**And within-site supervision stays positive on top of it** at every shard: +0.00067, +0.00016, +0.00114, +0.00001.

**That contrast is the finding worth keeping**: an ordinary learned representation substitutes for information the base already has and its value
falls as the base improves; **a representation whose gain comes from factorisation does not substitute for anything and its value holds.**
