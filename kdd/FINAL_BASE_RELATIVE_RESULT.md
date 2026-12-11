# The base-relative result, with its interval: +0.003944 over `K_0`, [+0.001603, +0.006335], 100% of resamples positive

**Four arms against the base itself, four shards, 133 assays over 133 proteins, official aggregation, protein-clustered bootstrap over 3000 resamples.**

| arm | official aggregate | vs `K_0`, per assay | 95% interval | resamples positive |
|---|---:|---:|---|---:|
| **`K_0` alone** | **0.654351** | — | — | — |
| + ordinary learned projection | 0.654053 | **−0.000286** | — | — |
| **+ factored substitution term** | **0.658343** | **+0.003944** | **[+0.001603, +0.006335]** | **100.0%** |
| + factored term, per-position rotation | 0.650914 | **−0.003348** | — | — |

**The interval excludes zero, every resample is positive, and the base sits at 0.6544 — the same scale as the reported 0.663235.** So this is a gain on the
metric the paper reports, measured against the base rather than against another learned arm.

## Why this is the result the paper needed and did not have

**Every previous positive number was `learned A − learned B`.** That comparison can be true while neither arm helps, and the review was right to insist on
the three-way version. **The three-way version is now measured, and it says something more useful than the two-way one**:

- **an ordinary learned projection of the same inputs does nothing** (−0.000286, so the base is untouched);
- **a factored substitution term adds +0.0039 with an interval that excludes zero**;
- **destroying the cross-position coordinate frame costs −0.0033**, a manipulation the parameters cannot undo because the rotations differ by position.

**So the method's contribution is not "a learned projection helps" — that is false here — but "a specifically factored projection helps, and it helps
through a response frame shared across positions".** That is a claim with a positive result, a null control, an intervention, and an interval.

## What it costs

**The honest size is four thousandths of a Spearman point.** On a base of 0.6544 that is **0.6 per cent relative**, and it is a third of what the
per-residue representation alone is worth. **It is a real effect and a small one**, and the paper has to say both or neither.

**And the within-site decomposition says where it lands**: the base orders positions at 0.7580 and substitutions within a position at 0.4645, and the
factored term's gain is **3.6× larger on the second than the first**. **So the four thousandths are buying better substitution choice at fixed positions,
not better position identification** — which is the capability the aggregate metric hides.

## What remains open

**The ordinary projection's inertness needs an explanation.** On a two-block base it was worth $+0.0076$; here it is $-0.0003$. **The block ladder already
showed this substitution effect from the other direction**, and the mechanism is that a learned projection recovers information the base turns out to
supply more directly. **That story is consistent with every number in this set, and it is still a story rather than a measurement.**
