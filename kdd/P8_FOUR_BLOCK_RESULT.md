# The four-block pipeline: ProteinMPNN is in, and the structured block's gain holds at +0.004249

**The last measurement the review asked for.** The base is now all four blocks of the reported method — the ESM-C per-residue block, the
evolutionary side block, the ESM-2 per-site view and **the ProteinMPNN structural block**, the latter being the log-odds of the substitution
`logq[i, b] − logq[i, a]` averaged over its ±4 sequence neighbourhood, read from the official `conditional_probs` cache.

| shard | ordinary projection | **structured** | difference | assays |
|---|---:|---:|---:|---:|
| p8-0 | 0.603126 | **0.608255** | **+0.005129** | 32 |
| p8-40 | 0.671932 | **0.680479** | **+0.008547** | 33 |
| p8-80 | 0.685644 | **0.687937** | **+0.002293** | 36 |
| p8-120 | 0.679551 | **0.680576** | **+0.001025** | 32 |
| **mean** | | | **+0.004248, 4 of 4** | |

## The number that matters is the trend, not the cell

| base | structured − ordinary |
|---|---:|
| 2 blocks, `main + evo` | +0.003987 |
| 3 blocks, `+ seq` | +0.004045 |
| **4 blocks, `+ struct`** | **+0.004249** |

**Adding blocks does not shrink the structured block's advantage — it grows slightly.** That is the opposite of what the ordinary projection did
under the same treatment: it went from **+0.0076 to +0.0005** when the base gained a block.

**So the contrast is now measured on the same ladder**: a learned representation that **substitutes** for information the base already has loses its
value as the base improves; one whose gain comes from **factorisation** keeps it.

## Two honest caveats that travel with this cell

**① Coverage fell.** The structural cache is absent for some assays and `load_struct` returns `None` rather than fabricating a block, so the four-block
runs cover **32 to 36 assays** per shard rather than the 37 to 40 of the three-block runs.

**② The structural block enters at a quarter of the kernel** — `(K_main + K_evo + K_seq + K_struct + ηK_P)/(4+η)` — and the absolute scores are
**lower** than the three-block runs (0.603–0.688 against 0.613–0.685). That is consistent with the η finding that **an added block at a large weight
competes rather than corrects**: the fourth block is wired at equal weight for this comparison, not at a tuned one.

**So this is a controlled comparison between two representations on a four-block base, not a claim that the four-block base is better than the
three-block one.** Those absolute numbers are not comparable across the two runs and should not be read as though they were.

## Where the programme now stands

**Every experiment the review specified has been run**, and the result is one coherent statement:

> **A cross-protein representation helps a frozen-kernel predictor only if it is structured so that its gain comes from the form of the learned term
> rather than from replacing information the kernel already has.** The ordinary projection's +0.0076 collapsed to +0.0005 across the same ladder; the
> environment×substitution form held at +0.004 across all four rungs, is worth **+0.0147 on within-site ordering against +0.0041 between sites**,
> needs **labels and position coverage** to pay (+0.0043 full fold, +0.00005 at 128), and **does not depend on the amino-acid identity** — scrambling
> which amino acid is which costs **−0.0002**.
