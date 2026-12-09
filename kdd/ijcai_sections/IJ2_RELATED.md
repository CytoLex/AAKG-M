**Protein fitness prediction.** Three lines converge here. Zero-shot predictors score variants from a
sequence model's likelihood or from multiple-sequence-alignment statistics, without touching assay labels
\cite{esm1v,rives2021esm1b,tranception,msatransformer}. Supervised approaches train on deep mutational scanning data
\cite{fowler2014,yang2019}, either per assay or across a panel; the leaderboard leader is a composite
kernel regression of this kind. The strongest of that line is a composite kernel whose hyperparameters are fitted by marginal likelihood, which is the
baseline this paper measures against. Benchmarks for this comparison are
themselves a design choice \cite{flip,didi2026flip2,tan2026harness,ma2026linear}, and \S3 recomputes the baseline from its released out-of-fold predictions on the folds we use, and only then reports a comparison.

**Adaptive weighting.** Mixture-of-experts layers, forecast combination and stacked generalisation all estimate a weighting over predictors, and all of them pay the cost this paper measures. The question they answer --- how much weight --- is not the one that decides the outcome here: a per-assay oracle bounds any weighting of a fixed pool below the value of reading the model at a finer resolution, so the weighting is not where the headroom is.

**Diversity and ensemble value.** Ensemble error decomposes into average member error minus an ambiguity term, first
for squared loss and then for any twice-differentiable loss \cite{audhkhasi2013generalized}, and diversity has since
been shown to be a hidden dimension of the bias-variance decomposition \cite{wood2023unified}, and that literature is
explicit that diversity should be traded off against bias and variance rather than maximised. **This paper's configuration averaging
is on that axis, and it is a narrow instance of it**: the members differ only in which blocks they use, so the diversity available is
bounded by how much those blocks disagree.

**Evaluation practice in AI for science.** Aggregate correlation is the standard reporting unit and a poor guide to
deployment: it ignores where in the ranking errors fall and averages over subpopulations a practitioner treats
separately. Our top-of-list analysis by category reports what a downstream experiment would experience.
