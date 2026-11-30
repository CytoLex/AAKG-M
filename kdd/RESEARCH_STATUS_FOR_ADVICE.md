# Research status, for external advice

Written for a reader who has seen none of this before. Everything numeric is measured and reproducible from the
artifacts described at the end. Where I was wrong earlier and corrected it, that is said explicitly, because the point
of this document is to get advice rather than to present a finished story.

## What the work is

A measurement study of expert fusion in protein fitness prediction, plus a predictor built on what the measurement
implies. Target venue: **IJCAI 2027, AI4Science special track** — abstract due 2027-01-04, full paper 2027-01-11.

The manuscript is 9 pages (7 body + 2 references, exactly at the limit), 34 references, anonymous, compiles with no
overfull boxes or undefined citations. Title: *What Expert Fusion Can and Cannot Buy in Protein Fitness Prediction*.

## The claims, and what stands behind them

| claim | number | how it is checked |
|---|---|---|
| Allocation headroom is small compared with changing the pool | oracle **+0.0051** [0.0038, 0.0066] against expert lever **+0.0122** [0.0099, 0.0144]; ratio 42% | same panel, same aggregation, disjoint intervals |
| The bound is not selection noise | random-other-assay weights give **−0.0064** [−0.0083, −0.0043] | matched per-assay selection, zero information |
| The bound depends on the metric | transferable headroom **+0.0130** under top-5% recall against **+0.0046** under Spearman | same protocol, both metrics |
| A recall-targeted rule reaches it, at one threshold | top-1% **+0.0093** [+0.0014, +0.0171]; 5% and 10% not detectable | bootstrap over assays |
| Seven gating mechanisms all fail to beat a tuned constant | range **−0.00053 to +0.00025** | 217 assays, 651 assay-by-split units |
| Expert value tracks disagreement, not accuracy | r = **+0.786** over 13 expert-into-pool pairs; standalone accuracy r = **−0.200** | noise, shuffle and negate controls each +0.0000 |
| Where the headroom is can be predicted before fitting | LOO r = **+0.628**; top ambiguity quartile holds **57%** | permutation null +0.002 |
| The resulting predictor is competitive | **0.692** against **0.657** for Kermut, +0.035 | ProteinGym's own evaluation script |
| Per-category | 0.850 / 0.697 / 0.655 / 0.644 / 0.636 vs Kermut 0.817 / 0.670 / 0.619 / 0.610 / 0.597 | same script |
| Top-of-list utility | recall 0.115 / 0.241 / 0.346 at 1/5/10%, lifts 11.5x / 4.82x / 3.46x | same predictions |

## What we have since learned about the method, which the paper does not yet say

This is the part that most needs outside judgement.

**CORRECTED 2026-11-30.** This section previously claimed the predictor is close to an average of two *published*
models. That was wrong on two counts and the correction matters in the project's favour:

- **AMK is ours.** `data/README.md` describes it as an "assay-adaptive mixed structure kernel" produced by our own
  `cytolex-kernel-full217` / `cytolex-kernel-readout` projects, and the repository README calls it "our structural
  expert". It is not an external entry. Its standalone score, 0.6611, is the best of any single expert and above
  Kermut's 0.657.
- **The algebraic expansion was invalid.** α = 0.9 is a loss coefficient, not an information share; the teacher is
  itself re-standardised, `t = z(0.4·Kermut_z + 0.5·AMK_z)`, and the student sees the true labels on the remaining
  weight. A student fit toward a teacher is not equal to it.

So 60% of the fusion weight belongs to our own two components, and the honest open question is not "is this an
average of published models" but "**what does AMK add over Kermut, and what does X add over both**" — which is
answerable and is the item the advisEr should weigh first.

**The disagreement result is not robust to which experts enter it.** r = +0.786 over thirteen points falls to **+0.500**
when our encoder's four points are dropped, and is **+0.929** over the seven points the published experts contribute.
The paper reports all three now, but the headline number is the fragile one.

**Nothing we added to the pool helped.** Greedy forward selection over all 37 stored prediction files found no expert
that improves it; equal-weight additions scored 0.6765–0.6881 against the fusion's 0.6909.

**Two objectives aimed at disagreement failed, one harmfully.**

| attempt | standalone | marginal value to the pool |
|---|---:|---:|
| baseline control | 0.5027 | +0.0005 |
| decorrelation penalty λ = 0.05 / 0.2 / 0.6 | 0.4941 / 0.4646 / 0.3725 | +0.0000 at λ=0.05 |
| residual-extrapolation target β = 1 / 2 | 0.2914 / 0.1613 | **−0.0095 / −0.0166** |
| shipped encoder X, for reference | 0.6440 | **+0.0105** |

**Adding information works, and is small.** Unused local statistics (±8 mean, ±4 s.d.) plus assay context bought +0.027
standalone; four-seed averaging +0.041; distillation a further +0.030. Combined marginal value reached **+0.0042** — the
first positive result in five attempts, still 40% of X's.

**Selection and distillation are substitutes.** Rank-oriented model selection (choose the epoch by held-out Spearman
rather than a fixed 30 epochs — which the shipped pipeline never did) is worth **+0.050** to a distillation-free model
and **−0.006** to a distilled one. Distillation already regularises; a second regulariser adds variance. Rank-warped
targets behave the same way: +0.014 without a teacher.

## The competitive situation, which has changed twice

