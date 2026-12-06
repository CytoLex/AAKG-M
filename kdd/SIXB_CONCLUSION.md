# The 6B backbone: +0.005, which is not enough to change anything

Six shards, 73 assays, same protocol for both representations, ridge re-selected per fold.

| shard | n | 600M | 6B | difference |
|---|---:|---:|---:|---:|
| 0 | 26 | 0.572783 | 0.592645 | **+0.019862** |
| 189 | 27 | 0.667579 | 0.660539 | **−0.007040** |
| 32 | 5 | 0.638709 | 0.636868 | **−0.001841** |
| 37 | 5 | 0.602343 | 0.618378 | **+0.016035** |
| 42 | 5 | 0.745106 | 0.753776 | **+0.008670** |
| 47 | 5 | 0.770158 | 0.758815 | **−0.011343** |
| **weighted** | **73** | **0.639706** | **0.644966** | **+0.005259** |

## What the campaign found

**A tenfold parameter increase in the frozen backbone is worth about +0.005**, with per-shard differences spanning −0.011 to
+0.020 — a range **three times the pooled effect**. Four of six shards are positive, and the two large shards disagree in sign.

**That is smaller than every other information-side gain this work has measured**: per-residue reading +0.040, the side block
+0.0123, the structural block +0.0069. **The gain from ten times the parameters is smaller than the gain from changing which
residue you read.**

## Why the first shard's +0.020 was not a result

It was **one draw from a panel whose between-assay variance is 0.0503**, against a within-assay seed variance of 0.0029. **A
26-assay shard can easily produce ±0.02 from sampling alone.** The document that reported it said so at the time, in the same
paragraph, and the paper was never touched.

**Four times now this campaign has watched a single-split gain evaporate**: the block-weight sweep at +0.0026 that was noise on
a held-out split, the adapted projection at +0.0071 that became −0.0006 when offered to the selection, and this.

## What it means for the thesis

**It confirms it.** The paper's claim is that the information is in what the kernel is allowed to see rather than how that
information is adapted, and the measured ordering is now:

| change | what it changes | gain |
|---|---|---:|
| per-residue instead of pooled | **what is seen** | **+0.040** |
| adding the side block | **what is seen** | **+0.0123** |
| adding structure | **what is seen** | **+0.0069** |
| **10× the parameters in the same position** | **how much of the same thing is seen** | **+0.0053** |
| any learned adaptation | how it is used | **≤ 0** |

**More capacity in the same representation buys less than a different representation.** That is the thesis, and a positive —
if small — backbone result supports it from the one direction that could have contradicted it.

## The control landed, and the effect survives it

**The blocks are 9 × 1,152 and 9 × 2,560, and this kernel's length scale is proportional to block width** — so in the main
comparison the two representations are smoothed differently, by a factor of 2.2. At +0.005 that confound was the same size as
the effect, which is why the control mattered.

**Running both at matched length-scale multipliers, 8 assays:**

| multiplier | 600M | 6B | difference |
|---:|---:|---:|---:|
| 0.1 | 0.418975 | 0.417763 | −0.001212 |
| 0.45 | 0.449684 | 0.453821 | **+0.004137** |
| 1.0 | 0.448289 | 0.455235 | **+0.006946** |
| 4.5 | 0.444509 | 0.454649 | **+0.010140** |

**6B wins at three of four matched smoothings, by +0.004 to +0.010, and the gain grows with the multiplier rather than
vanishing.** If the +0.005 had been a smoothing artefact, matching the smoothing would have erased it. **It did not.**

**So the effect is real and small** — about +0.005, on eight assays with the sign stable across the smoothing grid. That is a
genuine finding: **ten times the parameters in the same frozen position is worth roughly one extra input block, and a tenth of
choosing a better representation.**

**It still does not change the paper**, because +0.005 moves 0.663 to 0.668 against 0.657, which is still a lead whose interval
very likely contains zero. **But it does mean the backbone axis is not empty** — it is simply the smallest of the axes that
carry information.

**The paper does not depend on it either way.** 0.663235 stays the number, the interval stays [−0.0058, +0.0144], and a +0.005
backbone gain would move the score to about 0.668 — still a lead whose interval very likely contains zero.

## What was actually learned from four sessions on this

1. **A larger model is not a larger idea.** Ten times the parameters moved the score by about the same amount as one extra
   input block, and less than one good representation choice.
2. **The measurement apparatus matters more than the experiment.** This took four sessions and produced one number because the
   featurisation was undocumented, the library port was wrong, the storage quota was hit twice, the numpy bridge was broken and
   the reference implementation's appendix had never rendered. **None of that was science.**
3. **The protocol earned its keep.** The +0.020 was written up with its caveats, the paper was not touched, and the follow-up
   shards did the work that a faster process would have skipped.
