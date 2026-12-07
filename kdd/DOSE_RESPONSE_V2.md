# The dose-response, valid design: monotone to K = 32

The first version had seven empty groups at K = 16, each contributing a constant kernel, so its numbers described a different model.
**This is the corrected measurement**: the block split by **dimension** — 10,368 contiguous dimensions into K equal pieces, which is
valid for any K — with an assertion that every group is non-empty before it is used.

## Two shards, 36 assays

| weights estimated | shard 180 | shard 200 |
|---:|---:|---:|
| 1 (none) | 0.671053 | 0.652657 |
| 2 | 0.668289 | 0.651836 |
| 4 | 0.664937 | 0.649361 |
| 8 | 0.658107 | 0.643019 |
| 16 | 0.646717 | 0.634293 |
| **32** | **0.628059** | **0.616221** |
| **total fall** | **−0.042994** | **−0.036436** |

**Monotone at every dose in both shards, and it does not saturate at 32.** The buggy version stopped at −0.030 for K = 16 and looked
saturating; the corrected one reaches **−0.036 to −0.043 at K = 32** and is still falling.

## What this establishes and what it does not

**Establishes**: estimating continuous block weights costs score, **monotonically in how many are estimated**, over a range from 1
to 32, on two independent shards. **That part of the law is real and the design is now valid.**

**Does not establish**: *why*. Two mechanisms remain live and the corrected curve is consistent with both:

| mechanism | what would distinguish it |
|---|---|
| **capacity** — K weights from n labels is K/n estimation noise | harm should fall as labels rise, at fixed K |
| **search** — the argmax of a noisy inner-CV criterion over candidates | harm should rise with the candidate count, at fixed K |

**The candidate-count experiment already ran at the buggy K = 16 and is being re-run at a valid dose.** Its first result — more
candidates giving *better* scores, 0.5727 at one candidate against 0.5946 at 240 — **is not interpretable from the buggy run** and
must be measured again.

## What the parallel analysis adds, and it changes the framing

A separate measurement on the full panel finds that **the marginal value of the method over a two-block base falls with assay size**
in activity and expression and rises in organisational fitness and stability — a sign that depends on the functional category, so the
pooled correlation is a mixture rather than a law.

**Those two results are not in conflict and they are not the same question.** One asks *what does estimating K weights cost, inside
an assay, with the base held fixed*; the other asks *what is a component worth, across assays whose base models differ*. **The
second one explains why a simple capacity story was never going to work**: the base model's strength is not held constant across the
panel, so the value of a component and the cost of estimating it move for different reasons.

## What the paper should carry

**The monotone dose-response, valid design, two shards, −0.036 to −0.043 from K = 1 to K = 32** — with the mechanism explicitly
**left open** and the two candidate explanations named along with the experiment that separates them.

**That is a weaker claim than the retracted one and a much better one**: it is a measured curve with a stated open question, rather
than a curve plus a story the design could not support.
