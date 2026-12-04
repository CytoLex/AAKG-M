# The featurisation does not reproduce: no layer of ESM-C 600M matches the cache

The identification ran to completion with the correct checkpoint and the correct sequences, and it came back negative.

## What was set up correctly

| item | state |
|---|---|
| checkpoint | `biohub/ESMC-600M`, `hidden_size 1152`, `num_hidden_layers 36`, loads cleanly |
| sequences | all 217 assays, indexing settled at `target_seq[pos-1]`, 744/744 agreement |
| tokenisation | 43 tokens for a 41-residue sequence, offset 2 (BOS plus a prepended token) |
| stored block | 762 variants × 10,368 dims, read as 9 chunks of 1,152 |
| usable variants | 400, all with a valid mutated position |

## The result

Correlating every one of the 37 hidden states, at the mutated position, against each of the nine stored chunks:

| rank | mean cosine | layer | chunk |
|---:|---:|---:|---:|
| 1 | **0.2277** | 36 | 6 |
| 2 | 0.1544 | 36 | 7 |
| 3 | 0.1274 | 35 | 6 |
| 4 | 0.1174 | 36 | 4 |

**A cosine of 0.07 to 0.23 between 1,152-dimensional vectors is noise.** If any layer at the mutated position had produced
the cache, one entry would sit near 1.0. None does.

## What that means

**The dimension arithmetic pointed at this checkpoint and was right about the model, but the featurisation is not a plain
per-position activation.** The candidates that remain, in rough order of plausibility:

1. **A different position** — the cache may be indexed by alignment column rather than by the DMS position, or may use a
   neighbouring residue.
2. **Pooling** — a window mean, or a mean over the whole sequence combined with the site, rather than the single position.
3. **A transform on top** — a projection, standardisation or whitening applied after the encoder, which would rotate the
   vector away from any single layer's basis.
4. **Concatenation of several positions** — nine chunks being nine *positions* rather than nine *layers*, which the
   duplicate-pair structure does not obviously support but cannot rule out.
5. **A different 1,152-wide model** — the dimension match could be coincidence.

## Why this closes the route as it was conceived

**Swapping in a larger backbone required reproducing the featurisation first**, because otherwise any measured difference
would mix the backbone with a change of featurisation. That reproduction has now failed on the most natural hypothesis.

**The remaining path is to find the original feature-extraction pipeline**, which is not in the repository — the same
conclusion this campaign reached about the AMK fitting code, and the MSA profiles, and the same class of blocker each time:
the artefacts are here, the code that made them is not.

## What is actually established about the backbone, and stands

None of this changes the earlier measurements, which used the cached features as given:

| finding | value |
|---|---|
| ESM-C per-residue beats ESM-2 650M per-residue, same slot, 217 assays | **+0.0445** |
| ESM-2 650M contributes as a secondary block | +0.0021 |
| ESM-2 150M → 650M, a 4.3× parameter increase, 55 assays | +0.0077 |

**So the answer to "is the backbone the limit" remains what it was**: the family mattered and the model already uses the
better one, and scale within a family is worth about 0.008 per 4.3×. A larger ESM-C would plausibly be worth a similar
order — **but it cannot be tested without the featurisation, and the featurisation is now shown not to be recoverable from
the checkpoint alone.**

## The honest summary of this route

Effort spent: two checkpoints identified and one downloaded, sequences recovered, indexing settled, the mirror route found,
five library blockers cleared, and one decisive negative result.

**Effort not spent on the thing that would have unblocked it: finding the original extraction code.** Every step here tried
to reconstruct rather than recover, and reconstruction failed at the first real test. If this route is resumed, the first
task is to locate that pipeline, not to try another assembly.
