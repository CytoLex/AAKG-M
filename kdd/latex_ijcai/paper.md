## 1 Introduction

A protein engineering campaign begins with a library of candidate mutations and a budget covering tens of
assays. Everything upstream of the bench is a ranking problem: which candidates are worth synthesising. The
models that answer it have improved — sequence language models \cite{esm2}, structure-informed kernels
\cite{kermut}, supervised models trained on deep mutational scanning data \cite{proteinnpt} — and practice
combines several, because they fail on different assays \cite{proteingym}.

The combination is almost always **conditional**: a gate reads assay-level context and emits per-assay
weights, a mixture layer routes by protein family \cite{jacobs1991,shazeer2017}, an uncertainty term
reweights per variant \cite{deepsong}. The premise is that different assays need different mixtures. This
paper asks how much that premise is worth, and answers with a measurement rather than another architecture.

**Weighting has a ceiling, and the ceiling depends on what you measure.** An oracle that picks the best mixture
per assay using that assay's own labels reaches **+0.0051** over a constant fitted on the other assays, against
**+0.0122** for adding one expert: 42%, intervals disjoint. That bound is Spearman's. Under top-1% recall — what
a campaign actually experiences — the transferable headroom is **2.8 times larger**, and a rule that optimises
that recall and then shrinks beats weights a Spearman objective selects by **+0.0093** (CI [+0.0014, +0.0171]).
Fitted out of sample, per-assay weights gain +0.0047 on substitutions but *lose* 0.0032 on indels; shrinkage by
`λ = n/(n+k)` gains +0.0051 and +0.0021 instead.

**An expert is worth its disagreement, not its accuracy.** Across thirteen expert-into-pool pairs, marginal
value tracks disagreement at r = **+0.786** and not standalone score (r = −0.200): **the weakest expert alone contributes the
most, and the strongest contributes almost nothing.** A noise column, a shuffled copy and a negated copy all
score exactly zero, so the measurement is not an artefact of enlarging the weight search. The objective is
residual disagreement subject to a competence floor, and the floor is measurable — the expert we build sits
within 0.0009 of it.

**That principle selects the representation.** A substitution is a difference between two sequences, so the view
that produces useful disagreement is the difference: mutant-minus-reference features in a ±4-residue
neighbourhood, distilled, with a functional-category residual. Fused at four fixed weights this reaches **0.692**
against **0.657** for Kermut, having first reproduced Kermut's published per-assay table on 217 of 217 assays to the
precision it is published at; the same representation wins six of seven FLIP2 splits.

**An aggregate score is not a deployment specification.** The model that reaches 0.692 scores 0.850 on stability assays and
0.644 on activity, and the top 5% of its ranking recovers 24.1% of the true top 5% — a **4.82x** lift that is 7.7x
on stability and 3.4x on activity. Those numbers let a laboratory decide how much of the ordering to
trust for its own property and assay size.

The levers are ordered, and so is what to do about each: measure the ceiling before tuning weights, spend on
experts that disagree rather than experts that score well, pool when you do weight, and optimise the metric you
will be judged by rather than the one that is convenient.

## Contributions

1. **A diagnostic protocol for fusion, and what it finds here.** Three numbers per pool — the oracle bound,
   the estimability of the weights, and the shrinkage that reaches it. Applied to
   seven gating mechanisms, three benchmarks and two expert pools it gives +0.0051 of allocatable headroom
   against +0.0122 for an expert change, and a shrinkage rule that recovers +0.0051 and +0.0021 where naive
   per-assay fitting loses. Applied to the deployment metric instead, the same protocol finds 2.8 times the
   headroom and yields a two-line rule that reaches all of it. The natural cross-pool comparison would have
   reported +0.0027 for the same quantity, just over half of it.
2. **An expert's value is its disagreement, not its accuracy**, measured across thirteen expert-into-pool pairs
   (r = +0.786, and +0.500 to +0.929 across subsets, against −0.200 for standalone accuracy) with noise, shuffle and
   negate controls at zero and bounded by a competence floor we map. The representation follows from the principle rather than motivating it: retraining each view, the difference
   terms add +0.103 where stacking three layers adds +0.032 and a ±4 window +0.016, and a control arm shows the
   category structure is what the residual needs (+0.0214 against a shared branch with a fifth of the parameters).
