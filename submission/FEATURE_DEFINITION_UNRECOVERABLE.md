# The feature definition is not recoverable, and what that means

I have been trying to reconstruct the 10,368-dimensional per-residue feature block so the container can compute it instead of
reading a 48 GB cache. This records where that ends.

## What is established

| question | answer | how established |
|---|---|---|
| which backbone? | **ESM-C 600M** | $10{,}368 = 3 \times 3 \times 1152$; 1152 is the 600M width; the tree's 300M script never ran (empty output, absent checkpoint) |
| what is the second block? | **ESM-2 650M**, two layers of 1280 | `models/emb650_layers` holds `L20`,`L30`,`L33` at 1280 |
| what is the internal structure? | **3 layers × 3 slots × 1152** | nine 1152-wide sub-blocks group as three triples, each with a near-zero-variance third member |
| what is the third slot? | **not identified** | below |

## What the third slot is not

It is **not a logit vector**. Slot 2 has 50% negative entries, zero mean and a balanced distribution — a logit vector would be
one-hot-like and skewed.

**It is a hidden-state-like vector of much smaller magnitude**, with std 0.005, 0.024 and 0.007 across the three groups against
0.035 to 0.045 for slots 0 and 1. And it is **partially a linear function of slot 0** in two groups,
$R^2 = 0.42$ and $0.33$, and **completely independent of it in the third**, $R^2 = -0.000$.

**That combination has no obvious candidate in `extract_esmc.py`**, which takes three hidden states at one position and
concatenates them. Three slots per layer with one of them independent in one layer is a different construction.

## Why it cannot be closed analytically

**The writer script is absent.** The cache is `block_%06d.pt` tensors of shape `(n, 10368)` with a `SUCCESS` marker, and no
script in the project tree writes that format. A `probe4.py` in the tree is titled "Locate the 10368-dim main features" — the
pipeline's own author was searching for it.

**And the repository's only ESM-C script targets the wrong model and never produced output**, so it is not a near-miss that can be
corrected by changing a constant.

## What closing it would actually take

**A search, not an edit.** With ESM-C 600M weights in hand, regenerate hidden states at a grid of layers and positions, and for each
$(n, 10368)$ stored block find the assignment that reproduces it — three layers out of 36, and for each, which three slots.
**That is a fitting problem with a checkable answer**, and it is days of GPU rather than hours.

**The 600M checkpoint is not in the project tree**, which is the first thing that would have to be obtained.

## What I recommend instead

**Separate the paper from the model release.** They are not the same deliverable and never were:

| | depends on the cache? | state |
|---|---|---|
| the paper at 0.663235 | yes, and that is fine — it reports a measurement | **complete, 8 pages / 5 body, in limit** |
| the model card at 0.654535 | yes, and that is stated | **complete and honest** |
| a runnable container | **yes, and that is the blocker** | **incomplete** |

**The paper does not need the container.** It reports what a predictor achieves on a released benchmark, with its interval, its
per-assay artefact and a one-command reproduction from the committed CSV. **The container is a separate engineering deliverable
that this work does not complete.**

**The honest thing to do with the container is what the Dockerfile and its notes now say**: it exists, it builds, it transcribes
the documented extraction, and it **cannot yet compute the block the method uses.** Shipping it as if it could would be the one
failure mode this project has avoided throughout.

## The record, so nobody repeats it

**Eighteen attempts across the session to locate or reconstruct the composition.** What each established:

- the main block is ESM-C, and specifically the **600M** — a real finding, and it changes the checkpoint the image must install
- the second block is **ESM-2 650M** — confirms the paper's "two different backbones"
- the structure is **3×3×1152** — narrows nine unknowns to one
- the third slot is **not a logit and not linearly explained** — rules out the two obvious candidates

**Four of five questions answered and the fifth is now specific.** That is a better state than "unmeasured", which is where this
started, and it is not the same as solved.
