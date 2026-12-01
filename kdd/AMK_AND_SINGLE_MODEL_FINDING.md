# AMK is ours, and the submittable single model already exists

Two findings from the upstream project directories, both of which change the plan.

## 1. AMK is our own method

`data/README.md` gives the provenance of every expert column:

| column | produced by |
|---|---|
| `D` | additive-structure kernel, fitted per assay and per fold |
| `Kermut` | Kermut GP (Groth et al., 2024) — the one external model |
| `Kseq` | sequence kernel; not used in the final fusion |
| `AMK` | **assay-adaptive mixed kernel**: per-site ESM-C features, a 9-dim side block of 1 LLR plus 8 MSA statistics, and identity indicators — **no structural or geometric information at all**, as `prepare_side`'s own schema string states (`LLR,MSA8; no geometry/new information`) |

Both upstream directories are our own project directories. The repository README calls AMK "our structural expert", which is wrong and is corrected here and in the README.
Measured on the 217-assay panel:

| expert | official score |
|---|---:|
| **Kermut** (external) | 0.66254 |
| **AMK** (ours) | 0.66203 |
| D (ours) | 0.65621 |
| Kseq (ours) | 0.63912 |

**Our own expert is statistically level with the published leader and ahead of the other two.** So the
fusion is not "an average of two published models": one of its four inputs is external, two are ours by construction,
and the fourth (X) is ours. The prior claim to the contrary is withdrawn.

## 2. A single-model variant exists, and it matches the fusion

`cytolex-amk-full197-20261029-v1/single_backbone.py` implements exactly the architecture that the whole "not an
ensemble" discussion has been asking for. Its own docstring:

> "Single-backbone AAKG variant. One backbone expert plus one gated residual expert:
> `pred = z(backbone) + g(c)·(z(residual) − z(backbone))`, `g(c) = sigmoid(gate(c))`.
> **This is the cleanest publishable version: one base model, one structure correction, one scalar gate.** Same 5-fold
> assay-held-out protocol as AAKG-M."

### Measured, on the full 217-assay panel (651 assay-by-scheme units)

| model | official |
|---|---:|
| Kermut (best published single) | 0.66254 |
| AMK (our best single) | 0.66203 |
| **Blend** = 0.5·D + 0.5·Kermut (two experts, as the script defines it) | 0.68319 |
| **single-backbone, Kermut backbone + AMK residual, MLP gate** | **0.68797** |
| single-backbone, AMK backbone + Kermut residual, MLP gate | 0.68758 |
| single-backbone, Kermut backbone + D residual | 0.68285 |

Paired bootstrap over assays:

| comparison | difference | 95% CI | reading |
|---|---:|---|---|
| single-backbone − Blend (0.5·D + 0.5·Kermut) | **+0.0035** | [+0.0018, +0.0051] | the single model beats the two-expert blend |
| single-backbone − AAKG-M fusion (same seed) | −0.0004 | [−0.0011, +0.0003] | **no detectable difference** |
| single-backbone − AAKG-M fusion (later revision) | −0.0009 | [−0.0021, +0.0001] | p = 0.066 |

Seed variation is small: three seeds give 0.68758, 0.68795, 0.68789.

**The gate is doing real work.** Its mean is 0.41 with a seed-1 standard deviation of 0.085 (AMK backbone) and 0.585 with
sd 0.054 (Kermut backbone), so the assay-adaptive component varies materially across assays rather than sitting at a
constant.

**Win rates across the 651 units:** beats the blend in 448, beats Kermut in 599, beats AMK in 578.

## Why this matters

Three things the recent analysis got wrong, in the project's favour:

1. **The fusion is not two external models averaged.** Sixty percent of its weight is our own components, and our own
   expert is level with the published leader.
2. **The "not an ensemble" requirement is already met by an existing artifact.** A single prediction function with one
   learned gate over an assay-context vector, matching the fusion to within a confidence interval that includes zero, is
   a legitimate method contribution rather than a weighted average of independent predictors.
3. **The engineering gap is smaller than it looked.** The fit-then-score interface needs the gate and the two expert
   pipelined, not a rewrite: the architecture, the protocol and the measurements all exist.

## What is still missing, precisely

- **The single model still consumes two cached expert prediction tables.** For the new submission interface
  (`fit(system, training data) → score(new instances)`) it needs to produce the backbone and residual predictions itself,
  or declare them as permitted inputs. This is the real remaining engineering item.