3. **A utility characterisation that makes the ranking usable** — top-of-list recall by functional
   category, and the assay-size regime over which the advantage holds. It converts one aggregate number
   into the two facts a campaign needs: how much of the top of the list to trust, and for which property.
4. **A reproducible artifact**: per-mutant predictions for all 696,311 mutants and the code behind every reported
   number, supplied as anonymised supplementary material and released on publication.

## 2 Related work

**Protein fitness prediction.** Three lines converge here. Zero-shot predictors score variants from a
sequence model's likelihood or from multiple-sequence-alignment statistics, without touching assay labels
\cite{esm1v,rives2021esm1b,tranception,msatransformer}. Supervised approaches train on deep mutational scanning data
\cite{fowler2014,yang2019}, either per assay or across a panel; the leaderboard leader is a composite
kernel regression of this kind. The fusion line, which this paper belongs to, combines predictors that
fail differently, and the combination is usually weighted per assay. Benchmarks for this comparison are
themselves a design choice \cite{flip,didi2026flip2,tan2026harness,ma2026linear}, and §5.1 verifies the one we use end to end before
reporting any comparison on it.

**Adaptive weighting, and the combination puzzle.** Mixture-of-experts layers and context-conditioned gates are
standard across machine learning \cite{jacobs1991,shazeer2017,fedus2022switch}. Forecast combination has studied their limits for
longer: combining several forecasts by estimating weights is routinely no better than averaging them, a result
known as the forecast combination puzzle \cite{timmermann2006forecast}, with a theoretical explanation in which
weight-estimation error outweighs the benefit of weighting \cite{claeskens2016forecast}.
It has been argued partly an artefact of low-power tests \cite{frazier2023solving}, which is why our comparisons
carry assay-level intervals and a permutation null. \cite{qian2019forecast} separates combination that merely reaches the best member from
combination that exceeds all of them, a distinction our two levers are easily conflated with: changing the pool
changes what can be reached, reweighting it does not. We measure both levers in one domain and bound the second.

**Diversity and ensemble value.** Ensemble error decomposes into average member error minus an ambiguity term, first
for squared loss and then for any twice-differentiable loss \cite{audhkhasi2013generalized}, and diversity has since
been shown to be a hidden dimension of the bias-variance decomposition \cite{wood2023unified}. That literature is
explicit that diversity should be traded off against bias and variance rather than maximised, which is where this
paper arrives from the other direction: disagreement predicts an expert's marginal value (r = +0.786 over thirteen pairs), but pushing
it further costs competence faster than it buys disagreement.

**Evaluation practice in AI for science.** Aggregate correlation is the standard reporting unit and a poor guide to
deployment: it ignores where in the ranking errors fall and averages over subpopulations a practitioner treats
separately. Our top-of-list analysis by category reports what a downstream experiment would experience.

## 3 What allocation is worth

This section asks how much of the mixture's gain is reachable, in three measurements: what a per-assay
oracle could extract, how much of that an assay's own data can estimate, and which estimator reaches it. Six
label-free conditioning mechanisms set the baseline for the first question, against the tuned constant they
all have to beat.

## 3.1 Protocol and reproducibility

**Benchmark and aggregation.** ProteinGym's supervised substitution benchmark: 217 assays over 186 UniProt
identifiers and the three official splits. We run the benchmark's own aggregation — per-unit Spearman,
averaged over splits, grouped by UniProt identity and coarse functional category, then averaged over the
five categories — and its published evaluation script on a score file we supply rather than reimplementing
the metric.





**Baselines.** Five, in increasing strength: a fixed 50/50 blend of the two strongest experts; a fixed
D+Kermut blend; the tuned constant of §3; a nested constant with per-fold weights; and Kermut alone, which
is also the published leaderboard leader.

**Statistics.** Seed intervals from eight independent full-pipeline runs; assay intervals from a two-level
bootstrap resampling assays within category and seeds together, 4,000 replicates. Comparisons between two
configurations on the same assays use paired differences, because assay-to-assay variance is an order of
magnitude larger than the effect.

