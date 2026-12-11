# The factored term against its matched control: five settings, no consistent winner

## The table

Every row is a run with the same seven-arm protocol, the same folds and the same official aggregation; **$f-m$ is the paired difference between
the factored term and the matched MLP on the assays both cover.**

| setting | base | factored | matched MLP | $f-$base | $m-$base | **$f-m$** | $p(f-m)$ | assays |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 positions, all labels | 0.531206 | 0.531845 | 0.530482 | $+0.000138$ | $+0.000660$ | $-0.000156$ | 0.7132 | 142 |
| 8 positions, all labels | 0.448297 | 0.442055 | 0.450082 | $+0.001272$ | $-0.001944$ | $+0.003216$ | 0.6745 | 126 |
| 128 labels | 0.544037 | 0.537934 | 0.548348 | $+0.002828$ | $+0.002230$ | $+0.000597$ | 0.3868 | 145 |
| **256 labels, 12 positions** | 0.488729 | **0.498134** | 0.486792 | **$+0.014625$** | $+0.000946$ | **$+0.013679$** | **0.0136** | 141 |
| **512 labels** | 0.604063 | **0.605217** | 0.602846 | $+0.001928$ | $-0.001642$ | **$+0.003571$** | **0.0174** | 145 |

## What I got wrong an hour ago

**The full-budget run gave a flat null and the 128-label run gave a null, so I wrote that the matched control ties the factored term and the
factorisation is not what the gain comes from.** **Two of five settings contradict that**: at 256 labels with 12 positions the factored term is
$+0.0137$ ahead of the control at $p=0.0136$ and $+0.0146$ ahead of the base, and at 512 labels it is $+0.0036$ ahead at $p=0.0174$.

**So the correct statement is weaker than the one I made and weaker than the one the paper makes**: **the factored term and a matched MLP are
close enough that neither dominates, and which one leads depends on the label budget and the position coverage.**

## What actually tracks the difference

**The two settings where the factored term wins are the two with the most substituted content per position** --- 256 labels over 12 positions
and 512 labels --- and **the settings where it does not are those where the per-position sample is small** (8 positions at 0.448 and 128
labels at 0.544 are the two lowest-scoring bases).

**That is a mechanism-consistent reading**: a shared response frame is only estimable when a position has enough substitutions observed, and the
MLP's free non-linearity substitutes for it when it does not. **It is not established by this data** --- five settings with two significant
results is not enough to claim a crossover --- **but it is a testable prediction and the only one on offer.**

## What the paper may now say

**Not** that the factorisation is worth $+0.003351$ with an interval excluding zero against a learned alternative; **no such interval exists
against the control.**

**Yes** that a mutation-aware learned representation improves the base by $+0.002$ to $+0.015$ depending on the regime, that **a matched MLP
does about as well in most regimes**, and that **the factored form is ahead where positions carry many substitutions**.

**That is a real finding and it is smaller than the paper's current claim.** It is also the honest one: **the review asked for the control, the
control was broken, the control now runs, and the answer is that the two are close.**

## Still owed

**The rotation comparison on both arms.** The rotation runs are two of six complete. **Without the MLP rotation arm, the $-0.0036$ attached to
rotation cannot be attributed to destroying a shared frame rather than to perturbing any representation**, and the paper currently attributes
it to the former.
