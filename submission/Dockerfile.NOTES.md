# Dockerfile: what it assumes, and what is not resolved

## What it assumes

| path | content | where it comes from |
|---|---|---|
| `pkgs/esm` | the ESM package (19 MB) | in the project tree |
| `weights/esmc_600m.pth` | **released ESM-C 600M checkpoint** | **not in the project tree — must be fetched upstream** |
| `proteingym/baselines/aakg_single/` | this directory | this repository |

**Neither `pkgs/esm` nor the checkpoint is in this repository.** They must be copied in before `docker build`, or fetched from
their upstream projects at build time — **the checkpoint is a released artefact and should be fetched, not vendored.**

## What is resolved

**The backbone and the extraction both exist and are transcribed.** `extract_features.py` reproduces the paper's procedure:
mutate one token, run the frozen backbone, take the hidden state at the mutated position from layers 15, 25 and 30.

**The build fails if the backbone does not construct**, so a broken image is caught at build rather than at scoring time.

## What is not resolved, and it is the blocker

**The method consumes 10,368-dimensional per-residue features; the extraction produces 2,880.** The assembly step is **not merely
undocumented, it is absent**: the cache is stored as `block_%06d.pt` tensors of shape `(8, 10368)` with a `SUCCESS` marker, and
**no script in the project tree writes that format** — `extract_esmc.py` writes `.npz` with separate `L15`, `L25`, `L30` arrays,
which is a different thing. A `probe4.py` in the tree is titled "Locate the 10368-dim main features", so the author of the pipeline
was looking for it too.

## Resolved: the block is ESM-C, but the 600M, and the 300M script never ran

Three facts settle it.

**`extract_esmc.py` never produced anything.** Its output directory `models/esmc_mut` is empty, the `esmc300m` weight directory does
not exist, and `esmc300` and `esmc300_direct` are empty. **So the ESM-C 300M path in this Dockerfile is not the path that generated
the cache**, whatever the script says.

**$10368 = 1152 \times 9$ is the only clean factorisation**, and 1152 is the hidden width of an **ESM-C 600M**. Nine layers of a
600M, not three of a 300M.

**The other block is a genuinely different backbone.** `models/emb650_layers/<assay>.npz` holds keys `L20`, `L30`, `L33`, each
$(n, 1280)$ — **ESM-2 650M**, and $2 \times 1280 = 2560$ is the second per-residue block. So the paper's "two different backbones"
is correct, and the two are ESM-C 600M for the main block and ESM-2 650M for the compact one.

**What this means for the image**: it must install **ESM-C 600M**, not the 300M the tree's script targets. The layer set is
inferred as nine layers rather than known, and the exact indices remain unidentified.

**So this image, built as written, computes a block the method was not trained with.** The score it supports is unverified, and the
0.654535 in the model card was measured with the cached 10,368-dimensional block, not with this extraction.

**Do not claim the image reproduces 0.6545 until that step is found and the two agree.**

## The three things that would close it

1. **Reverse-engineer the composition rather than looking for it.** The writer script is gone, so the route is to regenerate a
   block and match it: run the backbone on one assay, and for each stored `(8, 10368)` tensor find which slices of the regenerated
   hidden states reproduce it. **If no alignment exists, that settles the backbone question — the cache is not from this model.**
2. **Run `extract_features.py` on one assay and compare against its cached slice.** Agreement to floating-point tolerance closes
   the transcription question entirely.
3. **Then run `compute_fitness.py` end to end in the image** and check it lands near 0.6545 on that assay.

**Steps 1 and 2 are hours, not days**, and they are the last thing between this repository and a submittable model.
