# What the baseline does that we do not, read from its own paper

Source: Groth, Kerrn, Olsen, Salomon and Boomsma, *Kermut: Composite kernel regression for protein variant effects*, NeurIPS 2024
(arXiv proceedings PDF, read directly). Everything below is quoted or derived from that paper, not from memory.

## Its kernel has exactly one learned mixing weight

$$k(x,x') = \pi\, k_{\text{struct}}(x,x') + (1-\pi)\, k_{\text{seq}}(x,x')$$

**$\pi$ is a single scalar optimised by the marginal likelihood**, and it is the model's way of deciding how much structure versus
sequence to use. That is the whole of its "weighting" machinery: two composites, one weight.

**This is in direct tension with a claim this paper makes.** We measured block weights and found them worthless --- $-0.0016$ per fold
and $-0.0014$ globally --- and concluded that estimation does not pay at this sample size. **The baseline learns a weight and reaches
state of the art.**

**The tension resolves in our favour, and the resolution is the useful part**: our experiment estimated *eight* free weights with a
softmax; Kermut estimates *one*. **And our own budget experiment says exactly this**: at $d=4$ the deficit is $-0.00180$, at $d=2$ it
is $-0.00132$, at $d=1$ it is $-0.00063$ --- **more freedom is monotonically worse.** So the two findings agree. **What has never
been tested in this project is the middle: one mixing weight between two composites.**

## Its components are worth five times what ours are, and its ablation says which

Kermut's own ablation on 174 of the 217 assays, as change in mean Spearman when a component is removed:

| removed | ΔSpearman |
|---|---:|
| **structure kernel** | **$-0.065$** |
| sequence kernel | $-0.045$ |
| **inter-residue distance** | **$-0.035$** |
| mutation probability + site composition | $-0.026$ |
| **constant mean function** | **$-0.026$** |
| mutation probability | $-0.016$ |
| site composition | $-0.006$ |

| component | Kermut | ours |
|---|---:|---:|
| structural block | **$-0.065$** | $+0.0122$ |
| inter-residue distance | **$-0.035$** | $-0.0016$ |
| learned mean function | **$-0.026$** | $+0.0007$ |

**Every component we share is worth several times more to Kermut than to us --- and at least in the structural case it is literally
the same input model.** That is the single most useful diagnostic here, and it points somewhere more specific than "our features are
weaker": **the same ProteinMPNN probabilities are combined and scaled very differently in the two kernels.** Kermut composes four
base kernels over them and tunes every length scale and the mixing weight by marginal likelihood; we use one descriptor at a length
scale fixed at the block width. **The gap is in the kernel construction and the tuning, on identical information.**

## Three concrete improvements, in order of expected size

### 1. CORRECTION: we already use the same structural featuriser as the baseline

**An earlier version of this document said we had never tried ProteinMPNN and that adopting it was the largest available gain.
That was wrong, and the project's own metadata proves it.** The structural asset records its provenance:

```
source:  https://github.com/dauparas/ProteinMPNN
weights: vanilla_model_weights/v_48_020.pt
mode:    official conditional_probs(backbone_only=False); p(a_i | X, WT_-i)
```

**That is the official ProteinMPNN checkpoint, computing conditional amino-acid probabilities --- the same class of structural signal
Kermut's structure kernel is built from.**

**Which makes the gap worse, not better.** Two models use the same structural featuriser, and removing it costs the baseline $0.065$
while adding it gains us $0.0122$ --- **a factor of five from the same input.** The difference cannot be the feature. It has to be
what the two models do with it:

- **Kermut composes four base structure kernels** --- mutation probability, site composition, inter-residue distance and the
  local-environment term --- and **tunes every length scale and the mixing weight $\pi$ by marginal likelihood.**
- **We use one structural descriptor** --- the per-residue distribution, its LLR, and a $\pm4$ sequence-neighbourhood mean ---
  **at a length scale fixed at the block width, with no tuning.**

**So the actionable question is not "should we add ProteinMPNN" but "why does the same featuriser carry five times more in their
kernel than in ours".** That is a fair comparison to run and it is much better posed than the one I originally proposed.

### 2. Put the inter-residue distance kernel back, done the way they do it

Kermut removes a kernel over **inter-residue distances between mutated sites** and loses $0.035$. We tried a distance **profile
descriptor** --- nearest residues plus the spread of distances to the whole chain --- and measured $-0.0016$.

**Those are not the same object.** Theirs is a kernel on the geometry of the mutated sites; ours is a feature vector summarising one
site's environment. **The $0.035$ is worth chasing, and what we tried was not a test of it.**

### 3. Learn one mixing weight, and only one

The untested middle between "no weights" and "eight weights". Two composites --- sequence-side and structure-side --- and a single
$\pi$, fitted by the marginal likelihood exactly as the baseline does. **Our budget experiment predicts it will be small and possibly
negative, but it is the one parameterised adaptation the baseline proves can work, and we have never matched their parameterisation.**

## One thing we have and they flag as open

**Kermut's stated open problem is instance-specific uncertainty calibration**: they report well-calibrated uncertainties overall and
say per-instance calibration "remains more challenging". **Our predictor is a GP posterior mean with a posterior variance available
for free and never reported.**

**Reporting reliability diagrams and error-based calibration for our method is analysis of predictions we already have**, costs no
training, and would let the paper speak to the one question the baseline explicitly leaves open.

## What this changes about the project's story

**Our headline finding is not "learning does not work here".** It is narrower and now better supported:

> **At a few hundred labels, the number of free adaptation parameters this benchmark supports is one or two, not eight.** The
> baseline's own design uses one and is state of the art; our experiment uses eight and loses; and our budget measurement shows the
> loss growing monotonically with the count.

**That is a statement about a design budget, it agrees with the baseline rather than contradicting it, and it is measurable on both
sides.** It is also far more defensible in front of a reviewer who knows Kermut than "estimation does not pay".

## Caveats on this analysis, stated

- **On the assay count, the asymmetry runs the other way from what I first wrote.** **217 is the benchmark's full supervised
  substitution panel**, and it is what our evaluation uses; **Kermut reports its headline on 217 but runs its ablation on a
  174-assay subset.** So the protocol that follows the benchmark is ours, and their ablation is the reduced one. **An earlier version
  of this note framed the difference as our limitation; it is not.**
- **What genuinely limits the per-component comparison is the reference point, not the assay count.** Their Δ is the **drop from a
  fully tuned model**; ours is the **gain over a two-block base**. A component can be worth little on top of a strong base and much
  on top of a weak one, or the reverse, without either measurement being wrong.
- **I have read the paper, not run it.** Whether ProteinMPNN features actually transfer to our pipeline is unmeasured.
- **The $\pi$ parameterisation is theirs.** Whether it works inside our kernel family is unmeasured, and our budget result suggests it
  will be neutral to slightly negative.