## 3.2 Seven mechanisms, one protocol

**A fusion result needs three numbers, not one**: how much any weighting of the pool could gain (an oracle),
how much of that an assay's own data can estimate (a split-half), and which estimator reaches it. Reporting
only the first invites a cross-pool comparison that is easy to make and wrong — that comparison reads +0.0027
for this paper's own allocation headroom, against **+0.0051** measured inside one pool -- it captures just over half, and the gap is the point.

We evaluate six label-free conditioning mechanisms plus the tuned constant they all must beat, on
ProteinGym \cite{proteingym}: 217 substitution assays, 651 assay-by-split units, official
category-balanced aggregation. Every mechanism is label-free with respect to the assay being scored —
its weights for assay *a* come from other assays or from no labels at all. A model is refitted per assay
on four of five published folds and predicts the fifth; our folds are bit-identical to the released
files, verified on all three schemes for a 9,576-variant assay.

The six mechanisms land between **−0.00053 and +0.00025** against it, every interval straddling or barely
excluding zero; the full table is in the released analysis.

One mechanism clears the constant by +0.00025 with an interval straddling zero; four land within 0.0006
below. **None is separated from the constant by more than the seed-to-seed spread of the models themselves.**

Stacking \cite{wolpert1992stacked} and ensemble selection \cite{caruana2004ensemble} are the standard answers to
this; the mechanisms below are their conditional variants, and the tuned constant is what unconditional combination
amounts to.

**And the constant is not separated from a parameter-free average either.** Averaging the experts' within-assay
ranks — no labels, no parameters — reaches **0.6922** against the tuned constant's **0.6952**, a paired difference of
**−0.0010** with a 95% CI of [−0.0031, +0.0011]. So nothing in this section separates from simple rank averaging,
tuned or learned: the comparison the mechanisms had to survive was itself only tied with a rule that requires no
fitting at all.

## 3.3 The bound, measured against the expert lever

Two quantities decide where the effort belongs, and they have to be measured in one pipeline or the
comparison is meaningless. Both below use the same aggregation — per-split Spearman, mean over schemes,
grouped by UniProt identity then by functional category — on the 182 assays where the distilled expert
covers the panel, so that both pools are evaluated on the same units.

**The allocation bound.** Inside the three-expert pool, a per-assay oracle reaches **0.6881** against
**0.6830** for the constant fitted on the other assays: **+0.0051** (95% CI [0.0038, 0.0066]), estimated by
resampling assays and re-aggregating each resample \cite{efron1993bootstrap}. **The expert lever.** Adding the distilled encoder to the
same pool raises that constant to **0.6952**, a gain of **+0.0122** (95% CI [0.0099, 0.0144]).

**The headroom is not selection noise.** Replacing each assay's oracle weights with those of a *random other* assay
— matched per-assay selection, zero information — gives **−0.0064** [−0.0083, −0.0043]: below the constant, as random
per-assay weights should be. The real oracle sits **0.0115** above that null — 0.6881 against 0.6766.

**The allocation headroom is 42% of the expert gain, and the intervals do not overlap.** Per-assay weighting
is therefore a real but secondary lever: everything a weighting rule could reach is less than half of what
one expert change delivers. The two quantities are easy to conflate: an oracle over one pool compared against a fixed blend of a
*different*, stronger pool understates the allocation side.

The gate itself behaves as intended — its per-assay weights reproduce across seeds at r = 0.92–0.97 — which
locates the shortfall in the objective, not the optimisation.

## 3.4 Estimating the weights is a separate, solvable problem

The bound says what weightings could reach. Whether an assay's own variants can *find* those weights is a
different question, and it has to be asked out of sample: weights fitted on half an assay's variants and
evaluated on the other half, with the reference constant fitted on the same half of the other assays.

| | substitutions | indels |
|---|---:|---:|
| per-assay weights, out of sample | +0.0047 | **−0.0032** |
| partial pooling, k tuned | +0.0051 | +0.0021 |
| **partial pooling, λ derived** | **+0.0051** | **+0.0022** |

