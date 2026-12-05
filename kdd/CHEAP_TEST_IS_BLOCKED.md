# The cheap first test I recommended is not available, which changes the recommendation

I proposed testing backbone adaptation with a zero-training proxy before spending GPU days. Checking what exists, the
proxies are blocked by data availability.

## What is actually cached

| embedding set | assays | dims | per variant? |
|---|---:|---:|---|
| `emb650_full2` | **217** | 1280 | yes — used, as the pooled candidate |
| `emb650_site217` | **217** | 2560 | yes — used, as the second per-site block |
| `emb150_full` | **56** | 640 | yes — **unused** |
| `emb35_full` | **10** | 480 | yes — unused |
| `emb650_full` | **1** | 1280 | superseded by `full2` |

**X's hidden representation is not cached anywhere** — only X's scalar prediction was stored.

## So both proxies fail

**"Use X's hidden state as a block"** — requires re-running X on all 217 assays to emit hidden features. That is not free;
it is a day of GPU and a code change to the training script, which is most of what the real experiment would cost anyway.

**"Use a different backbone size as a block"** — the best coverage is 56 of 217 assays. A panel-level claim is impossible, and
a 56-assay claim would need its own bootstrap and would not settle anything about the panel.

## What this does to the recommendation

**The question can only be answered by the expensive experiment.** That is an unusual conclusion for this work — every
previous question had a cheap decisive test — and it means the decision has to be made on prior grounds rather than on a
cheap signal.

**The prior, stated honestly:**

- **Against**: eight learned mechanisms failed, and the failure pattern is monotone in estimated capacity. A backbone
  adaptation is the largest-capacity mechanism available.
- **For**: it operates in the data-rich regime — 696,311 labels rather than 1,340 — and it is the only mechanism for which
  that is true. The one cross-assay experiment that ran used a *linear* readout, which cannot represent what a backbone can,
  so its negative result does not transfer.
- **For**: representation diversity does reach this kernel. A second frozen per-site backbone is worth +0.0042; another
  would probably be worth less, but an *adapted* one is not the same thing.

## The suggestion I would now make

**Do not run the expensive experiment yet.** There are two things with clearer expected value:

1. **Activity and Binding** carry 40% of the official score between them and the method loses on both. Forty-three and
   thirteen assays. Something that works there is worth five times as much per assay as anything on Stability, where the
   method already leads by 0.020.
2. **The wrapper residual.** `compute_fitness.py` is off by −0.018 on the largest assay and invariant to three fixes. Until
   it reproduces the released numbers, the 0.663 cannot be submitted, and that is the binding constraint on the deliverable
   rather than on the science.

## If the backbone experiment is run anyway

**Do it as step 2 in the earlier ladder and nothing less**: adapt on assay-disjoint groups, per-assay-standardised targets,
extract per-site embeddings, add as a candidate block the per-assay selection can reject, and score held-out groups exactly
as now. Anything smaller will not answer the question, and anything larger is unjustified before step 2 is positive.
