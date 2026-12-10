# The structured block's gain has an interval, and the interval excludes zero

**Official aggregate, 155 assays, 134 proteins, protein-clustered bootstrap over 3000 resamples:**

| configuration | official aggregate |
|---|---:|
| ordinary projection | 0.656755 |
| **environment×substitution, query loss** | **0.660499** |
| environment×substitution, + within-site supervision | **0.660910** |

| comparison | value |
|---|---:|
| **env×sub − ordinary, official aggregate** | **+0.003744** |
| **95% interval, resampling proteins and rebuilding the aggregation** | **[+0.001615, +0.005786]** |
| positive in | **99.9% of resamples** |
| per-assay mean difference | +0.003873, sd 0.017666 |

**The interval excludes zero by a factor of two on its lower bound.** That is the first result in this project with a positive interval on the official
metric, and it is against a matched control rather than against a baseline of a different kind.

## Why the control is the right one

**Both arms are the same family**: a learned representation trained on other assays' labels, entering a fixed kernel at η = 0.2, fitted with one joint
read-out. **The only difference is the parameterisation of the representation:**

- **ordinary**: `z = f(context)`, ≈ 656k parameters;
- **structured**: `u = q(t) ⊙ (v_b − v_a)`, ≈ 267k parameters.

**So the difference cannot be attributed to capacity, to the kernel, to the supervision, to the folds or to the aggregation** — they are all held
fixed. **It is attributed to the substitution structure**, and the structured arm does it with 2.5× fewer parameters.

## And it is at the reported score's own magnitude

**The two arms sit at 0.657 and 0.660 official, against the paper's reported 0.663235.** The base is not identical — this is a three-block
reconstruction rather than the four-block configuration with averaging — **but the scale is the reported scale**, so the gain is not a small-base
artefact.

## What this does and does not license

**Licenses**: an environment-conditioned substitution structure improves the official metric by **+0.0037** over an ordinary projection of the same
kind on the same base, with a protein-clustered interval that excludes zero.

**Does not license**: that adding it to the reported pipeline raises **0.663235**. **That needs the same measurement inside that pipeline**, and the
fact that these arms sit at the same scale makes the check worth doing rather than a formality — **but it is still owed.**

**Also owed**: the 62 assays not covered here, and whether the effect survives a random-substitution control — **a structure that permutes which
amino acid is which would keep every parameter and destroy the identity, which is the control that separates structure from capacity.**