Unregularised per-assay fitting gains on substitutions and **loses** on indels, where assays are small. Shrinking
each assay's weights toward the panel-wide constant, `w(λ) = (1−λ)·w_panel + λ·w_i`, gains on both — the figures
below are over the constant fitted in this out-of-sample protocol, not the §3.3 one.

**Shrinkage is the fix, and a single level is enough.** This is the classical variance-reduction argument: shrink toward a pooled
value by the ratio of between- to within-group variance \cite{james1961stein}. The strength has a closed form — `λ_i = τ²/(τ² + σ²_i)`,
with σ²_i the sampling variance of an assay's fitted weights from six half-splits and τ² the between-assay
variance — and on indels it reaches **+0.0022** against +0.0025 for a hand-tuned k with no search.

The control says what does the work: **permuting those coefficients across assays** changes the gain by at most
**+0.0005** on indels, inside its own spread, and is 0.0009 *better* on substitutions. **What matters is that the estimate is shrunk, not how finely**: on indels a flat λ of 0.60 gains +0.0062 where the
derived median of 0.41 gains +0.0052, so the closed form is if anything over-shrinking. We report the per-assay form
because it needs no hand-chosen constant, not because its adaptivity earns anything.

**And it is predictable before you fit.** The oracle gain is not evenly spread across assays. It is explained by
the **ambiguity** of the pool on that assay — the variance of the experts' own scores, the term the ensemble
decomposition turns on \cite{audhkhasi2013generalized,wood2023unified} — and, negatively, by how much data the
assay has (r = −0.279). A leave-one-assay-out predictor from those two statistics reaches r = **+0.628** without fitting a per-assay weight
vector, against **+0.002** for a permuted predictor, so whether adapting the weights is worth attempting can be read
off before any of it is done.

**And it is not spread evenly.** Ranking assays by pool ambiguity, the top quartile holds **57%** of the total
allocation headroom with a median gain of **+0.0117**; the bottom quartile is flat, at +0.0009 and 5%. Restricting
the oracle to the quarter the predictor ranks highest still captures **+0.0050** of the +0.0077 available. A
practitioner with a panel can therefore rank their own assays by ambiguity and know, before fitting anything,
which ones make adaptation worth the attempt.

Disagreement between the raw predictions is weaker, at r = +0.509, and skill-weighting it weaker still: what helps
is the spread of the experts' *scores*, not the correlation of their *predictions*. Consistent
with that literature we report this as a trade-off, not a maximand — pushing disagreement further by residualising
an expert against the pool collapsed its accuracy to −0.33 and bought nothing.

## 3.5 A second benchmark: the bound has two parts

We repeat both measurements on ProteinGym's **indel** benchmark — 65 of its 66 assays and 61,209 variants that carry both a measurement and a fold, a
different mutation type, and a different expert pool: three published supervised indel models whose
out-of-fold predictions ship with the benchmark, so this half involves no training and the comparison is
exact.

Measured the same way, the oracle gap is **+0.0084** on indels against +0.0051 on substitutions, on assays whose
median variant count is **154** rather than thousands.

The oracle gap is 1.6 times larger on indels, which on its own would say the headroom is substantial here. The
split test says otherwise: weights fitted on half an assay's variants **lose** 0.0032, where the same procedure
gains +0.0047 on substitutions. The difference is assay size — across indel quartiles the out-of-sample gain runs
−0.0053, −0.0023, −0.0002 and **+0.0044**, so only the largest, at a median of 490 variants, recovers any of it.

**The representation transfers too.** Our differential encoder is the strongest single expert on the indel pool at
**0.8858** against 0.8231 for the best published model, lifting the three-expert blend from 0.8438 to **0.8934**. On FLIP2's seven usable splits it beats a ridge on mean-pooled ESM-2 embeddings on six of seven (**0.43 against
0.26**), though not on the features alone — a ridge on them scores 0.15, so the gain is the view with a nonlinear
head.

Per-assay weighting is therefore limited twice: by how much the pool disagrees, which the oracle measures,
and by whether the assay carries enough variants to estimate the weights at all. Substitutions have a
small first bound and a partly estimable one; indels have a larger first bound that is almost entirely
estimation noise. **Assay size, not only pool diversity, decides whether adapting weights is worth attempting.**

