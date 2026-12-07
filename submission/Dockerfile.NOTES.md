# Dockerfile: what it assumes, and what is not resolved

## What it assumes

| path | content | where it comes from |
|---|---|---|
| `pkgs/esm` | the ESM package (19 MB) | in the project tree |
| `weights/esmc_300m_2024_12_v0.pth` | released ESM-C 300M checkpoint | `models/esmc300m/data/weights/` in the project tree |
| `proteingym/baselines/aakg_single/` | this directory | this repository |

**Neither `pkgs/esm` nor the checkpoint is in this repository.** They must be copied in before `docker build`, or fetched from
their upstream projects at build time — **the checkpoint is a released artefact and should be fetched, not vendored.**

## What is resolved

**The backbone and the extraction both exist and are transcribed.** `extract_features.py` reproduces the paper's procedure:
mutate one token, run the frozen backbone, take the hidden state at the mutated position from layers 15, 25 and 30.

**The build fails if the backbone does not construct**, so a broken image is caught at build rather than at scoring time.

## What is not resolved, and it is the blocker

**The method consumes 10,368-dimensional per-residue features; the extraction produces 2,880.** A further assembly step exists in
the pipeline that generated the cache — which layers or positions are concatenated, and how `K = 4` contexts enter — and I have not
located it.

**So this image, built as written, computes a block the method was not trained with.** The score it supports is unverified, and the
0.654535 in the model card was measured with the cached 10,368-dimensional block, not with this extraction.

**Do not claim the image reproduces 0.6545 until that step is found and the two agree.**

## The three things that would close it

1. **Locate the assembly step.** It is in the project tree, near `extract_esmc.py`, and the constant to match is 10,368 = 2,880 × 3.6
   — so either four variants of the block are concatenated, or three more layers are involved.
2. **Run `extract_features.py` on one assay and compare against its cached slice.** Agreement to floating-point tolerance closes
   the transcription question entirely.
3. **Then run `compute_fitness.py` end to end in the image** and check it lands near 0.6545 on that assay.

**Steps 1 and 2 are hours, not days**, and they are the last thing between this repository and a submittable model.