**AutoScientists reports 0.700 on the same 217 assays**, from "a three-GP ensemble that combines Kermut's structure
kernel with expanded zero-shot features, greedy diversity-based feature selection, and quantile warped targets". Their
own ablation attributes the gain to the warping and rank-oriented selection, at a cost of +0.006 MSE. So the current
best number is 0.700 and our 0.692 is behind it.

**ProteinGym has migrated.** The repository we submitted to (`OATML-Markslab/ProteinGym`) last had code pushed in March
2026. The live project is a new organisation, `github.com/ProteinGym`, with `proteingym-models` (model submissions),
`proteingym-benchmark` (DVC pipelines) and ProteinGym2.0 datasets — commits dated 23, 29 and 30 November 2026. New model
submissions are Docker images run through the `evedesign` framework, and the policy says "straight-forward ensembles are
not sufficient for inclusion". Our open PR is on the superseded repository and has no reply; a comment tagging both
maintainers is the most recent activity on it.

Note that ProteinGym 2.0's supervised benchmark currently lists a single dataset, while the published v1.3 benchmark we
evaluated on has the 217 assays. So our evaluation is on the current published benchmark, not on an obsolete one.

## The arithmetic that constrains everything

On 211 assays the pool reaches 0.6971 with X and 0.6890 without. **0.700 needs a marginal value of +0.0176.** The
largest expert-level gain measured anywhere in this paper is the encoder's **+0.0122**; the best any new expert produced
in this campaign is **+0.0042**.

**CORRECTED 2026-11-30.** This previously read "the pool's own oracle ceiling is about 0.697, so distillation or
recombination cannot reach 0.700". That derivation was invalid: it added the allocation gain of +0.0051 measured on a
**three-expert pool over 182 assays** to a fusion score of 0.692 measured on **217 assays**, and it treated the best
point of a **0.1-step simplex grid** as an information bound. The grid is not a bound on what is learnable, it does not
cover variant-conditioned prediction or nonlinear fusion, and the two numbers come from different pools and panels.

What the measurements do support: within this pool, at this panel, adjusting constant weights buys little. They do not
establish a ceiling on the task, and nothing here rules out a predictor built from other information. The figure of
+0.0176 "needed" came from a 173-assay panel and is not comparable to the 217-assay numbers either.

## The three questions I would most like answered

**1. Is the contribution enough without beating 0.700?**
The framing is a measurement paper: allocation is worth 42% of the expert lever, the bound is metric-dependent, expert
value is disagreement rather than accuracy, and the loss from estimation error is repairable and concentrated. One
external reviewer scored it 6.0–6.5/10 and called it borderline-to-weak-reject, with the main objections being that the
contribution is measurement rather than method, and that the disagreement claim is over-stated by its title. Is a
rigorous negative-and-quantitative result of this kind enough for IJCAI AI4Science, or does it need a model that wins?

**2. If a SOTA single model is required, is this the right recipe?**
Based on Uni-MOPD's finding that the starting point dominates, the plan would be: stage 1, train the student to
reproduce the pool blend directly (the analogue of their weight merge, which we cannot do across a GP, a structural
expert and an MLP); stage 2, short refinement with rank-warped targets, rank-oriented selection, structure features and
other baselines' published scores as inputs; stage 3, select features by measured marginal value rather than diversity,
which is our own result. Estimated landing 0.70–0.72 if the downloads work out, 0.69–0.70 if not. Is that the right
allocation of one to two weeks, and is there a better idea in this space?

**3. How should the ensemble expansion be handled?**
The paper's headline model is nearly `0.48·Kermut + 0.50·AMK`. Options we see: state it in the limitations and scope the
claim to the measurement; remove the pool distillation from X so the expansion no longer holds, at the cost of about
0.04 standalone; or drop the predictor table entirely and publish only the measurement. Each loses something. Which, and
why?

## What exists to build on

Artifacts, all public in `github.com/CytoLex/AAKG-M`:

- `submission/predictions/fused_per_mutant.csv.gz` — per-mutant predictions, 2,088,933 rows, the authority for every §5
  number.
- `submission/oof/README.md` — the expert bundle (86 MB), the compact indel bundle (1.9 MB), and 80 ablation score tables
  (0.68 MB), which together reproduce §3 and §4.
- `kdd/VERIFICATION_LEDGER.md` — every number with its provenance and whether it reproduces.
- `kdd/DECORR_EXPERT_ATTEMPT.md`, `kdd/SELECTION_EFFECT.md`, `kdd/NON_ENSEMBLE_PATH.md`, `kdd/SOTA_SINGLE_MODEL_FEASIBILITY.md`
  — the recent experimental campaign, including the failures.
- `kdd/headroom/` — one script per claim, each runnable against the released inputs.

Compute: an H100 partition and a 4090 partition on a shared platform, with an existing pipeline that trains a
representation head in about eight minutes on precomputed features.

## What I would flag about the current manuscript's provenance

The AI-usage statement was removed at the author's direction. The question of whose sentences these are is therefore
open, and an advisor who has opinions about that should say so directly.

## Honest summary

The measurement half of the paper is solid, self-consistent, and every number in it reproduces from a released artifact.
The model half is weaker than the manuscript implies, the current best number on the benchmark is 0.700 rather than our
0.692, and the submission channel we used has been superseded. The question I cannot answer from inside is whether the
measurement is enough.
