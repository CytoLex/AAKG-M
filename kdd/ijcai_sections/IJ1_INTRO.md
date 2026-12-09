**The scientific problem.** Predicting which single amino-acid substitutions change a protein's function is a rate-limiting step in
enzyme engineering and in interpreting variants of uncertain significance. A campaign measures a few thousand variants at a time and
has to choose which of the remaining ones to assay, so the quantity that matters is not the scale of a score but the correctness of an
ordering over a few hundred candidates. **The question this paper asks is what a protein language model has to be *asked* for that
ordering**: which representation of a substitution carries its effect, and how much of it is already present in a frozen model.

**The published baseline.** On ProteinGym's supervised substitution benchmark the reference is Kermut, a composite-kernel
Gaussian process whose hyperparameters are fitted by marginal likelihood over sequence, structure and zero-shot features. It
scores 0.657 on 217 assays when recomputed from its released out-of-fold predictions on the folds we evaluate on.

**The question.** Each assay offers a few hundred to a few thousand labelled variants. **How much of that baseline is reachable
without fitting a representation?** Not "can a learned model compete" — that is settled — but what the closed-form part alone
accomplishes, and what that says about where the information in this task actually is.

**The answer: a point estimate at parity, with a lead too small to be established.** A kernel-ridge predictor over five information blocks — per-residue
language-model embeddings, an evolutionary log-likelihood and MSA profile, a structure-conditioned per-residue distribution with
its local neighbourhood, and a second per-residue representation — reaches **0.663235** against Kermut's **0.657028** on the
same 217 assays and the same folds. The difference is **+0.006206**, with a 95\% interval over assays of
**[$-0.0058$, $+0.0144$]** and 134 assays won to 83 lost. **The interval includes zero.** We report a reproducible lead, not a
demonstrated improvement, and the paper is written on that basis throughout.

**What is and is not fitted.** An earlier draft said nothing is trained, which is wrong: the kernel-ridge coefficients and the prior
mean are estimated from labelled variants by a closed-form solve, and that is supervised learning. **What the method does not do is
fit a representation or a kernel metric by gradient descent.** The accurate description is *closed-form supervised adaptation on
frozen representations*, and the property worth claiming is that apart from the readout and the mean function, no extra adaptation
parameters are learned. Two decisions are made per assay-fold by position-split inner cross-validation
— the ridge strength, and which of the optional blocks to include — and the reported prediction averages the rank predictions
of the five best-supported subsets. **That the whole predictor is five blocks, two decisions and a closed-form solve per candidate is part of
the result, not a simplification of it.**

**The finding.** We measured **twenty-one additions** to this method. **Eight pay** — per-residue rather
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
computation and give 0.663185 and 0.663087. Three inner-split seeds spread 0.0013 at the panel level. **That is the run-to-run variance of the panel score, not a decomposition of
the interval**: comparing it with the 0.0507 per-assay standard deviation would put two different quantities on one scale, and separating
them needs per-seed per-assay differences that we do not report. **The interval stands as computed and its width is not attributed to any
single source.**

**Where it holds.** The method wins two of three split schemes (modulo $+0.023$,
random $+0.009$) and loses the contiguous split ($-0.013$); it wins three of five functional categories, most strongly on
stability ($+0.020$, 53 of 66 assays) and loses activity ($-0.009$) and binding ($-0.005$). **The pattern is the method's
character**: it is better where a substitution's effect is largely fixed by local structural and evolutionary context and worse
where the effect depends on a functional mechanism no per-residue descriptor captures.

**What we do not claim.** That the interval around the lead excludes zero, because it does not; the point estimate is reported with its interval and the interval is the claim. That this is the best number on the benchmark: a four-expert fusion from separate work reaches $0.692$ by the benchmark's own script, and it is an ensemble, while the scope here is a single predictor.

**Contributions.** **(1)** A rebuildable fixed-representation supervised baseline in which every clause is an ablation, quantifying what representation granularity, evolutionary context and structural context are each worth: $+0.040$, $+0.0123$ and $+0.0069$, with eleven further additions measured at or below zero. **(2)** A controlled measurement of *where* adaptation costs anything, which reverses the usual assumption: fitting eight continuous weights to a per-assay fold is **free** ($+0.0003$ to $+0.0015$ across four shards), while **cutting the same representation into pieces costs $0.037$** monotonically in the number of pieces on ten of ten shards. What limits this class of model is the resolution at which it reads its input, not the number of quantities it estimates from the labels. **(3)** A shortlist analysis at the budget a campaign actually operates at, which shows the ordering is usable on stability assays ($7.7\times$ over random in the top $5\%$) and much weaker on activity ($3.3\times$) --- the boundary a practitioner needs and the mean cannot express.
