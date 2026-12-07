# The capacity story is dead: estimating eight weights costs nothing, at any label count

Five shards, both arms measured at every label count so the learning curve cancels. **The harm from estimating eight block
weights, against the same model with none estimated:**

| shard | 800 labels | 1,600 | 3,200 |
|---|---:|---:|---:|
| m3-0 | +0.000722 | +0.000610 | +0.001140 |
| m3-20 | −0.003014 | −0.004341 | +0.002326 |
| m3-40 | +0.005440 | +0.004383 | +0.007235 |
| m3-60 | −0.003373 | −0.003258 | −0.000826 |
| m3-100 | −0.003314 | −0.004762 | −0.004683 |
| **mean** | **−0.000708** | **−0.001474** | **+0.001038** |
| **s.e.** | 0.001718 | 0.001744 | 0.001953 |

**Every mean is within 0.0015 of zero, every 95% interval covers zero, and there is no trend with the label count.**

## What this kills

**The hypothesis was that estimating continuous weights is noisy because each one has too few labels.** On that account, going
from 800 to 3,200 labels — a fourfold increase — should have made estimation visibly cheaper. **It makes no difference at all,
because there is no cost to make cheaper.**

**The dose-response that seemed to support the hypothesis (−0.037 at K = 32) had a length-scale confound**: each of the K groups
used its own width as its length scale, so cutting the block finer also sharpened the kernel, by a factor of 32 at K = 32.
**That curve was measuring how finely the representation was cut.**

**And this experiment removes the last component of the story.** With the length scale held fixed at K = 8 — where the distortion is
only eightfold — **estimating eight weights is free.**

## What survives, and it is one honest sentence

**Search is not the mechanism** (flat at 0.0015 and 0.0007 across a threefold candidate range, at constant K and constant length
scale). **And estimation at a moderate dose is not the mechanism either** (within ±0.0015 of zero at fourfold label variation).

**So the two explanations the paper was going to offer for its negative results are both measured false.** What remains is the
observation that started the whole line: **eleven mechanisms, every one neutral or negative, and no mechanism identified.**

**That is a weaker paper than the one being written, and it is the one the data supports.** The alternative — keeping a capacity
story whose two testable predictions both failed — is the error this project has spent two weeks correcting.

## What this means for the desk-reject question

**The section that was going to answer it cannot be written.** The clause asks for methodological innovation or generalisability,
and the honest position now is that this work has **a protocol and a ledger, not a law**.

**The protocol is still real and still measurable**: a per-assay oracle that bounds what any weighting of a fixed expert pool can
capture, with non-overlapping intervals, replicated on the indel benchmark. **That is an instrument, and it does not depend on
anything measured in the last three days.**

**The ledger is still exhaustive**: eleven mechanisms, three learned components up to ten million parameters, a backbone ten times
larger, one panel, one protocol.

**What is gone is the explanation.** A paper can be submitted on an instrument plus an exhaustive ledger, and it will be a
measurement paper without a theory — **which is a real and defensible thing to be, and a much smaller claim than the one drafted
yesterday.**

## The process record, since this is the seventh

**Seven confounds removed**: ÷4 normalisation, cross-script baseline, forced-versus-selected, seven empty groups, changing assay
panel, length scale proportional to group width, and now the missing control arm that made the label sweep a learning curve.

**Six of the seven were caught because a different experiment disagreed.** The one that survived longest — this one — survived
because three consecutive experiments *agreed* with it: the dose-response, the label curve and the per-assay correlation. **Agreement
between experiments that share a confound is not replication.**

**That is the most useful thing this line of work has produced, and it belongs in the paper's limitations rather than in its
claims.**
