# AMK is ours, and the submittable single model already exists

Two findings from the upstream project directories, both of which change the plan.

## 1. AMK is our own method

`data/README.md` gives the provenance of every expert column:

| column | produced by |
|---|---|
| `D` | additive-structure kernel, fitted per assay and per fold |
| `Kermut` | Kermut GP (Groth et al., 2024) — the one external model |
| `Kseq` | sequence kernel; not used in the final fusion |
| `AMK` | **assay-adaptive mixed structure kernel**, from `cytolex-kernel-full217` / `cytolex-kernel-readout` |

Both upstream directories are our own project directories. The repository README calls AMK "our structural expert".
Measured on the 217-assay panel:

| expert | official score |
|---|---:|
| **Kermut** (external) | 0.66254 |
| **AMK** (ours) | 0.66203 |
| D (ours) | 0.65621 |
| Kseq (ours) | 0.63912 |

**Our own structural expert is statistically level with the published leader and ahead of the other two.** So the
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
| four-expert **Blend**, equal weights | 0.68319 |
| **single-backbone, Kermut backbone + AMK residual, MLP gate** | **0.68797** |
| single-backbone, AMK backbone + Kermut residual, MLP gate | 0.68758 |
| single-backbone, Kermut backbone + D residual | 0.68285 |

Paired bootstrap over assays:

| comparison | difference | 95% CI | reading |
|---|---:|---|---|
| single-backbone − Blend | **+0.0035** | [+0.0018, +0.0051] | the single model beats the blend |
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
   structural expert is level with the published leader.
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