## 3.6 What this means for the field
This is the forecast combination puzzle \cite{claeskens2016forecast}, measured in a domain where it had not been:
weight estimation error, not a shortage of mechanisms, caps the adaptation lever.

**The bound is a function of the metric.** Every oracle here maximises Spearman, including the +0.0051 headline.
Under the metric §5 argues a campaign experiences — top-of-list recall — the transferable headroom is **+0.0130**
against **+0.0046**, a factor of 2.8, and the weights a Spearman objective selects capture **10.4%** of it. So
+0.0051 bounds Spearman at fixed pool and per-assay weights; it is not a claim that weighting is worthless under a
ranking objective, where the lever is three times larger.

**The rule that reaches it works at the threshold a campaign operates at.** Fit each assay's weights to maximise
top-of-list recall on half its variants, then shrink toward the panel constant. At top-1% this reaches **0.1239**
against **0.1146** for Spearman-selected weights: **+0.0093**, CI [+0.0014, +0.0171]. The advantage is not
detectable at 5% (+0.0029, CI [−0.0028, +0.0085]) or 10% (+0.0014), and on indels the same rule is the worst of the
four candidates — the same cause in both cases, since 5% of a 154-variant assay is eight variants and the counting
statistic is not estimable there. The estimability story of §3.4, applied to a noisier statistic.

**When the oracle is small, the pool is the problem**: the next +0.01 has to come from an expert that disagrees
usefully, which §4 builds. A pool built to disagree more could make gating worthwhile again.

## 4 The expert

Allocation is bounded in the aggregate and larger under the deployment metric, but on neither measure is it the
lever: an expert change is worth more than twice as much. This section builds one from a different view of the
same information, then measures which of its design choices carry the gain and which are capacity in disguise.

## 4.1 A mechanism test decides the features

If a mutation's effect were a property of the mutant residue, the residue alone would predict it. We test that
instead of assuming a representation. Three ESM-2 650M layers \cite{esm2} (20, 30, 33) are extracted on both the
wild-type and the mutated sequence, and the question is what has to be passed to the head:

Each view is retrained from scratch; the per-assay scores behind every entry are released.

| representation | score | increment |
|---|---:|---:|
| site vector of the mutant (layer 33) | 0.432 | — |
| + three layers stacked | 0.464 | +0.032 |
| + ±4-residue neighbourhood | 0.480 | +0.016 |
| **+ wild-type layers and difference terms** | **0.582** | **+0.103** |

The mutant's absolute state, even with its neighbourhood, is **0.102** below the differential view, and the
difference is three times the next largest step. Stacking layers helps a little and local context helps a little; the
change is what carries the signal. The effect is not a property of the mutant residue but of the change, read in
context, and the features follow: 12,800 dimensions of `mut`, `wt` and `mut − wt` with mean-pooled ±4 windows.
**The representation is a conclusion about the problem, not a design choice asked of the reader.**

## 4.2 Distillation, and a residual per functional category

A 12,800-dimensional head trained on a few thousand variants per assay overfits before it learns, so we regularise it by distillation \cite{hinton2015distilling} from the two strongest experts: their per-assay z-scores give a teacher `t = 0.4·Kermut_z + 0.5·AMK_z`, and the
loss mixes the target with it at α = 0.9, re-selected inside each fold on training assays and chosen 0.9 in all
five. Distillation is worth +0.114 — the largest single step in the encoder's development.

Assays fall into five categories that behave differently, so we add a low-rank correction to the head:
`y = MLP(x) + U_c V_cᵀ x`, with `U_c` zero-initialised and rank 8, `c` the assay's category — a low-rank
adaptation in the sense of \cite{hu2022lora}. The branch is
worth **+0.024** standalone and **+0.0014** in the fusion — the gap is the decorrelation argument in
miniature, since a residual that makes an expert better can make it less useful to a pool already holding
what it learned.

**The control that decides the interpretation.** A shared branch with the same rank has one fifth of the
parameters and is indistinguishable from no branch (−0.0008, 2/4 seeds); the per-category branch beats it
by **+0.0214** standalone with every seed positive, on a matched per-branch comparison. **The gain needs
the category structure, not the parameters.** Rank 4 and rank 8 differ by 0.0002, so the branch is
saturated far below what memorising a category would require.

