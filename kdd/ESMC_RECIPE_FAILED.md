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


---

## Addendum: the recovery lead, and where it stalled

After the reconstruction failed, the follow-up was to search the wider filesystem for the original pipeline rather than
try another assembly. That found something useful and then stalled on installation.

### The lead

ProteinGym's own repository contains an **`evoscale` baseline** at
`cytolex-aakg-s-1030-v1/proteingym_repo/proteingym/baselines/evoscale/compute_fitness.py`, and it scores mutations with
ESM-C through the **`esm` package**, not through transformers:

```python
from esm.models.esmc import ESMC
from esm.sdk.api import ESMProtein, LogitsConfig
```

with `model_type` options `esmc_300M`, `esmc_600M` and `esm3_open`, and a `window_size=1024` for long sequences.

**That is almost certainly the route the cache came from**, and it explains two things that had looked unrelated: why the
transformers port of ESM-C produced activations that matched nothing, and why the legacy `.pth` weights
(`data/weights/esmc_600m_2024_12_v0.pth`, 2.2 GB, downloaded earlier) exist at all --- the `esm` package needs that format,
which is exactly why its README points at it.

### Where it stalled

The `esm` package does not install from the available pypi mirror: `ModuleNotFoundError: No module named 'esm'` after the
install, with its dependency resolution unmet. Two further obstacles would follow it: `ESMC.from_pretrained` takes a model
name and resolves it through `huggingface_hub`, not a local path, so it needs `HF_ENDPOINT=https://hf-mirror.com`; and this
container's CUDA driver (12080) is older than the installed torch expects, so the model would run on CPU.

**None of those is fundamental** --- the mirror route works, the `.pth` weights are on disk, and one 41-residue sequence on
CPU is trivial. It is an environment problem, and the next attempt should install `esm` from source or with
`--no-deps` plus manual dependencies.

### What this changes about the verdict

**The reconstruction is still negative and still closed.** But the question "was the featurisation recoverable" is now
**open with a specific answer pending**: the pipeline is identifiable (the evoscale baseline), and the only question is
whether the `esm` package can be made to load in this environment.

That is a materially better position than "the recipe is unrecoverable", and it is where the route should be picked up.
