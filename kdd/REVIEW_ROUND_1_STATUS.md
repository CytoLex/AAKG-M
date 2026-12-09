# Response to the review round: what is fixed, what is measured, what needs compute

Every point below is tracked to its current state. **Three items were factual errors in the draft and are corrected; two of the
reviewer's claims are checkable and one of them is wrong.**

## Corrected in this round

**1. The configuration averaging was mislabelled, and it is bigger than the lead.** The draft called the top-five averaging
"hyperparameter marginalisation, not an ensemble". **That is wrong**: five configurations each fit their own read-out and the
predictions are averaged, which is model averaging. Section 3 now names it that way and states that both descriptions are true. **It
also states the size**: $0.663235$ against $0.655548$ is a step of $0.007687$, **larger than the $0.006206$ lead over Kermut**, so the
averaging is the source of the advantage rather than a detail.

**2. "Nothing is trained" was a conceptual error.** The kernel-ridge coefficients and the prior mean are estimated from labels by a
closed-form solve, which is supervised learning. The introduction now says *closed-form supervised adaptation on frozen
representations* and claims only what holds: no representation or kernel metric is fitted by gradient descent.

**3. "One Cholesky solve" described the wrong scope.** It is one solve **per candidate**, and the procedure evaluates many candidates
over three inner splits and several ridge values. Corrected.

**4. Activity at $3.33\times$ was called "barely better than random".** A random ranking recovers $5\%$ of the true top $5\%$; this
one recovers $16.7\%$. **Well above chance.** Rewritten as the weakest category by a factor of 2.3, not as unusable.

**5. A threshold that should not exist is gone.** The discussion set the per-assay spread of $0.0507$ as a bar a new method must
clear. **That is wrong** — a predictor improving most assays by a small reproducible amount is a real advance. Replaced with a
statement about the evidence rather than the effect size.

**6. Seed spread and assay heterogeneity are now compared at their own levels**, with the seed statistics stated exactly: the three
scores $0.664786$, $0.663097$, $0.661821$ have range $0.002965$ and sample standard deviation $0.001487$.

**7. Math in tables never rendered.** `make_tex.py` escaped every `$` as a literal dollar sign, so the results tables printed
`$+0.006206$` and overflowed their columns — **this is the "tables cut off" seen on page 3**. Removed the escape; the PDF now has
zero literal `$` and the tables render.

**8. The two backbones were named and never cited.** Added the ESM-C release entry and cited ESM-C and ESM-2 at first mention.

## Two claims in the review that do not hold

**The Kermut reference is present.** `references.bib` carries the full Groth, Kerrn, Olsen, Salomon and Boomsma, NeurIPS 2024 entry,
and a script check confirms **no `\cite` key is missing from the bibliography**. The review may have been reading an earlier build.

**The line numbers on page 1 are deliberate**: `\usepackage[switch]{lineno}` with `\linenumbers`, which is the submission format's
own convention.

## Already established before this round, and unchanged

The three-version table with the mean-of-scores note; the third qualification that a reader cannot rebuild `0.663235` and reaches
`0.654535`; the per-category figure; the sign test at $p=0.0003$; the power calculation.

## What needs compute, in the reviewer's priority order

| item | status | why it is not done |
|---|---|---|
| **A. label budget × adaptation freedom**, nested budgets inside each fold, fixed kernel family with nested direction basis | **not started** | needs cluster authentication, which expired |
| **B. positions versus substitutions at fixed $n$** | **not started** | same |
| **kernel averaging then joint fit** versus prediction averaging | **not started** | same |
| adapted projection with **protein-disjoint** rather than assay-disjoint groups | **not started** | same; the reviewer is right that 217 assays span 186 proteins |
| UniProt-clustered interval and protein-level win rate | **not started** | same |
| fixed-budget shortlist comparison (top-20, top-50) across Kermut, single configuration, average, joint-kernel | **not started** | same |

**Every one of these is a run, not a writing task.** The cluster account needs re-authentication before any of them can start, and I
would rather say that than write the results into the paper.

## The one thing I would push back on, with the reason

The review asks for the adapted projection to be split into "always on / selection decides / scale-matched then selected" and notes
that the failure may be selection noise, scale mismatch or coverage. **All three are cheap to separate and I agree it should be done**
— but if the kernel-averaging experiment shows the current lead is an artefact of averaging several fitted models, then the
adapted-projection question matters less than the reviewer's own P1 item, and should follow it rather than precede it.

**Convergence, not expansion, is the right order**: settle what the reported predictor is, then add to it.