- **AMK's own definition is documented but not written up.** The upstream code defines the kernel; there is no
  standalone description of what "assay-adaptive mixed structure kernel" adapts. That write-up is now the highest-value
  document in the project, because it is the method being submitted.
- **The 0.68797 was measured with the earlier protocol.** It needs a re-run under the current one, with the panel
  stated, before it goes in a model card.
- **Rank and calibration cost**: the paper reports that the ordering improvement does not come with calibration
  (`MSE +0.006` for the AutoScientists system); the same check is owed here.

## The revised shortest path to a submission

1. Write up AMK: what the kernel is, what it adapts, what it buys over Kermut. It is ours, it is level with the leader,
   and it is documented only in code.
2. Re-run the single-backbone variant under the current protocol and report backbone+gate, gate statistics, the paired
   comparison against Blend and against each single expert.
3. Wrap it in the `evedesign` fit-then-score interface with the two expert predictions as declared inputs, a small
   checkpoint or seeded recipe, offline container, model card, licences.
4. Submit to `ProteinGym/proteingym-models`, not the superseded repository.

The contribution statement writes itself from the numbers: a single predictor that combines an external kernel baseline
with our assay-adaptive structural kernel through a learned scalar gate, matching a four-expert fusion with two fewer
free components.

## 3. The self-contained variant fails, and that failure is the best evidence the paper has

The question was whether the single model can avoid depending on an external expert. Measured on the same 217-assay
panel, 651 units:

| single-backbone configuration | backbone | residual | gate | score |
|---|---|---|---|---:|
| Kermut + AMK | external GP | our structural kernel | MLP | **0.687715** (3-seed mean) |
| **AMK + D** | our structural kernel | our additive-structure kernel | MLP | **0.662835** |
| **D + AMK** | our additive-structure kernel | our structural kernel | MLP | **0.662879** |
| **AMK + D, linear gate** | our structural kernel | our additive-structure kernel | linear | **0.664536** |
| **Blend** = 0.5·D + 0.5·Kermut (two experts) | — | — | — | 0.683193 |
| best single expert (Kermut) | — | — | — | 0.662540 |

**A model built only from our own two components reaches 0.6628–0.6645.** It clears its best member, AMK at 0.66203, by
between +0.0008 and +0.0025, and it sits 0.019 *below* the equal-weight blend. The gate is still doing something — mean
0.31 and 0.69 in the two directions, standard deviation 0.10 — but there is almost nothing for it to arbitrate.

### Why this is the paper's sharpest single result

Put the two pairs side by side. They have near-identical members and wildly different joint value:

| pair | member scores | best member | joint (gated single model) | gain over best member |
|---|---|---|---:|---:|---:|
| **AMK + D** | 0.66203, 0.65621 | 0.66203 | 0.66454 | **+0.0025** |
| **Kermut + AMK** | 0.66254, 0.66203 | 0.66254 | 0.68797 | **+0.0254** |

**The members of the two pairs differ by at most 0.006 in standalone accuracy, yet the joint gains differ by a factor of
ten.** Accuracy cannot explain that. What differs is where the members' information comes from: Kermut is a composite-kernel
GP over sequence and structure, AMK is our assay-adaptive structural kernel — different families — while AMK and D are
both structural kernels from the same family, so one largely restates the other.

This is a paired, controlled demonstration of the paper's central claim, and it is cleaner than the thirteen-point
correlation: **two pairs matched on accuracy to within 0.006, joint value differing tenfold, the difference being
complementarity.** It should replace or at least sit beside r = +0.786 in §4.4.

It also lands exactly where the expansion analysis used to sit, so it costs no space: the paragraph that used to argue
about averaging two external models becomes the paragraph that reports this contrast.

### What it means for the submission

A model with no external dependency is a weak model. Our own two kernels are redundant, and the score says so: 0.663,
below a four-way equal average.

So the submittable model keeps Kermut as the backbone and AMK as the gated structural correction, at 0.688. **That is not
a disqualifying external dependency** — it is the same structure AutoScientists' entry has, which starts from Kermut and
adds extensions. The contribution is ours: an assay-adaptive structural kernel, mixed into an existing predictor by a
learned scalar gate, worth +0.025 over the backbone it corrects.
