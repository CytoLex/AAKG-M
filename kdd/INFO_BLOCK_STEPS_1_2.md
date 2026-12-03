# Both information blocks fail, for the same reason

Two of the three planned information experiments are done and both are negative. What matters is that the two failures
have one cause, and it is not the one I predicted.

## Step 1 — the mean-pooled ESM-2 view

216 assays, λ 0.3:

| configuration | score | vs best |
|---|---:|---:|
| `plus_both` (current best) | **0.655022** | — |
| `plus_both_emb` (+ pooled) | 0.652304 | **−0.002718** |
| `plus_emb` (sparse base + pooled) | 0.650682 | +0.001632 over `base` |

The same block adds +0.0016 to a sparse model and subtracts 0.0027 from a rich one.

## Step 2 — structural geometry

A six-dimensional per-variant block built from the PDB coordinates: burial at the mutated sites (CA atoms within 10 Å,
mean/min/max), the number of mutated sites, distance to the centroid, and for multi-mutants the largest inter-site
distance. Gated on a numbering check — the PDB residue numbers were first compared against the wild-type residue implied by
the DMS mutant strings, and the block is only built when the identity mapping agrees on 90% of observed positions. That
gate passes for 108 of 217 assays; the probe showed 11 of 14 assays map at offset 0 with agreement 1.000 and one construct
is numbered differently.

Restricted to the 108 assays that actually received the block, because on the rest `plus_geom` is `plus_both` by
construction:

| configuration | score | n |
|---|---:|---:|
| `plus_both` | **0.621650** | 108 |
| `plus_geom` (+ geometry) | 0.606995 | 107 |
| `geom_only` (geometry instead of the structural block) | 0.590330 | 107 |
| **geometry effect** | **−0.014655** | |

**Geography makes it worse, by 0.0147.** Not marginal, and not the dilution of one extra block among six — `geom_only`,
which replaces the structural summary rather than adding to it, is worse still.

## The shared cause, and why my hypothesis was wrong

I predicted the model was information-starved: that adding whole views of the protein, especially geometry, would help
because it is absent. **Both blocks failed, and both are coarser summaries of information already present.**

- The mean-pooled ESM-2 vector is a whole-sequence average of the same encoder family whose per-site features the model
  already sees at 10,368 dimensions.
- **Burial is already implied by the inverse-folding distribution.** A 20-dimensional `logq` at the mutated site encodes
  exactly the physicochemical and structural constraints that burial proxies with a single count, so the geometry block
  is a lossy re-encoding of information the structural block already carries, and it pays for the privilege by taking a
  sixth of the kernel's weight.

So the model is not starved of *views*. It was starved once — when the representation went from pooled to per-residue,
worth +0.040 — and it is now saturating on that axis.

## What this implies for the remaining experiment and for the method

**Step 3 (more MSA statistics) is the one test left**, and it is the likeliest to work precisely because the side block is
the thinnest thing in the model: eight numbers, computed from profiles that contain far more. It is also the only one of
the three where the information is *not* already implied by another block.

**The deeper implication is about the kernel, not the data.** A six-dimensional per-variant summary cannot express a
pairwise relationship no matter what it summarises — "these two mutations are 4 Å apart" is a statement about a *pair* of
variants, and compressing it to a per-variant scalar loses the distinction the kernel needs. Kermut's structure kernel is
a product of pairwise terms for exactly that reason. **That was the right object all along; the mistake was testing a
learnable version of it on a model that had no structural information at all, and then concluding the idea failed.**

## Verdicts

| experiment | verdict |
|---|---|
| mean-pooled ESM-2 as an additional block | **negative, −0.0027.** Do not add. |
| structural geometry as a per-variant block | **negative, −0.0147.** Do not add. |
| more MSA statistics | not run |
| pairwise-conditioned kernel term | the only construction consistent with all the evidence, and not yet tested on a model that has the information |
