# 6B beats 600M by +0.020 on the first shard — the largest effect measured since the representation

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