## 4.3 Variance, and four fixed weights

Eight runs of the same architecture differ by about 0.004 in the official metric, so we average predictions per
variant rather than scores — the deep-ensemble recipe \cite{lakshminarayanan2017deep}: +0.023 standalone but only +0.0022 in the fusion, which already averages four experts.

The pool is four experts: Kermut \cite{kermut}; the site-wise structural expert we call `D`; a kernel-ridge predictor over per-residue language-model embeddings and evolutionary profiles that we call `AMK`; and `X`, the encoder of §4.1. The fusion is four numbers, `0.00·D + 0.40·Kermut + 0.40·AMK + 0.20·X`, selected on the training assays
of each fold and applied to the held-out ones — exactly the protocol the tuned constant uses. The search drives the additive-structure weight to 0.00 in 14 of 15 seed-by-fold cells and the new expert to 0.20
in all 15. Under the official metric:

Run on our submitted score file, the benchmark's own evaluation script reports **0.692** for the fusion against
**0.657** for Kermut \cite{kermut} — a lead of **+0.035** — with 0.778 / 0.671 / 0.626 across the three fold schemes.
That output is included with the submission, so the number is the benchmark's rather than ours.

The components assembled into one closed-form predictor reach **0.663 on 217 assays against Kermut's 0.657 on identical
folds**, +0.006 within [$-0.006$, $+0.014$], 134 assays won to 83 --- not the AMK expert alone, which scores 0.662, and with
nothing trained. The interval includes
zero, so this is a reproducible lead rather than a demonstrated improvement, and it reverses on the contiguous split
($-0.013$).

## 4.4 What the ablation rules out

The strongest evidence here is the completeness of a negative result. Every component that adapts or compresses the
representation has been measured on the same panel under the same protocol:

| learned on top of the frozen representation | supervision | delta |
|---|---|---:|
| per-assay context-conditioned metric | a few thousand variants | −0.0016 |
| cross-assay linear probe as a prior mean | ~580,000 variants | −0.0082 |
| cross-assay contrastive projection | 123,114 variants, 10.9 M parameters | −0.0636 |
| co-distillation from the fusion | — | −0.0002 |

**Every entry is negative, and the most heavily supervised is the most negative** — the opposite of what a capacity-limited
model would show, which is what makes this a statement about information rather than optimisation.

**An expert's value is its disagreement, not its accuracy.** Measuring this directly: each of the five experts
in the bundle is added to the pool formed by the other four, under the nested-constant protocol, and its marginal
value compared with its standalone score and with its disagreement from that pool.

Figure 1 (right) shows all thirteen. A signal that indicates generalisation need not select models \cite{nagarsekar2026generalisation}; here
marginal value tracks disagreement at r = **+0.786**, and standalone accuracy does not predict it at all: across the five experts r = **−0.200**, and the weakest alone contributes the most — the
encoder at 0.6449, adding +0.0118 — while the strongest contributes +0.0028 at 0.6651. The correlation's *magnitude*
is not robust to which experts enter it: dropping the encoder's four points gives +0.500, and the seven points
contributed by the published experts alone give +0.929. We report the full set and the split rather than the headline
alone. A noise column, a shuffled copy and a negated copy each score **+0.0000**, so the measurement is not an
artefact of enlarging the weight search.

That reframes what building an expert means: useful disagreement comes from a different *view* of the same
information, not from a different optimiser, loss or bigger model. The objective is to maximise residual disagreement subject to a competence floor, and **the floor is measurable**.
Degrading the expert's predictions with noise traces a clean frontier: marginal value peaks at a small degradation
(ε = 0.25 gains **+0.0086** against +0.0077 untouched) and then falls monotonically to +0.0063 at ε = 2. **The
expert sits within 0.0009 of the frontier** — a slightly less accurate version would contribute slightly more, and
the curve falls away steeply from there. The same sweep along a residualisation axis is not a frontier: its
isolated second peak comes from re-importing per-assay structure, the artefact §3.4 identifies. **The principle is not specific to proteins**: for any pool, an expert contributes what the pool cannot already
explain, and its accuracy alone is a poor guide.

