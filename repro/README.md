# Rebuilding the reported predictor

**What this directory is for.** The paper reports numbers on the official ProteinGym supervised-substitution panel. This is the sequence of commands that
regenerates them from public inputs, in the order they have to run, with the resources each step needs. **Anything that cannot be rebuilt is named as such
rather than implied to work.**

## What is public and pinned

| component | source | pinned |
|---|---|---|
| ProteinGym substitutions | the benchmark release | 217 assays, three official fold schemes |
| ESM-C 600M per-residue features | `biohub/ESMC-600M` | revision in `featurize.py` |
| ESM-2 650M per-site features | `facebook/esm2_t33_650M_UR50D` | revision in `featurize.py` |
| MSA and LLR side features | computed from the benchmark's own alignments | `sidefeat.py` |
| ProteinMPNN structural log-odds | `dauparas/ProteinMPNN`, `vanilla_model_weights/v_48_020.pt`, revision `8907e667` | `structfeat.py` |
| Kermut comparison column | the released out-of-fold predictions | read, never trained on |

**No Kermut prediction, distillation target, teacher output or residual is read by the predictor.** Kermut appears only as the external baseline column,
and `check_no_teacher.py` asserts it.

## The five steps

```
1  featurize.py     public checkpoints  ->  per-assay feature caches        (GPU, ~48 GB, hours)
2  sidefeat.py      benchmark alignments ->  9-dim evolutionary block       (CPU, minutes)
3  structfeat.py    ProteinMPNN          ->  structural log-odds block      (GPU, hours)
4  predict.py       the four blocks      ->  one joint read-out, OOF        (CPU, minutes)
5  aggregate.py     OOF predictions      ->  the official metric            (CPU, seconds)
```

**Step 4 is the only step that is the method.** Steps 1–3 produce inputs any comparable method would use, and step 5 is the benchmark's own aggregation.

## The method, exactly

```
k(x, x') = ( K_main + K_side + K_site + K_struct + eta * K_subst ) / (4 + eta)

u(i, a->b) = q(t_i) * (v_b - v_a)                    the factored substitution term
q(t_i)     = sigmoid(W t_i)                         per-coordinate modulation from the frozen site context
K_subst    = k(u(x), u(x'))                          squared exponential on the factored features

alpha = (K_S + lambda I)^-1 (y_S - m_S)              one solve on the target assay's training fold
f(x)  = m_S(x) + k(x, S) alpha
```

**One kernel, one solve, one prediction.** `eta = 0.2` is the value the sweep selected and it is a fixed constant, not tuned per assay. `lambda` is selected
per assay-fold by inner cross-validation over a fixed grid. **The block subset is not selected** — all four blocks enter, which is the difference between
this and the configuration-averaging pipeline of the earlier draft.

## What the factorised term is trained on, and what is held out

**`u` is trained on the labelled variants of other assays, then frozen.** The split is by **UniProt**, not by assay: 217 assays cover 186 proteins, so an
assay-level split would put two assays of one protein on opposite sides. `train_subst.py` builds the split and `--protein-disjoint` is the default.

**Nothing from the target assay's test fold enters training or model selection.** The target assay's training fold fits `alpha` and nothing else.

## Running it

```bash
python repro/check_inputs.py            # verify the caches and checkpoints are present and hashed
python repro/featurize.py --assay $A    # one assay end to end, ~3 min on one H100
python repro/predict.py   --assay $A    # the joint read-out on that assay
python repro/aggregate.py --panel       # the official metric over whatever OOF exists
```

**A single assay is the reproduction unit.** `featurize.py --assay` then `predict.py --assay` then comparing to the published OOF row is the check that
matters, and it takes minutes rather than the hours the full panel needs.

## What cannot be rebuilt, and why it is in the paper

**The second per-residue representation used by the earlier reported pipeline is not released**, which is why the paper reports a rebuildable figure of
0.654535 alongside the reported 0.663235. **This directory rebuilds the single-predictor method, not that historical pipeline.**

**The structural cache covers 182 of 217 assays.** `structfeat.py` regenerates it for the rest given a structure; `predict.py --no-struct` runs the
three-block configuration and is what the wider-coverage experiments use.

## Licence and data

`LICENSE-WEIGHTS.md` records the terms of each checkpoint. The benchmark data is used under its own terms and is not redistributed here.
