# 6B on the first shard: +0.020, which the second shard cut to +0.006 in combination

**One shard, 26 assays, and this campaign has been here before.** Recorded now, before the other seven land, because the
distinction between "a result" and "a shard" is the thing this project has learned to keep straight.

## The measurement

Ridge re-selected per fold for both representations, same folds, same side block, same kernel, same recipe. The only
difference is which model produced the representation.

| representation | λ 0.03 | λ 0.1 | λ 0.3 | λ 1.0 |
|---|---:|---:|---:|---:|
| frozen ESM-C 600M, 9 × 1,152 | 0.557154 | 0.568965 | **0.572783** | 0.567298 |
| **frozen ESM-C 6B, 9 × 2,560** | 0.573767 | 0.587572 | **0.592645** | 0.587035 |
| | | | **+0.019862** | |

**Both peak at λ = 0.3, and 6B is ahead at every ridge tested** — which is the pattern a real effect makes and a
regularisation artefact does not.

## Why this is the result the campaign was waiting for

Every previous attempt to improve this model tried to change **how** it uses what it sees, and every one came back between
−0.0006 and −0.064. This changes **what it sees**, which is the only axis on which anything has ever worked: +0.040 for
per-residue reading, +0.0123 for the side block, and now **+0.020 for ten times the parameters in the same frozen position**.

**The contrastive experiment is the clean comparison.** It took the same 600M representation, learned a 256-dimension
geometry from 123,114 other-assay variants with ten million parameters, and lost **0.0636**. 6B takes the same information and
**adds** dimensions instead of compressing it, and gains 0.020. **The two results say the same thing from opposite directions.**

## What it would mean if it holds on all 217

The single model at 0.663235 would become roughly **0.683**, against Kermut's 0.657028 — a gap of about **+0.026**, and the
interval that currently spans **[−0.0058, +0.0144]** would very likely stop containing zero.

**That would change the paper's claim from a reproducible lead to a demonstrated improvement**, without changing a single
component of the method. The paper's thesis would be unchanged and better supported: the information is in what the kernel
sees.

## What must be true before any of that is written

1. **The other seven shards must agree.** This campaign has measured +0.0071 on one shard and −0.0006 on two others for the
   same component; +0.0026 from a weight sweep that was noise on a held-out split. **A single shard has never survived.**
2. **The gain must not be a ridge-scale artefact.** Both peak at the same λ and 6B wins at all four, which is reassuring but
   not decisive — the block is 2.2 times wider, and the length scale is proportional to block width, so the two
   representations are not compared at the same effective smoothing. **A length-scale sweep on one shard would settle it.**
3. **The recipe is 8 of 9 blocks.** The 6B block repeats the windowed difference for the unresolved slot exactly as the 600M
   block does, so the comparison is like-for-like — but both share the same unknown ninth block.

## The honest position tonight

**This is the first positive result in weeks and it is one shard of eight.** It is going in a document with its caveats
rather than into the paper, and the paper stays at 0.663 until the other seven land.

**If it holds, it is the best thing this campaign has found.** If it does not, the ledger gains one more line and the thesis
gains one more confirmation that only information matters — which is the same conclusion either way, reached from a different
direction.


---

# The second shard arrived, and it goes the other way

**Shard 189, 27 assays, same protocol, same ridge grid:**

| representation | λ 0.03 | λ 0.1 | λ 0.3 | λ 1.0 |
|---|---:|---:|---:|---:|
| frozen ESM-C 600M | 0.654865 | 0.665221 | **0.667579** | 0.660816 |
| frozen ESM-C 6B | 0.648384 | 0.658884 | **0.660539** | 0.654406 |
| | | | **−0.007040** | |

**Shard 0 said +0.019862. Shard 189 says −0.007040.** Weighted together over 53 assays the effect is **+0.006157** — a
third of the first shard, and shrinking as shards land.

## What this changes

**The document above was written anticipating exactly this**, which is the only reason it is worth anything now: the +0.020
was recorded as one shard of eight, the paper was not touched, and the sentence "a single shard has never survived in this
campaign" was already on the page.

**What it does not yet mean.** Two shards of eight is not an estimate — it is two draws from a heterogeneous panel, and this
campaign's own measurements of assay heterogeneity (seed variance 0.0029 against between-assay variance 0.0503) say that two
shards of 26 assays can disagree this much from sampling alone. **The six remaining shards decide.**

**What it does mean.** The probability that 6B delivers the +0.020 the first shard suggested is now low. **The realistic
possibilities are a small positive around +0.006, or nothing.** Neither would change the paper's claim, which is the single
model at 0.663 with an interval containing zero.

## The length-scale control is now more important, not less

If the true effect is near +0.006, **the 2.2-fold smoothing difference between the two blocks is the same order of magnitude
as the effect being measured.** The control running alongside is therefore no longer a sanity check on a large result — it is
the only thing that can distinguish a small real gain from the length scale, and on these two shards the sign already flips
between them.


---

# Five shards in: the effect is about +0.005 and the shards disagree by more than it

| shard | n | 600M | 6B | difference |
|---|---:|---:|---:|---:|
| 0 | 26 | 0.572783 | 0.592645 | **+0.019862** |
| 189 | 27 | 0.667579 | 0.660539 | **−0.007040** |
| 32 | 5 | 0.638709 | 0.636868 | **−0.001841** |
| 37 | 5 | 0.602343 | 0.618378 | **+0.016035** |
| 47 | 5 | 0.770158 | 0.758815 | **−0.011343** |
| **weighted, 68 assays** | | **0.631956** | **0.636965** | **+0.005009** |

**The per-shard differences span −0.011 to +0.020, a range three times the pooled effect.** Every shard peaks at λ = 0.3 for
both representations, which says the kernel is not mis-specified, but the sign of the comparison flips between shards of the
same size drawn from the same panel.

## What the numbers say

**A pooled effect of about +0.005**, which — if it survives to the full panel — is real but **half the smallest effect this
campaign has ever reported as established** (the structural block at +0.0069), and the same order as the assay heterogeneity
the protocol paper documents (between-assay variance 0.0503 against seed variance 0.0029).

**The 2.2-times smoothing difference is now the dominant confound.** The blocks are 9 × 1,152 and 9 × 2,560, and the kernel's
length scale is proportional to block width, so the two representations are compared at different effective smoothing. **At
+0.005, that difference is the same size as the effect being measured.** The length-scale control is no longer a formality.

## What this means for the paper

**Nothing yet, and probably nothing at all.** A +0.005 backbone gain would move 0.663 to about 0.668 against 0.657 — still a
lead whose interval very likely contains zero, and not a change in kind. **The paper's claim stays where it is.**

**What it does confirm** is the protocol: the single shard that produced +0.020 would have been reported as a result by any
run that stopped there, and this campaign's habit of writing the caveat before the other shards landed is the only reason it
is not in the draft.
