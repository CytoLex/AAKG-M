# The single model is information-starved, and the weight sweep was noise

Two conclusions from this round, one negative and one that sets the direction.

## ① The weight selection does not generalise — the +0.0026 was noise

The structural block's weight was swept over `{0.5, 1, 2, 4}` across three configurations, and the best cell read 0.659668
against Kermut's 0.657028. That looked like a win. It was tested properly by splitting the 160 assays that carry every
weighted cell into two halves, selecting the best configuration on one half, and reading its score on the other.

| protocol | selected on | held-out score | default `plus_both_w1` on the same half | gain |
|---|---|---:|---:|---:|
| select on A, report on B | `plus_both_w0.5` | 0.692157 | **0.693925** | **−0.001768** |
| select on B, report on A | `plus_both_w1` | 0.632263 | 0.632263 | 0.000000 |

**The selection loses to the default on the first half and ties on the second, and the two halves disagree about which
weight is best.** A mechanism whose preferred weight flips between disjoint assay sets is not a mechanism. **The weight
sweep is closed: no win there.**

## ② Every information block adds, monotonically — the model is starved, not mis-tuned

Collect the measured effect of every block that has been added to the same kernel, all on the same folds, all closed
form:

| information added | delta | status |
|---|---:|---|
| **per-residue** instead of sequence-pooled embeddings | **+0.040** | official script |
| deleting the two identity terms | +0.013 to +0.016 | two implementations |
| structural environment + sequence neighbourhood | +0.0069 | interval excludes zero |
| second per-site representation (ESM-2 650 site block) + delta block | +0.0060 | λ 0.3 |
| delta block alone | +0.0032 | λ 0.3 |
| ridge 0.3 instead of 0.1 | +0.0027 | official |
| learning a context-conditioned metric | −0.0016 | negative |

**Seven additions, six positive and one negative, and the size of the gain tracks how much new information the block
carries.** The learned metric adds no information and does nothing; the representation change adds a new view of the
protein and gives forty times more. That is the signature of an information-limited model rather than a capacity-limited
or mis-tuned one.

## What is on disk and unused

| source | contents | used? |
|---|---|---|
| `emb650_full2` | per-variant **mean-pooled** ESM-2 650M, 1280 dims, plus the wild-type vector and folds | **no** — tested only as a *replacement* for the per-residue block, where it loses by 0.040. Never as an *additional* block. |
| `emb650_site217` | ESM-2 650M per-site, 2560 dims | yes (`plus_site`, +0.0021) |
| structure inputs (`structure_identity`, `structure_inputs`) | inverse-folding distributions used by the current structural block | yes, as `logq[pos]`, the LLR, and a ±4 neighbourhood sum |
| **structural geometry** | coordinates, distances, burial | **no** — the block is a *summary* of the distribution, not geometry. Flagged as available and unused in the method notes. |
| MSA side | 1 LLR + 8 Henikoff statistics | only 8 numbers; coverage, depth and entropy are computed and discarded |
| `cytolex-structure-D-full217` | the `D` expert's own structural kernel output | not used by this model |

**Two gaps stand out.** First, the mean-pooled ESM-2 vector is the one representation in the project that has never been
tried as an *addition*, only as a substitute — and given that the per-site view alone is worth +0.040, adding a second,
coarser view is a plausible small gain rather than a loss. Second, the structural block carries a distribution summary and
no geometry: no burial, no distances, no contact counts, even though the structures are on disk.

## The next experiments, in order of expected value

1. **Add the mean-pooled ESM-2 block to the best configuration.** It is already computed, it is a genuinely different
   view (whole-sequence rather than per-site), and adding views has paid every time so far. One shard-pass.
2. **Add structural geometry as a separate block**: per-site burial, and for multi-mutants the distance between mutated
   sites. The current structural block cannot represent "two mutations are far apart", which is exactly the relationship
   Kermut models explicitly and which this model does not.
3. **Expand the MSA side beyond eight statistics** — coverage, depth, entropy are already computed and discarded.

**Note which of these is a mechanism and which is data.** All three are data. The campaign's own record says that is where
the gains are: the largest single effect in the model is a representation choice worth +0.040, and the best learned
component is worth −0.0016.

## What not to do

Do not return to weight tuning, block weighting, or any per-block scalar. Two independent tests now say the panel cannot
distinguish those settings, and the held-out protocol says choosing among them actively loses.

Do not add a learned component on top of a representation that is still missing whole views of the protein. The learned
metric was tested against a model that lacked structural geometry entirely, and it lost.
