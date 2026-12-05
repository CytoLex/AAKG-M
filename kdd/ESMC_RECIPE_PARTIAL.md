# The recipe is two-ninths recovered: one chunk matches at 0.914, the rest do not

Identifying all nine 1,152-dimension chunks separately — for each, the best (layer, shift) over 36 layers and seven shifts:

| chunk | best cosine | layer | shift | verdict |
|---:|---:|---:|---:|---|
| 0 | 0.0134 | 21 | −2 | noise |
| 1 | 0.0347 | 19 | −1 | noise |
| 2 | 0.0347 | 19 | −1 | noise |
| **3** | **0.9142** | **35** | **−1** | **match** |
| **4** | **0.5857** | **35** | **−1** | **partial match** |
| 5 | 0.0294 | 34 | 3 | noise |
| 6 | 0.2960 | 35 | 3 | weak |
| 7 | 0.1937 | 35 | 3 | weak |
| 8 | 0.0497 | 19 | −1 | noise |

**Two of nine identify; five are indistinguishable from noise.** So the cache is not simply nine slices of one hidden-state
stack, which the earlier structure analysis already hinted: three near-duplicate pairs with correlations 0.993, 0.871 and
0.984, each followed by a chunk of different magnitude.

## What that pattern now suggests

Chunks 3 and 4 both match at **(layer 35, shift −1)** and are themselves correlated at 0.871. Two adjacent slots holding the
same quantity in one hidden state is what a **mut / wt pair** looks like — the same site read from two sequences. If so the
layout is three groups of three, and the group containing chunks 3–5 is the mutated-site view, with the wild-type and
difference views in the other six slots landing at layers and offsets that a per-position search has not found.

**That is a hypothesis, not a result.** Testing it needs the wild-type sequence embedded and searched alongside, and the local
neighbourhood offsets searched as well — both are one job with the tooling that now works.

## Where the larger-backbone route stands

| item | state |
|---|---|
| checkpoint | `biohub/ESMC-600M` loads through `esm==3.5.0` — **done** |
| library and install recipe | **done**, including the `regex==2025.11.3` pin that resolves the version deadlock |
| recipe for chunk 3 | **found**: layer 35, shift −1 |
| recipe for the other eight | **not found** — five are noise |
| 6B weights | **still incomplete**: `biohub/ESMC-6B` download failed twice, once on Hub rate limits and once because a `huggingface_hub` upgrade tried to pull an `idna` wheel the mirror 404s |
| 6B config | confirmed, `d_model 2560`, 80 layers |

**Extraction cannot start until the other eight chunks are explained**, because a 6B block built from the wrong recipe would
differ from the current one in featurisation as well as backbone, and the comparison would be void.

## The honest position

**The route is not blocked by the model or the library any more.** Both work. It is blocked by a featurisation that is
partially recovered — one chunk of nine — and the remaining eight need the wild-type and neighbourhood searches before any
6B extraction is meaningful.

**Two sessions have now been spent on this and it has produced one match, one partial match, a complete install recipe, the
correct checkpoint, a network route, and a partial recipe.** That is real but it is not enough to start the extraction, and
the expected return — about +0.01, extrapolated from a 4.3-fold ESM-2 result on 55 assays — remains the least certain number
in the campaign.

**The decision this facing:** either invest one more pass on the remaining eight chunks (wild-type view, neighbourhood offsets)
or set the route down and take the 0.663 / +0.006 result to submission as it stands. The second is defensible: it is a
reproducible lead with a committed artefact, and the paper is at 7 pages with it in.