## 5 What the ranker is worth

The preceding sections argue about where gain comes from. This one asks what the ranker is worth — on the
benchmark's own terms, on the terms a laboratory uses, and where it does not help.

## 5.1 Measuring it the way the leaderboard measures it

Every number below is computed from the released per-mutant predictions: per-assay, per-scheme Spearman from those
predictions, aggregated by the official `performance_DMS_supervised_benchmarks.py` unmodified. As a control we run the
same correlations recomputed from Kermut's predictions. The control reproduces the published per-assay table on **217 of 217 assays** to the precision that table
is published at: mean absolute difference **0.00026**, maximum **0.0005**, every residual inside the
released file's three-decimal rounding. Our folds are bit-identical to the released distribution.

| model | official | random | modulo | contiguous |
|---|---:|---:|---:|---:|
| Kermut (published rank 1) | 0.657 | 0.745 | 0.633 | 0.593 |
| our fusion | **0.692** | 0.778 | 0.671 | 0.626 |

Kermut is one of the four experts, so this is a fusion result and we report it as such: +0.035 is what adding
complementary experts to that single model is worth, and every scheme improves. It is not the best number on this panel: \cite{gao2026autoscientists} reports **0.700** from an
agent-discovered Kermut extension we neither reproduce nor compare against. Our contribution is §3's measurement, not
the ranking.

## 5.2 The aggregate hides the category, and the top of the list

Per functional category:

| category | ours | Kermut | delta |
|---|---:|---:|---:|
| Stability | **0.850** | 0.817 | +0.033 |
| Expression | 0.697 | 0.670 | +0.026 |
| Binding | 0.655 | 0.619 | +0.036 |
| Activity | **0.644** | 0.610 | +0.034 |
| OrganismalFitness | 0.636 | 0.597 | +0.040 |

Every category improves, and the spread is the part that matters downstream: 0.850 against 0.644 is a
0.21 gap, so a laboratory working on an activity assay is operating at the bottom of the range we report.

Spearman is a whole-list statistic. A campaign has a library and can assay tens of candidates, so the
question is whether the top of our ranking contains the top of the true ranking. For each assay and split
we take the top *k* ∈ {1%, 5%, 10%} and measure how many land in the true top *k*, aggregating the
official way:

| top of the list | recall | random | lift |
|---|---:|---:|---:|
| 1% | **0.115** | 0.010 | **11.5x** |
| 5% | **0.241** | 0.050 | **4.82x** |
| 10% | **0.346** | 0.100 | **3.46x** |

These come from the same released predictions as the aggregate in §5.1, so a reader re-running them on the published
file gets these numbers. An earlier version of this analysis used a separate score file whose unit-level values
differed from the release by 0.008 on average and gave 0.119 / 0.247 / 0.350; that file is not the authority here.

Ordering the top 5% recovers about a quarter of the true top 5%, roughly five times random. It is also
category-dependent in the direction the table above predicts: **7.8x on Stability**, 4.3x OrganismalFitness, 4.3x
Expression, 4.2x Binding, and **3.4x on Activity** — and activity is what
function-oriented campaigns care about. **The ranker is roughly twice as good at prioritising stability mutants as
activity mutants**, and the intervals separate.

Ranking and ground truth are computed within an assay-by-split unit on the released files, so the reference is
independent of §4; the lift, not the raw recall, is what compares across categories.

## 5.3 The operating range

**87 of 217 assays regress** against the previous four-expert fusion, with a median improvement of
+0.0016 — roughly half the mean, so the gain is carried by a subset. **Expression is the only category
that regresses on average** (−0.0018).

**The effect disappears on large assays.**

| quartile of mutant count | mean delta | regression rate |
|---|---:|---:|
| smallest | **+0.0073** | 0.255 |
| second | +0.0017 | 0.444 |
| third | +0.0024 | 0.407 |
| **largest** | **+0.00003** | 0.500 |

The size regime is part of the method's specification, not a footnote: the gain is concentrated in assays with
fewer measurements and vanishes on the largest quartile. It is a property of the correlation estimate rather than
of the feature budget, since the baseline has more data there too.

