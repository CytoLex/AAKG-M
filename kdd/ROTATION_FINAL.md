# Rotating per position hurts the factored term more than the matched control

## The experiment

The intervention the paper already reported, now applied to **every arm** rather than only the factored one. An independent random orthogonal
transform per position preserves every distance within a position and every vector norm, and changes only the relationships *across*
positions. **The question is whether a loss under it is specific to a shared cross-position frame or is what any representation suffers when it
is perturbed.**

## Result, 65 assays, all seven arms, query loss

| arm | official aggregate | rotation effect | assays better | $p$ |
|---|---:|---:|---:|---:|
| factored | 0.613171 | **$-0.009471$** | 20 / 65 | **0.0025** |
| matched MLP | 0.613693 | **$-0.006550$** | 19 / 65 | **0.0048** |
| ordinary projection | 0.610186 | $+0.000813$ | 28 / 65 | 0.1923 |
| base $K_0$ | 0.610486 | --- | --- | --- |

**And the comparison that decides the attribution:**

| | value |
|---|---:|
| rotation loss, factored | $-0.009471$ |
| rotation loss, matched MLP | $-0.006550$ |
| **difference of the losses** | **$-0.002921$** |
| factored loses more in | **40 / 65 assays** |
| $p$ | **0.0202** |

## What this establishes

**The rotation effect is not generic.** The ordinary projection --- which reads the context and never the substitution identity --- is
**unaffected** ($+0.000813$, $p=0.19$). Both arms that read the substitution lose significantly. **So the intervention is doing what it was
designed to do: destroying cross-position structure only matters to a representation that has one.**

**And the factored term loses significantly more than the matched control**, $p=0.0202$, with the sign in the expected direction.

**This is the one result in the current set that supports the factorisation specifically.** It says: a shared response frame across positions
is real, the factored term uses it, and destroying it costs the factored term about 45 per cent more than it costs the control.

## What it does not establish

**65 assays.** This run covers 65, not the 182 of the main panel, because the seven-arm protocol is three times heavier per shard and only part
of the set finished. **The direction is significant; the coverage is smaller than everything else in the paper.**

**The effect is on sensitivity to an intervention, not on the score.** Head to head on the base, the factored term and the MLP trade places
across settings (see `FACTORED_VS_CONTROL_FINAL.md`). **So the defensible claim is not "the factored term predicts better"** --- it is **"the
factored term's gain comes from a mechanism the control does not have, and this intervention isolates it."**

## The one sentence the paper should carry

**A matched nonlinear control reaches the same score by a different route, and a per-position rotation that leaves within-position geometry
untouched costs the factored term 45 per cent more than it costs that control while leaving a context-only projection unaffected.**

**That is a mechanism claim supported by an intervention, which is worth more than the score difference it replaces** --- and it is what the
review asked for, though it took running the control to find that the score difference alone would not carry it.
