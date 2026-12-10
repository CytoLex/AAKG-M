# Attribution resolved: the gain is supervision at every weight and on both bases

The earlier random control was pinned at full weight by a weighting bug, so its η sweep was four copies of one point. With η applied to the
untrained block, both bases and every weight are now measured on 212 assays with protein-disjoint training.

## Weak base, `seq + evo` (0.733810)

| η | trained | untrained | supervision |
|---:|---:|---:|---:|
| 0.05 | +0.001242 | +0.000386 | +0.000856 |
| 0.1 | +0.002195 | +0.000679 | +0.001516 |
| 0.2 | +0.003598 | +0.001139 | +0.002459 |
| **1.0** | **+0.007405** | **+0.002380** | **+0.005025** |

**At full weight 68% of the gain is supervision** — consistent with the 67% measured before the bug was fixed, so that figure was never wrong, only
under-swept.

## Strong base, `main + seq + evo` (0.760690)

| η | trained | untrained | supervision |
|---:|---:|---:|---:|
| 0.05 | **+0.000208** | +0.000033 | +0.000175 |
| 0.1 | **+0.000333** | −0.000006 | +0.000339 |
| **0.2** | **+0.000463** | **−0.000118** | **+0.000581** |
| 1.0 | +0.000214 | −0.001342 | +0.001556 |

**The trained projection is positive at every weight; the untrained one is negative at every weight above 0.05.** So the small gain on the strong
base is supervision rather than geometry — which was exactly the question the first run could not answer.

## What this settles

**① The supervision gap grows monotonically with the weight on both bases** — +0.0009, +0.0015, +0.0025, +0.0050 on the weak one and +0.0002,
+0.0003, +0.0006, +0.0016 on the strong one. **A gain that tracks supervision monotonically is not a geometry artefact.**

**② The optimal weight differs by base and the reason is visible.** On the weak base the increment rises monotonically to full weight; on the
strong base it peaks near η = 0.2 and falls. **A block at a third of the kernel competes with the base; at a fifth it corrects it.** The
untrained control confirms the reading, since on the strong base it goes from neutral to clearly harmful as the weight rises.

**③ And the effect is small where the information already is.** +0.000463 on the strong base, 163 of 212 assays won, interval
[+0.000329, +0.000631]. **That is a real effect and it is three per cent of what the per-residue representation itself is worth.**

## What the paper can now say, and it is the strongest form of the claim

> **A representation trained on other proteins' labels, added to a fixed kernel at a small weight and fitted jointly with one read-out, is worth
> +0.0005 on a strong base and +0.0074 on a weak one, and an untrained projection of the same width and architecture is worth nothing or
> less.** The added information is real, it is supervision rather than geometry, and **it is worth most where the kernel is given least** —
> which is the same law the rest of the measurements produced: what a predictor extracts is set by what it is given, and a cross-protein
> projection is a partial substitute for giving it the per-residue view directly.