**Coverage is partial and coupled.** The encoder needs a wild-type sequence and covers 182 of 217 assays; the other
35 fall back to an older expert and still show +0.0029, though not from their own predictions — the nested weight
search fits one vector per fold over all training assays, so replacing the expert elsewhere moves the weights
applied to them.

## 6 Limitations and Ethical Considerations

### Limitations

**The operating range is specific and §5.3 measures it**: recall is twice as high on stability as on activity, and
the improvement reaches +0.00003 on the largest quartile. The aggregate is the centre of that range, not a property
of any one assay.

**The structural experts are inherited, not retrained inside each outer fold**; a fully nested protocol would
retrain them per fold. The headline, the scheme breakdown, the category breakdown and the top-of-list analysis are all computed from the
released per-mutant predictions under the benchmark's own aggregation, so every number in §5 is reproducible from the
file that ships with the paper. An earlier draft reported 0.694 from a separate submitted score file; that file's
unit-level Spearman values differ from the release by 0.008 on average, and the release is what the paper now reports
and what a reader can check.

**Scope of the evaluation.** Every result is on ProteinGym substitutions, ProteinGym indels, or FLIP2's published
splits, the panel is skewed toward particular families and assay types, and the top-of-list analysis characterises a
*ranking*; turning one into a measured hit rate is a prospective study against a wet-lab readout. The claims stop at
the ranking.

### Ethical considerations

**Dual use.** Protein fitness predictors can be applied to gain-of-function engineering. Our method ranks
a user-supplied set of single-residue variants; it does not generate sequences, does not perform design,
and offers no capability beyond what public ProteinGym baselines already provide. Ranking is nevertheless
the step deciding which candidates a laboratory synthesises. We release predictions for existing public
assays only.





**Data and released artifacts.** All assays are previously published deep-mutational-scanning datasets distributed
by ProteinGym: no new experimental data, no human subjects, no clinical material. The supplementary material adds per-mutant predictions
for the fusion, the out-of-fold predictions of each expert that the allocation analysis needs, the code behind every
reported number, and the recovered kernel. The code is permissively licensed; the expert prediction tables are research-use only because they derive from
third-party methods.

## 7 Discussion

### What this contributes to protein engineering

A protein engineer choosing mutations against an assay budget needs a ranking they can act on, and the field's
papers are not organised around that. Two deliverables follow. The first is a **calibrated expectation**: the top 5% recovers
24.1% of the true top 5%, 7.7x on stability assays against 3.4x on activity, and no advantage on the largest — a profile that lets a laboratory decide how much of the ordering to trust for its own property, which
aggregate Spearman cannot express. The second is **the boundary** — the regressing assays, the category that regresses on average, and the size
regime at parity. For a practitioner the boundary is worth more than the mean: it is the difference between
trusting a ranking on a familiar assay family and being surprised on a new one.

Three challenges arise from using AI here. Wet-lab validation is the binding constraint, and this paper places its
claims at the ranking rather than the bench. Assay data is heterogeneous in ways metadata does not capture, so a
category-averaged metric can look stable while individual assays move sharply both ways. And the ecosystem rewards
leaderboard movement over characterisation, which is what a domain user needs most.

We give back to the benchmark we use: verified end to end, per-mutant predictions for all 696,311 variants so the
evaluation stands without our code, and its difficulty structure characterised across categories, sizes and splits.

### What this work gives, and what would overturn it





The experiment we would run next is prospective: generate a candidate list from the ranking, assay it
alongside a random control, and measure whether the top-of-list lift becomes a hit-rate lift at the bench.
Until then the honest claim is about rankings, not discoveries.

**What would overturn this.** Three developments would move the conclusion, and each is measurable with the
protocol of §3. A pool whose experts disagree more than this one's — the oracle is a function of
disagreement, r = +0.534 — would raise the ceiling. An assay regime with many more variants per assay would
make the weights estimable where they are not, shifting the bound from "small" to "large enough to matter". A
gating mechanism that beats a tuned constant by more than the seed-to-seed spread would break the claim that
none does. Any of the three would be reported by the same three numbers this paper reports.