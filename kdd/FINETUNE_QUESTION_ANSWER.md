# Should the ESM-C backbone be fine-tuned, post-trained or contrastively trained?

The question was whether adapters, continued pre-training or a contrastive objective on the backbone could lift the method.
The campaign has direct evidence on one version of this and now has a measurement on the precondition for the other, and they
point the same way.

## What was already measured: per-assay gradient training overfits

§4.2 of the paper records it: **a 12,800-dimensional head trained on a few thousand variants per assay "overfits before it
learns"**, and the fix was distillation worth +0.114 — supervision borrowed from other models, not from the data.

That is the regime a per-assay LoRA adapter would face, with 600M parameters instead of 12,800. **This is not an untested
direction; a smaller version of it was tested and failed.**

## The precondition for cross-assay training, now measured

A LoRA adapter or a contrastive objective would have to learn from **other assays' labels** — roughly 580,000 variants across
the panel — rather than the few thousand available per assay. Before paying for that, we asked whether the frozen
representation carries a cross-assay fitness direction at all: a linear probe fitted on other assays and applied to the target
assay's held-out fold.

**208 assays, projection to 256 dimensions, one fixed basis, target assay never seen:**

| configuration | score |
|---|---:|
| per-assay kernel (the method) | **0.624378** |
| **cross-assay probe as a prior mean** | **0.616162** |
| cross-assay probe alone | 0.307359 |

**Two separate findings, and they point different ways.**

**The transferable signal is real.** A probe fitted on other assays and applied blind reaches 0.307, against 0 for no signal.
The frozen representation does encode something about fitness that crosses assay boundaries.

**But it does not add.** Used as a prior mean, where it should help most, it costs **−0.008216**. The per-assay kernel already
captures what the cross-assay direction would supply, and imposing it displaces part of the assay-specific fit.

## What this means for the three proposals

**Per-assay LoRA fine-tuning: no.** §4.2 already measured the failure mode on a component 47,000 times smaller.

**Cross-assay post-training or contrastive learning: high bar, and the cheap evidence is against it.** The linearly accessible
transferable signal exists but is weak (0.307 against 0.624) and non-additive (−0.008). Fine-tuning would have to create
nonlinear, adaptive transfer that a linear probe cannot reach. Every nonlinear learned component in this campaign — a
context-conditioned metric, distillation, rank-oriented selection, residual targets — returned between −0.015 and +0.0016.
**Betting that fine-tuning succeeds where those failed is a bet against the campaign's own record.**

## The caveat I raised, and what testing it showed

The probe was linear and saw only 256 random projections of 10,368 dimensions, so the natural objection was that the view was
too lossy — that a richer extractor would find more transfer. **It was tested at 2,048 dimensions, and it got worse.**

| | 256 dims | **2,048 dims** |
|---|---:|---:|
| cross-assay probe alone | 0.307359 | **0.262230** |
| probe as prior mean, against the kernel | −0.008216 | **−0.012824** |

**Both quantities move the wrong way when the extractor gets more capacity.** That inverts the objection: the transferable
signal is not under-extracted by a lossy projection, it is **weak and low-rank** — eight times the dimensions fit the same
580,000 pool rows and overfit it.

So the negative is stronger after the test than before it, which is the opposite of what testing a caveat usually does.

**What remains untested is nonlinearity, not width.** An RBF kernel ridge on the pool could in principle find transfer that a
linear map cannot. But a nonlinear extractor has strictly more capacity than a linear one, and capacity is what made the
2048-dimension version worse. **The burden is now on anyone proposing fine-tuning to explain why more capacity would help here
when it demonstrably hurt in the linear case.**

## What would actually move the number, in order of evidence

| direction | expected | basis |
|---|---|---|
| a larger ESM-C backbone (600M → 6B) | **~+0.01**, untested | 4.3× ESM-2 parameters was +0.0077; the recipe is now recovered (layer 35, cosine 0.914) |
| better use of the existing information | +0.002 to +0.007 | every measured block addition |
| backbone fine-tuning | unknown, high bar | the probe says the linear transfer channel is already exhausted |
| a learned metric on top | **−0.0016** | measured, negative in every configuration |

**The first row is the only one that changes what the model can see, and it is the only one still untested.**
