# Project state, 2026-12-06

One page, so nothing has to be reconstructed from the log.

## The result, and the claim it supports

| | |
|---|---:|
| **the method, 217 assays** | **0.663235** |
| Kermut on identical folds | 0.657028 |
| **difference** | **+0.006206** |
| 95% interval over assays | **[−0.005775, +0.014368]** |
| resamples positive | 0.828 |
| assays won / lost | 134 / 83 |

**The interval contains zero.** The accurate claim is a **reproducible lead of 0.006**, not a demonstrated improvement. It
reproduces from a committed 277 KB per-assay table by one command, verified from a clean clone.

**The profile belongs in the paper alongside the average**: +0.023 on modulo, +0.009 on random, **−0.013 on contiguous**;
+0.020 on Stability down to −0.009 on Activity.

## What is established about where the signal is

| lever | size | status |
|---|---:|---|
| per-residue instead of sequence-pooled representations | **+0.040** | official script, both implementations |
| deleting the two amino-acid identity terms | **+0.013 to +0.016** | two implementations, matched normalisation |
| structural block and sequence neighbourhood | +0.0069 | interval excludes zero |
| ridge 0.3 rather than 0.1 | +0.0027 | official script |
| **every learned component** | **negative** | see below |

## The learned-component ledger, now complete

| attempt | supervision | result |
|---|---|---:|
| per-assay context-conditioned adapter | a few thousand within-assay variants | **−0.0016** |
| cross-assay linear probe as a prior mean | ~580,000 variants | **−0.0082** |
| **cross-assay contrastive projection** | **123,114 variants, 48 assays, 10.9 M parameters** | **−0.0636** |
| adapted projection offered to the per-assay selection | same | **−0.0006** |
| distillation, rank-oriented selection, residual targets | earlier campaign | all ≤ 0 |

**Every learned component is negative and the most heavily supervised is the most negative.** That is the opposite of what a
capacity-limited model would show. **The model wants more dimensions of the frozen kind, not a learned compression of them.**

Two forms of the same finding worth keeping: the contrastive projection loses 0.064 because a 40-fold compression destroys
what the kernel needs, and a component that gains +0.0071 when forced on returns −0.0006 when offered to the per-assay
selection — **the same trap as the structural weight sweep, and the reason selection is the check, not the gain.**

## The one direction still untested

**A larger frozen backbone.** 6B adds dimensions where every learned route removed them, and the campaign has now ruled out
the alternatives.

| item | state |
|---|---|
| checkpoint | `biohub/ESMC-6B` complete, loads, 80 layers × 2,560 |
| recipe | **8 of 9 blocks recovered**: final layer, shift −1, wt/mut/delta at the site and over a ±8 window |
| install recipe | documented, with the version pins that defeat the mirror's 404s |
| storage route | features need 28 GB; a per-user quota killed the extraction at 5.7 GB |
| current route | **on-the-fly evaluation**, no feature storage at all — running |

**The on-the-fly evaluator is the third attempt at this measurement and the first that needs nothing but compute.** Its
expected return is about +0.01, extrapolated from a 4.3-fold ESM-2 parameter increase worth +0.0077 on 55 assays — the least
certain number in the project.

## What four sessions of infrastructure cost, in one table

| failure | real cause |
|---|---|
| featurisation "unreproducible" | wrong library port: transformers gives cosine 0.2277, the `esm` package gives 0.9142 on the same weights |
| `pip install transformers` fails | the mirror 404s `regex-2026.12.2`; pin 2025.11.3 |
| `pip install huggingface_hub` fails | the mirror 404s `idna-3.21`; pin 3.10 with hub 0.23.5 |
| 6B "only 4 of 6 shards" | a stale legacy copy held 24 GB; the quota error named the wrong thing |
| legacy 6B will not load | pre-alignment config names, refused even after rewriting them; only biohub works |
| `Numpy is not available` | this torch build cannot cross the numpy bridge; everything must stay in torch |
| **217 files written, 168 empty** | **storage quota; `torch.save` wrote a header without payload and did not raise** |

**Every one of these was infrastructure, none was scientific, and each cost anywhere from one to four sessions.** The last
one is the worst kind: a run that covers nothing and reports success.

## The honest summary of the whole campaign

**Four months of attempts have produced one established positive: the representation choice, worth +0.040, and it needed no
training, no adaptation, and no new mechanism — only the decision to use per-residue embeddings instead of pooled ones.**
Everything else that was built on top, learned, or selected has come back between −0.064 and +0.007, and the largest learned
effort was the most negative.

**That is not a failed campaign.** It is a measurement, and it is the paper's thesis stated more sharply than the draft does:
in this model the information is in what the kernel is allowed to see, and every attempt to adapt or compress that
representation has cost more than it bought.

**The one open question is whether more dimensions of the same kind would help.** That is what the run in flight tests, and it
is the only direction left that has not already been measured to be negative.
