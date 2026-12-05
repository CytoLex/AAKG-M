# Should the ESM-C backbone be fine-tuned, post-trained or contrastively adapted?

The question has two answers, and they are opposite.

## Short answer

**Per assay: no.** Every piece of evidence in this work says the regime does not support it.

**Across assays: worth one bounded test.** A *different frozen* backbone already earns +0.0042 as an extra block, so
representation diversity does reach the kernel. What has not been tried is a backbone *adapted* on cross-assay labels — the
data-rich regime, 696,311 labelled variants instead of 1,340.

## Why per-assay adaptation is contradicted by the evidence

A LoRA adapter at rank 8 over the last layers is on the order of half a million parameters. A fold holds roughly a thousand
labels. That is **two orders of magnitude worse than every mechanism that already failed**, and all eight failed:

| mechanism | estimated parameters | result |
|---|---|---:|
| learned low-rank metric (rank 16) | ~10³ | −0.0016, 8 of 8 negative |
| block weights per fold | 3 | −0.0016 |
| block weights globally | 3 | −0.0014 |
| Bayesian model averaging weights | ~10 | −0.0071 |
| embedding adapter (rank 16) | ~10⁴ | +0.00002 |
| cross-assay linear prior | ~2,600 | −0.0013 to −0.0060 |
| spatial distance kernel | 0 | −0.0016 |
| marginal likelihood selection | 0 | −0.0001 |

**The pattern is monotone in capacity: the more the mechanism has to estimate, the worse it does.** Three block weights are
already too many. Half a million would not be different in kind.

The failure is not about which mechanism. It is that a few hundred labels per fold cannot identify anything beyond a
closed-form solve and a coarse choice.

## Why cross-assay adaptation is a different question

**The precedent is positive and already measured: adding a second *frozen* per-site representation from a different backbone
is worth +0.0042.** The kernel benefits from representation diversity, which means the embedding itself is a lever.

A backbone adapted on the pooled labels would be that lever pushed harder: instead of a different frozen geometry, a geometry
*shaped by the task across assays*. The evidence against is our cross-assay supervised prior at −0.0013 to −0.0060 — but
that was a **linear readout on a random projection**, not a backbone adaptation. A linear probe cannot represent what
fine-tuning can, so the negative result does not transfer cleanly.

**This is the one mechanism in the whole work that is untested in its data-rich form.**

## The constraint that decides whether it is legitimate

**It must be cross-assay and assay-disjoint.** Fine-tuning on an assay's own training folds and then scoring its held-out
fold is per-assay adaptation, which the evidence above already rules out and which is also the clean experiment.

The design that follows:

1. Hold out assay group A
2. Adapt the backbone on the labelled variants of every *other* assay, using per-assay-standardised targets so assays are
   commensurable
3. Freeze it, extract per-site embeddings for group A
4. **Add those as a candidate block** — not a replacement — and let the per-assay selection decide
5. Score group A exactly as now

Step 4 matters: the selection is what has worked all along, and a new block that the selection can reject costs nothing if it
is bad.

## The cheap test that should come first

**We have never used X's hidden representation as a block** — only X's *scalar prediction*, which contributed +0.0105 as an
expert. X is a distilled encoder trained on pooled data, so its hidden state is already a cross-assay-adapted representation.

Using it as a kernel block is a **zero-training** test of the hypothesis "a cross-assay-adapted representation helps the
kernel more than a frozen one". If that gives nothing, the case for spending GPU hours on ESM-C adaptation weakens
considerably. If it gives something, the larger experiment is justified.

## The ladder, with costs

| step | what | cost | decides |
|---|---|---|---|
| **1** | X's hidden representation as a candidate block | hours, no training | whether cross-assay-adapted representations reach this kernel at all |
| 2 | contrastive adaptation of the ESM-C backbone across assays, as a candidate block | days of GPU; 696k forward passes plus re-extraction | whether adaptation beats a different frozen backbone (+0.0042) |
| 3 | per-assay LoRA on top | days; almost certainly negative | nothing — recommended only if 1 and 2 both succeed and there is spare capacity |

**Do 1 before 2, and do not do 3 unless 2 is clearly positive.** The expected value falls fast down that list, and the
evidence says so before any compute is spent.

## What would make me wrong

If the benchmark's information ceiling is far above where we are — and nothing in this work measures that ceiling, the
earlier estimate having been withdrawn — then a better backbone could matter. But the same logic says the frontier is in
**Activity and Binding**, where the method loses and which carry 40% of the official score, and where a backbone adapted on
other assays' functional labels is exactly the kind of information that might transfer.

**So: run step 1. It is cheap, it is the right shape, and it decides whether the rest is worth anything.**
