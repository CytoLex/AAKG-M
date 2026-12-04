# Draft: the single-model method section — current numbers

Supersedes the earlier draft. Every figure below reproduces from a clean clone with one command, from a committed 277 KB
per-assay file rather than per-variant predictions.

```bash
git clone https://github.com/CytoLex/AAKG-M.git
python3 kdd/amk/reproduce_selfcontained.py
```

I ran that clone myself and it reproduces exactly what follows.

---

**What was asked.** The published leader on this benchmark is a composite-kernel Gaussian process, Kermut, at **0.657028**
recomputed from its released out-of-fold predictions on the same folds we evaluate on. We asked whether a predictor built
from **different information** can match it, holding the closed-form fit fixed.

**Result: a reproducible lead that is not yet a demonstrated one.**

| | score |
|---|---:|
| **this method, 217 assays** | **0.663235** |
| Kermut, identical folds | 0.657028 |
| **difference** | **+0.006206** |
| 95% interval over assays | **[−0.005775, +0.014368]** |
| fraction of resamples positive | 0.828 |
| per assay | **134 wins, 83 losses** |

**The interval includes zero.** The accurate claim is a reproducible lead of about 0.006 with 83% of assay resamples
positive — not a demonstrated improvement. Stating it the other way would be the single easiest thing for a reviewer to
break, and the artefacts already say which way to state it.

**And the width is not estimation noise.** Per-assay variation across seeds is 0.0029 against 0.0503 against Kermut, so the
interval is assay heterogeneity, not something more seeds could narrow. That is recorded in the reproduction output itself.

## Where the lead comes from, and where it does not

| split scheme | method | Kermut | difference |
|---|---:|---:|---:|
| random | 0.7693 | 0.7601 | +0.0092 |
| **modulo** | **0.6719** | 0.6485 | **+0.0234** |
| **contiguous** | 0.5998 | 0.6128 | **−0.0130** |

| category | n | method | Kermut | difference |
|---|---:|---:|---:|---:|
| **Stability** | 66 | 0.8363 | 0.8167 | **+0.0196** |
| Expression | 18 | 0.6765 | 0.6704 | +0.0061 |
| OrganismalFitness | 77 | 0.6015 | 0.5965 | +0.0050 |
| Binding | 13 | 0.6141 | 0.6191 | −0.0051 |
| Activity | 43 | 0.6008 | 0.6100 | −0.0092 |

**The gain is concentrated in modulo(+0.0234) and Stability (+0.0196), and the method is behind on the contiguous split and on
Activity and Binding.** Both halves of that belong in the paper. A lead that holds on two schemes and reverses on the hardest
one is a specific, checkable statement about what the model does; reporting only the average would be the kind of selection
this campaign has had to retract three times.

## The configuration, as the artefact records it

- **Representation**: per-residue ESM-C, 10,368 dims, plus a nine-dimension evolutionary profile (one log-likelihood ratio and
  eight MSA statistics) and a structural block with a sequence neighbourhood.
- **Kernel**: a sum of squared-exponential blocks, length scale proportional to block width, divided by the number of active
  terms. **The two exact-match identity terms of the original formulation are removed.**
- **Prior mean**: linear in the log-likelihood ratio, fitted by least squares on the training rows.
- **Ridge strength and block subset**: chosen per assay-fold by position-split inner cross-validation, inner score averaged
  over three splits; the reported value is the equal-weight average of the rank predictions of the top five subsets, averaged
  across three inner-split seeds.
- **Fit**: one Cholesky solve. Nothing is trained by gradient descent.

## What the ablations explain about how the lead arose

| component | delta | how it was measured |
|---|---:|---|
| **per-residue** embeddings instead of sequence-pooled | **+0.040** | official script, 0.639 vs 0.599 |
| removing the two identity terms | **+0.013 to +0.016** | two implementations, matched kernel normalisation |
| structural block and neighbourhood | +0.0069 | interval excludes zero |
| ridge 0.3 instead of 0.1 | +0.0027 | official script |
| second per-site view and difference block | +0.0060 | per-fold sweep |
| **learned context-conditioned metric** | **−0.0016** | negative in every configuration |

The largest term is the representation, by an order of magnitude. The learned metric — the most elaborate thing tried — is the
only negative one.

## What we do not claim

**Not superiority.** The interval contains zero.

**Not that the lead would survive a different panel.** 217 assays, one aggregation, one protocol; the interval describes
assay heterogeneity within this panel and says nothing about adding assays.

**Not a new kernel.** The construction is a composite-kernel ridge regression with a prior mean. That is the family Kermut
belongs to; what differs is what the kernel is allowed to see.

**What we do claim** is exactly what the printed output says: a reproducible lead of 0.006 with a stated interval, a stated
scheme profile that includes one reversal, and a set of component contributions each measured with its own interval.

## Note for insertion

The reproduction script prints its own "what this does not establish" section, including that the interval includes zero and
that more seeds cannot narrow it. **Keep that section in the artefact and quote it in the paper.** A reviewer who finds a
limitation the authors printed themselves reads the rest more generously than one who finds it unmentioned.
