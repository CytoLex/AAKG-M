# All three information experiments are negative, and the cause is the kernel's equal weighting

## Results

| experiment | configuration | score | vs best | assays |
|---|---|---:|---:|---:|
| reference | `plus_both` | **0.655022** | — | 216 |
| step 1 | + mean-pooled ESM-2 | 0.652304 | −0.002718 | 216 |
| step 2 | + per-variant geometry | 0.606995 | **−0.014655** | 107 (gate-passed) |
| step 3 | + pairwise structural term | 0.649102 | −0.005920 | 216 |
| — | `pair_only` (pairwise instead of the structural summary) | 0.643349 | −0.011673 | 216 |
| — | `geom_only` (geometry instead of the structural summary) | 0.590330 | — | 107 |

**Three independent kinds of added information, three negative results.** Step 3 also came with a data finding: the raw MSA
profiles behind the side block are not in the project tree — `msa_side` has no definition there and no `.a3m` or `.sto`
files exist — so expanding the eight MSA statistics is blocked on recovering that pipeline, not on modelling.

## One cause explains all three

The kernel averages its blocks equally: `k = (Σ g_i) / n_blocks`. **Every block added therefore takes weight away from
every block already present**, and the model's total signal is a fixed budget split n ways. Adding a block only pays if it
is at least as informative as the average of what it displaces.

That predicts exactly what was observed:

- **The successes** — per-residue representations (+0.040), the structural and neighbourhood block (+0.0069), the second
  per-site view and the delta block (+0.0060) — were all blocks carrying information comparable to the strongest existing
  block.
- **The failures** — a whole-sequence average of the same encoder (+0.0016 alone, −0.0027 in company), a burial proxy of
  an environment the inverse-folding distribution already describes, and a pairwise term built from the same `logq`
  already in the structural block — were all *coarser re-encodings of information already present*. They pay the weight
  cost and return less than the block they dilute.

**So "information-starved" was the wrong diagnosis.** The model was starved once, when the representation went from pooled
to per-residue, and it has been saturating on that axis since. What remains is not missing information but a construction
that cannot give a small weight to a small contribution.

## What this changes for the next step

Two directions remain, and the evidence now favours the first:

1. **A path that adds information without diluting** — i.e. a block whose contribution is admitted proportionally rather
   than equally. The weight sweep was an attempt at this and failed because the weight was chosen on the evaluation panel;
   the honest version, selected inside the training fold, has not been run. **This is now the experiment the record
   points at**, because every negative above is a weight-allocation failure before it is an information failure.
2. **Recover the MSA pipeline** and expand the side block. This is the only remaining *information* gap identified, and it
   cannot be tested without the profiles.

## What not to conclude

**Not that the extra information was useless.** In every case the block was tested by adding it at equal weight, so the
experiment measured "does this block beat the average of the others", not "does this information carry signal". A burial
or pairwise term can carry signal and still lose that comparison.

**Not that the kernel is finished.** The per-block weight is the parameter that decides whether any of this could work, and
it has never been chosen honestly.
