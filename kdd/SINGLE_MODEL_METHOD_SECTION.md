# Draft: the single-model method section

Text for §4, written to stand on the official numbers. Every figure below is traceable to
`OFFICIAL_EVAL_CONFIRMED.md`, `AMK_PANEL_BASELINES.md` and `ADAPTER_SCALE_DIAGNOSIS.md`.

---

**Why a single model rather than a fused pool.** A fusion of four experts reaches 0.692 on the official metric, but its
contribution is hard to state: three of the four terms are chosen by weights fitted on training assays, and the resulting
object is an average of predictors rather than a method. We therefore asked what a *single* predictor can reach if its
information sources are chosen correctly, holding the closed-form fit fixed.

**The predictor.** A kernel-ridge regressor over two blocks of information:

- a **per-residue** protein-language-model embedding — 10,368 dimensions per variant from a frozen ESM-C backbone, rather
  than a single mean-pooled vector per variant;
- a **nine-dimensional evolutionary profile** — one log-likelihood ratio plus eight MSA statistics from a Henikoff
  profile over four window sizes.

Neither block contains a structural featurisation. The kernel is a sum of squared-exponential blocks, each with length
scale equal to that block's width, divided by the number of active terms. The prior mean is a linear function of the
log-likelihood ratio, fitted by least squares on the training rows, and the posterior mean is one Cholesky solve.

**What the ablations establish.** Three deltas, all on 216 assays and all from the same closed-form fit — nothing below
required training a network.

| change | delta | official script | evidence |
|---|---:|---:|---|
| **per-residue** embeddings instead of sequence-pooled | **+0.040** | 0.639 vs 0.599 | `OFFICIAL_EVAL_CONFIRMED.md` |
| deleting the two amino-acid identity terms | **+0.016** | 0.639 vs 0.623 | same |
| mean arm: log-likelihood ratio instead of a constant | +0.0004 | — | `RELEASE_AMK_RESULT.md` |

The representation comparison is the largest single term in the model. It is also the one that gave the model its identity:
sequence-pooled embeddings are what the field generally uses, and using per-site embeddings instead buys more than any
learned component we tried.

**The identity terms are a cost, and we report them as such.** The kernel shipped with two indicator terms matching exact
wild-type and mutant amino acids. Deleting both raises the official metric by 0.016, and the effect is stable under matched
kernel normalisation (+0.0140 matched against +0.0155 confounded) and across an independent implementation. A shrinkage
control — reducing their magnitude uniformly — is monotonically worse, so the problem is the term rather than its strength.

**What we did not include, and why.** Keeping the closed-form fit, we tried to learn the metric itself. Four
implementation defects had to be removed before the attempt was measurable at all: a dense projection costing 2.7e10 flops
per forward pass, a metric parameterised as `I + UUᵀ` whose gradient at the identity is exactly zero -- so the parameters
never moved -- a factor-of-dimension mismatch that made a coefficient of 0.14 change the score by 5e-7, and unconstrained
coefficients that broke positive-definiteness. With the metric written linearly in its coefficients on fixed unit probes,
both terms normalised to parity and coefficients constrained non-negative, the parameters do move (median total
coefficient 0.6, a perturbation of the same order as the base distance) and the change is **negative**:
**−0.0016** under a position-isolated split with a rank objective and **−0.0022** under a random split with squared error,
with **all eight configurations below the baseline they start from**. We report this as a negative result about where the
information in this model actually sits: the closed-form fit at this sample size has no room for a learned geometry, and
the gains available come from what the kernel is fed rather than from what it learns.

**Result.** On 216 assays, the official evaluation script reports **0.639** for this predictor, against 0.623 for the
configuration we had been using and 0.599 for the sequence-pooled alternative. Across split schemes it is 0.757 / 0.623 /
0.539 — the two hard schemes, where cross-site transfer is what is being tested, improve twice as much as the easy one.

---

## Notes for insertion

1. **Do not describe the model as structural.** It has no geometric or structural featurisation; the second block is
   evolutionary. Every earlier draft that called it a structure kernel was wrong, including `data/README.md`.
2. **The 0.639 is not comparable to the fusion's 0.692.** Different models, different role in the pipeline. If the
   release configuration replaces the AMK column inside the fusion, the fusion must be re-run before the 0.692 is quoted
   alongside it.
3. **Two open items** that a reviewer may ask about, both stated in `SINGLE_MODEL_HPO_STATE.md`: the ridge strength was
   selected from a grid of powers of ten in every run, and a value that grid never contained (0.3) is worth about +0.004
   on this kernel, so 0.639 may be under-tuned; and whether an additional pooled-embedding block helps is confounded with
   that choice and unresolved.
4. **The claim to make** is an information-granularity one, which is what the submission policy names as an acceptable
   contribution: a predictor whose sequence block is per-residue rather than pooled, worth +0.040 inside an otherwise
   identical kernel. The claim *not* to make is a new kernel — the construction is a composite-kernel ridge regression
   with a prior mean, and that construction is not new.
