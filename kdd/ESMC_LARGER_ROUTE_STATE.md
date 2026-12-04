# The larger-ESM-C route: what the parallel work established, and where it is blocked

Two things were run in parallel — reconstructing the featurisation recipe, and fetching the larger checkpoints. Both
advanced; neither finished, and the blocking causes are now specific.

## What was settled

**The cached features are ESM-C 600M, nine times over.** Dimension arithmetic across the three checkpoints:

| model | d_model | 10,368 / d_model |
|---|---:|---:|
| ESM-C 300M | 960 | 10.80 — not integral |
| **ESM-C 600M** | **1,152** | **9.00 exactly** |
| ESM-C 6B | 2,560 | 4.05 — not integral |

The 6B config was fetched and confirms `d_model 2560, n_layers 80`; the 600M figures are the ones that divide.

**And the nine are not nine layers.** Splitting a stored block into nine chunks of 1,152 and measuring them:

| chunk | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mean norm | 1.18 | 1.21 | 0.12 | 1.47 | 1.50 | 0.73 | 1.20 | 1.24 | 0.19 |

Consecutive correlations are 0.993, 0.262, 0.078, 0.871, 0.283, 0.013, 0.984, 0.258 — **three near-duplicate pairs
(0-1, 3-4, 6-7) each followed by a chunk of different magnitude (2, 5, 8).** Chunks 0 and 1 differ by 0.0019 on average,
which is not a layer transition; it is a duplicated representation.

So the block is **three entities, each stored twice plus a third component** — not a stack of layer activations. Since a
duplicated pair cannot be a pooling of different layers, the featurisation does something specific that the cache does not
advertise.

## Where it is blocked

| requirement | state |
|---|---|
| ESM-C 600M weights | **downloaded**, 2.2 GB, from `EvolutionaryScale/esmc-600m-2024-12` |
| ESM-C 6B config | **confirmed** — d_model 2,560, n_layers 80 |
| ESM-C 6B weights | **incomplete** — 245 MB of roughly 12 GB, stopped by Hugging Face rate limiting |
| network route | `huggingface.co` is unreachable from the cluster, **`hf-mirror.com` works** — that is what made the 600M download possible |
| **featurisation recipe** | **still unknown.** Three near-duplicate pairs is not a layer stack, and the producer script is not in the tree |

## What this means for the question

**A larger ESM-C is not blocked by weights any more** — 600M is local and 6B's config is confirmed, with the mirror as a
working route for the remaining ~12 GB.

**It is blocked by the recipe.** Extracting 6B features with an invented featurisation would produce a block whose
relationship to the current one is unknown, and any measured difference would conflate the backbone with the
featurisation. That is the same class of error this campaign has already paid for three times.

**So the next step is not the extraction.** It is to recover or reconstruct the recipe, and the constraint is now concrete:
reproduce the 1,152 × 9 layout with the 600M weights just downloaded, including the duplicate pairs. Once one assay matches,
6B is a mechanical substitution.

## What to do when work resumes

1. Recover the WT sequences the cache was built from — the mutation strings are in the side tensors but the reference
   sequence is not stored alongside the features.
2. With the 600M weights now on disk, try the assemblies that produce three duplicated pairs and see which one reproduces
   the stored norms and the zero-std columns.
3. Resume the 6B download from the mirror, ideally across a longer window to stay under the rate limit.
4. Only then extract, and compare against the +0.0077 that a 4.3-fold ESM-2 parameter increase was worth.

## The honest summary

The parallel work converted an open question into a well-defined one. **The larger backbone is reachable — the weights are
partly here and the mirror works — but the featurisation that made the current model work is undocumented, and reproducing
it is now the single gate.** No modelling decision is pending; this is recovery work.
