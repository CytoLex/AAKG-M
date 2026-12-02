# The adapter never moved the metric, and two numbers say why

Follow-up to the negative adapter result. Two diagnostics ran: a normalisation check on the identity ablation, and an
adapter rebuilt with the objective the review suspected. Both are decisive.

## ① The identity ablation survives matched normalisation

The ablation was confounded. `amk_ksweep.py` divides the assembled kernel by 4 whether or not the identity terms are
present, so switching them off takes the diagonal from 1.0 to 0.5 and multiplies the effective ridge strength by four.
The adapter script divides by 2, which is why its baseline disagreed with the sweep by 0.0038.

Re-ran every cell under two normalisations: `fixed` (always ÷4, what the code did) and `active` (÷ the number of terms
actually present, so the cells differ only in information).

| block | identity | fixed | active |
|---|---|---:|---:|
| per-site | both | 0.620245 | 0.620245 |
| per-site | none | 0.635780 | 0.634237 |
| pooled | both | 0.590193 | 0.590193 |
| pooled | none | 0.598073 | 0.596319 |

**`both` is identical under the two normalisations — it should be, since four active terms make the divisor 4 either
way. That is the self-consistency check passing.**

| quantity | value |
|---|---:|
| identity removal, matched scale (per-site) | **+0.0140** |
| identity removal, confounded scale (per-site) | +0.0155 |
| how much the scale confound contributed | +0.0015 |
| per-site vs pooled, matched scale | **+0.0379** |

**So the confound is real but small, because λ was re-selected per cell and absorbed most of it.** The identity terms
cost 0.014 in information, not in scale. Both headline findings stand.

## ② The adapter trains and still does not move the metric

Rebuilt the inner objective to optimise the reported metric: soft ranks (a sigmoid approximation to the rank, since
`argsort` carries no gradient) and Pearson correlation on those ranks.

| shard 0, 55 assays | score | mean ‖B‖₁ |
|---|---:|---:|
| nested baseline, `epochs = 0` | 0.638043 | 0 |
| Huber objective, 30 epochs | 0.638200 | — |
| **soft-rank Spearman objective, 30 epochs** | **0.638058** | **311.87** |

**The parameter norm says the branch trained hard. The score says it changed nothing: +0.000015.**

Changing the objective from Huber to the reported metric therefore does not rescue the design, and the "wrong
objective" explanation in the previous note is not the binding constraint.

### Why: the perturbation scale

```python
self.register_buffer("P", torch.randn(rank, out_dim) / np.sqrt(rank))   # rows have unit norm
return ((self.B(self.enc(ctx)) @ self.P) * SCALE)                        # SCALE = 0.05
```

The main block is standardised, so over 10,368 coordinates its norm is ‖main‖ ≈ √10368 ≈ **101.8**. The perturbation has
norm ≈ 0.05·‖h‖ where `h` is a rank-16 vector:

| if ‖h‖ is | perturbation | as a share of ‖main‖ |
|---:|---:|---:|
| 1 | 0.050 | 0.05% |
| 10 | 0.500 | 0.49% |
| 100 | 5.000 | 4.91% |

Reaching even a 10% perturbation would need ‖h‖ ≈ 204. A rank-16 branch off a small MLP does not get there at
`SCALE = 0.05`, and the measured score confirms it: the transform is applied, and it is far too small to change a
Gaussian kernel whose length scale is the block dimension.

## What this means

**The adapter has not been tested. It has been run.** Twenty-four configurations across four shards and two objectives
all land within 0.0004 of the untrained baseline, which is the expected outcome when the perturbation is a fraction of a
percent of the feature norm — not evidence about whether an evolution-conditioned metric would help.

So the honest status of the design is **untested**, and the previous note's "the design does not fail by pointing the
geometry the wrong way; it fails by being unable to move it at all" is correct but incomplete: it cannot move it because
the scale forces it not to.

## The one experiment that settles it

**Sweep `SCALE` over {0.05, 0.25, 1.0, 4.0} at fixed rank, objective and epochs, and report ‖Δmain‖/‖main‖ alongside the
score.** Two outcomes, both useful:

- **Score moves once the perturbation is meaningful** → the earlier negatives are a scale artefact, and the design now
  has a real result to interpret, positive or negative.
- **Score stays flat even at a 10–20% perturbation** → the metric genuinely does not help, the design is refuted rather
  than untested, and the granularity finding (+0.0379) is the contribution.

Either way this is one run, and it is the difference between "we tried an adapter and it did not work" and "we know
whether a learned metric helps in this kernel", which is the question the whole route was built on.
