**The published baseline.** On ProteinGym's supervised substitution benchmark the reference is Kermut, a composite-kernel
Gaussian process whose hyperparameters are fitted by marginal likelihood over sequence, structure and zero-shot features. It
scores 0.657 on 217 assays when recomputed from its released out-of-fold predictions on the folds we evaluate on.

**The question.** Each assay offers a few hundred to a few thousand labelled variants. **How much of that baseline is reachable
with no training at all?** Not "can a learned model compete" — that is settled — but what the closed-form part alone
accomplishes, and what that says about where the information in this task actually is.

**The answer, and it is a parity rather than a lead.** A kernel-ridge predictor over four information blocks — per-residue
language-model embeddings, an evolutionary log-likelihood and MSA profile, a structure-conditioned per-residue distribution with
its local neighbourhood, and a second per-residue representation — reaches **0.663235** against Kermut's **0.657028** on the
same 217 assays and the same folds. The difference is **+0.006206**, with a 95\% interval over assays of
**[$-0.0058$, $+0.0144$]** and 134 assays won to 83 lost. **The interval includes zero.** We report a reproducible lead, not a
demonstrated improvement, and the paper is written on that basis throughout.

**Nothing is trained.** There is no learned parameter anywhere: the only fitted quantities are the closed-form kernel-ridge
coefficients and one scalar for the prior mean. Two decisions are made per assay-fold by position-split inner cross-validation
— the ridge strength, and which of the optional blocks to include — and the reported prediction averages the rank predictions
of the five best-supported subsets. **That the whole predictor is four blocks, two decisions and one Cholesky solve is part of
the result, not a simplification of it.**

**The finding that carries the paper.** We measured **twenty-one additions** to this method. **Eight pay** — per-residue rather
than mean-pooled reading, structural information, deleting the two identity terms, per-assay block selection, reusing structural
assets, top-five averaging, the arithmetic rather than geometric block mean, and the length-scale convention. **Two are exactly
zero and eleven are neutral or negative**: a learned metric, an embedding adapter, block weights estimated per fold and globally,
Bayesian model averaging, a cross-assay supervised prior, a global distance profile, a contrastive projection at 10.9M parameters,
and two further variations that cost nothing and gain nothing.

**One boundary accounts for the eleven.** Seven of them fit something to the assay's own labels, and **all seven land between
$-0.0071$ and $+0.00002$** — indistinguishable from doing nothing. The two that estimate across assays behave as capacity would
predict: the contrastive projection at $10.9$M parameters costs $-0.0636$ and the supervised prior on 500,000 labels costs
$-0.0013$ to $-0.0060$. **So at a few hundred labels per fold there is signal to make a discrete choice and none to estimate a
continuous quantity from that fold.** Estimation has to draw its evidence elsewhere, and even then only pays when it is small
enough for that elsewhere to support it.

**The result is not an artefact of how the choices are made.** Held-out cross-validation and the marginal likelihood share no
computation and give 0.663185 and 0.663087. Three inner-split seeds spread 0.0013 at the panel level, against a per-assay
standard deviation of 0.0507 in the per-assay difference — so the interval width is **heterogeneity between assays, not estimation noise**,
and cannot be narrowed by more seeds.

**Where the parity comes from, and where it does not hold.** The method wins two of three split schemes (modulo $+0.023$,
random $+0.009$) and loses the contiguous split ($-0.013$); it wins three of five functional categories, most strongly on
stability ($+0.020$, 53 of 66 assays) and loses activity ($-0.009$) and binding ($-0.005$). **The pattern is the method's
character**: it is better where a substitution's effect is largely fixed by local structural and evolutionary context and worse
where the effect depends on a functional mechanism no per-residue descriptor captures.

**What we do not claim.** That the interval excludes zero, because it does not. That this is the best number on the benchmark —
AutoScientists reports 0.700 and a four-expert fusion from earlier work in this project reached 0.692 by the benchmark's own
script, **and both are
ensembles**; the scope here is predictors that train nothing. Analysis reported separately from the scores establishes that a
fusion of experts buys very little beyond what the complementarity of its members already provides, which is why this paper is
about the single model and not the fusion.

**Why it matters beyond the score.** The eleven measured additions make a transferable statement about this benchmark: which
kinds of machinery a supervised protein-fitness task with a few hundred labels per assay can and cannot support. The method
itself is a two-equation construction that reproduces the published baseline, and the negative results are what the reader can
carry to the next problem.
