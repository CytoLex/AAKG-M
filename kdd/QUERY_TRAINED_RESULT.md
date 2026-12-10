# Training through the predictor instead of a scalar head: the theory is right and the cost is not there

**The objection is correct on paper.** A projection trained to predict a standardised label can be transformed — replace `P` by `RP` and the head
by `R⁻ᵀ` — in a way that leaves every scalar prediction identical and changes every pairwise distance. **So a projection can fit the label
perfectly and hand the kernel a geometry that is wrong for it**, and the existing pipeline does exactly that: train a scalar head, delete it, use
the distances.

**So the projection was retrained through the predictor.** Each episode takes a source assay, splits it **by site** into support and query sets —
so the training task is the deployment task, predicting unseen positions — solves the joint kernel ridge on the support set with a differentiable
Cholesky, and takes a ranking loss on the query predictions. **The gradient reaches `P` through the projection's kernel term.**

## The training works

Loss falls from **0.4753 to 0.4536** over twelve epochs, on 111–120 episodes per shard. **The optimisation is doing something.**

## The effect does not appear

| shard | base | with the query-trained projection | change |
|---|---:|---:|---:|
| qr-0 | 0.730510 | 0.730108 | **−0.000402** |
| qr-40 | 0.784483 | 0.784643 | +0.000160 |
| qr-80 | 0.793361 | 0.794211 | +0.000850 |
| qr-120 | 0.802651 | 0.803326 | +0.000675 |
| **mean** | | | **+0.000321**, s.e. 0.000282, 95% [−0.000232, +0.000873], positive in 3 of 4 |

**+0.0003 with an interval spanning zero**, which is the same order as the scalar-trained projection at the same weight (+0.000463 on a
slightly different base). **The two bases differ so the numbers cannot be subtracted, but their magnitudes are both in the ten-thousandths.**

## What that means, and it is a clean negative

**The mismatch the review identified is real in theory and costs nothing here.** Training for the geometry the kernel actually uses does not
beat training for a scalar prediction, at this capacity and this supervision.

**There are two readings and the experiment does not separate them.** Either the scalar objective's invariance class is already narrow enough
once the head is fixed and the representation regularised — so the freedom `R` would need is not being used — **or the projection is not the
bottleneck at all**, and no training objective for it will move the score much. **The second is more consistent with everything else measured**
in this project: the projection's contribution is small on a strong base whatever its training, and the information is where the kernel is given
it, not how the added block is fitted.

**And it closes the review's second experiment.** The first was to establish the phenomenon (done: +0.0005 on a strong base, supervision not
geometry, 163 of 212). The second was to test whether the training objective was the binding constraint. **It is not.**
