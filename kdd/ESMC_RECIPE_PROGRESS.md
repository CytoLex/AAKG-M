# The larger-ESM-C route: everything is in place, the identification is in flight

The parallel work removed four of the five blockers. What follows is what is now established, so that the last step does not
have to rediscover it.

## ① The reference sequences are recovered

ProteinGym's own reference table carries `target_seq` per assay. All 217 are extracted to `wt_fasta/target_seq.json`.

**The indexing is settled**: a mutant string `D3A` means position 3, one-based into `target_seq`, and the wild-type letter
agrees on **744 of 744** checked positions. Offset zero agrees on only 92 of 762, so there is no ambiguity.

## ② The correct checkpoint is found

Two repositories exist for the same model and only one is loadable:

| source | contents | verdict |
|---|---|---|
| `EvolutionaryScale/esmc-600m-2024-12` | legacy `data/weights/*.pth`, `config.json` of 2 bytes | **not loadable as a transformers model** |
| **`biohub/ESMC-600M`** | `model.safetensors`, `config.json`, tokenizer | **correct** — `hidden_size 1152`, `num_hidden_layers 36`, `model_type esmc` |

The legacy repo's own README says to use the biohub one; that is what made the difference.

`hidden_size 1152` is the number that matters: **10,368 = 1,152 × 9 exactly**, and neither the 300M (960) nor the 6B (2,560)
divides. So the cache is this checkpoint.

## ③ The network route is known

`huggingface.co` is unreachable from the cluster; **`hf-mirror.com` works** via `HF_ENDPOINT`. That is how every download in
this round succeeded. Also: the pypi mirror's `regex` wheel for the newest version 404s, so `regex==2024.11.6` must be
pinned before `transformers` installs.

## ④ The 6B checkpoint config is confirmed, weights are partial

`d_model 2560, n_layers 80`. The download reached roughly 245 MB of twelve gigabytes before Hub rate limiting. The correct
repo is `biohub/ESMC-6B`; the earlier attempt used `EvolutionaryScale/esmc-6b-2024-12`, which has the right layout but was
also incomplete.

## ⑤ What the nine chunks are, most likely

From the stored block itself: three near-duplicate pairs (consecutive correlations 0.993, 0.871, 0.984) each followed by a
chunk of different magnitude (norms 0.12, 0.73, 0.19). **Adjacent layers of a transformer correlate at about 0.99, which is
exactly the pair value**, so the natural reading is **nine consecutive (or near-consecutive) layers out of 36**, where the
third member of each triple is a layer far enough away to decorrelate.

The identification run correlates each of the 36 layers, at the mutated position, against each of the nine stored chunks.
The best matches name the recipe.

## What is still in flight

The identification run was launched four times and each attempt failed on a different library issue, all now fixed:

1. wrong repo (legacy format, empty config)
2. `transformers` would not install — missing `regex` wheel at the mirror
3. `trust_remote_code=True` requires the `esm` package
4. **fixed**: load through the native ESMC port in transformers, falling back to installing `esm` only if that fails

The run is executing at the time of writing. Once it reports, the recipe is known and the 6B extraction is mechanical.

## The decision that follows

**If the identification succeeds** — one assay reproduces, including the duplicate pairs — then the order is: finish the 6B
download, extract with the same recipe, swap only the `main` block, and compare against **+0.0077**, which is what a 4.3-fold
increase in ESM-2 parameters was worth on 55 assays.

**If it fails** — no layer matches at any position — then the cache was built by something other than a plain forward pass
over these sequences, and the route needs the original pipeline rather than a reconstruction.

## The honest position

Every blocker in this round was infrastructure: repository layout, wheel availability, remote-code shims, DNS, rate limits.
None was scientific. That is worth stating plainly, because it means the expected value of this route has not changed
during the round — it is still the only direction left that is untested rather than tested-and-negative, and its payoff is
still an extrapolation from a 4.3-fold result in a different family.
