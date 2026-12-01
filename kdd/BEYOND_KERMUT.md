# What would actually separate this from Kermut

The external review concluded that AMK is inside Kermut's family and that its two strongest ingredients are the two most
Kermut-like. I agree with that, and with its proposed reframing. This is what I think the separating idea has to be, and
how to establish it.

## The core problem, stated precisely

Kermut fixes the *functional form* of the kernel and learns a handful of scalars — the mixture weight π, a length scale,
a noise level — by Type II maximum likelihood. Anything that only changes **which features** go in, or **which scalars**
are tuned, stays inside that family, and a reviewer from that line of work will say so immediately. AMK changes features
(per-site instead of mean-pooled) and adaptation protocol (per-assay standardisation, per-fold λ). Both are real, neither
is a different family.

**So the requirement is: the learned object must be something Kermut's parameterisation cannot express.** Scalars and
feature choices do not qualify. Two things in the contrast table do.

## CORRECTION 2026-12-01: the side block is evolutionary, not structural

The contrast table above inherited a wrong description from our own repository. Read from
`kernel_full217.py::prepare_side`, the nine side features are

```python
side = cat( llr , msa_side(prob, stats, positions, wt, mut, [1., 4., 16., 64.]) )   # 1 + 8 dims
schema = "LLR,MSA8; no geometry/new information"
```

**One log-likelihood ratio plus eight MSA statistics from Henikoff profiles at four window scales. There is no geometry
anywhere in it** — the schema string the original code writes into every side file says so explicitly.

So AMK is not "a simpler version of Kermut's structure kernel". It is a different information source at a different
granularity:

| | Kermut | AMK |
|---|---|---|
| sequence side | ESM-2 **mean-pooled** (1280) | ESM-C **per-site** (10368) |
| second side | **ProteinMPNN inverse folding** (structural) + distance | **LLR + MSA profiles** (evolutionary) |
| identity terms | none | `1[wt]`, `1[mut]` |

**The separation from Kermut is therefore not "our structure kernel is lighter" but "we use evolutionary and per-site
information where they use pooled sequence and inverse-folding structure."** That is a real, checkable difference in
information source, and it is the kind of difference the field can learn from — which is what the submission bar asks.

It also means a description currently used in the repository, `data/README.md`'s "assay-adaptive mixed **structure**
kernel", is wrong and must be corrected before anything is submitted.

## The opening nobody has used: the kernel is not smooth

Kermut's kernel is a sum of smooth similarity functions of per-side features. AMK's is

```
k(x, y) = [ G(main) + G(side) + 1[wt_x = wt_y] + 1[mut_x = mut_y] ] / 4
```

The last two terms are **exact-match indicators**. They are not functions of any distance; they fire only on equality.
That makes the covariance matrix structured — effectively block-identity on repeated wild-type backgrounds and on
repeated mutation identities — and it means the kernel can express "this exact substitution carries the same effect
wherever it appears", which an additive smooth kernel over pooled features cannot represent at all.

**This is the one line in the contrast table with a genuine function-class consequence, and it has never been isolated.**
The review listed it as "Kermut does not have it, but I have not checked the GP literature on categorical/string kernels
and therefore cannot claim novelty". That is the right caution and it defines the work: **the ablation is what decides
whether this matters, and the literature check is what decides whether it is new.**

If dropping the indicators costs a lot, then AMK's kernel class differs from Kermut's in a measurable way, and the paper
has a mechanism. If dropping them costs nothing, AMK is a smooth composite kernel wearing a structural costume, and the
honest conclusion is that the per-site granularity is the only difference — still worth measuring, but a weaker claim.

## The separating idea, if the opening holds

The review's proposal — a structure-conditioned learned metric — is right, and the indicator terms make an important
part of it cheaper and more principled than it looked:

**Learn the *admissibility* of transfer, not just the distance.**

```
k_θ(x, y) = [ G(main; θ) + G(side; θ) + w_wt(θ)·1[wt_x = wt_y] + w_mut(θ)·1[mut_x = mut_y] ] / 4
```

with two additions that Kermut's form cannot express:

1. **Pair-conditioned gate on the identity terms.** `w_mut` becomes a function of the pair's structural environments and
   substitution class — `w_mut(x, y) = g_θ(t_x, t_y, a→b, a′→b′)`. This says: *the same substitution transfers between
   two sites only if their environments agree*. That is a genuinely pairwise object; Kermut's kernel is per-side.
2. **Learned metric inside the smooth blocks.** The low-rank transform the review proposed, on `main`, zero-initialised
   so the whole thing reduces exactly to AMK.

**The reduction ladder is then the contribution, and it is a methodological structure Kermut does not have:**

```
Kermut-form kernel  →  AMK (per-site features, static identity weights)
                    →  AMK-θ (learned metric + pair-conditioned identity gate)
```

Each step is measured, each step reduces exactly to the previous at zero initialisation, and the last step is a function
class the first cannot represent. That is a defensible story: **not "a new kernel", but "the relevance of one mutation to
another is learnable, and here is what it is conditioned on".**

## What I would not do

**Do not try to beat Kermut on its own terms.** The review's own table shows the performance-carrying parts of AMK are the
parts Kermut already has. Recombining them better is an engineering exercise, and the benchmark already has an entry at
0.700 built by automated search over exactly that space.

**Do not present the two mean arms as a contribution.** The review is right that `K-explicit-mean` almost certainly
carries a zero-shot prior, which is Kermut's device. It is an ablation, and its value is in the measurement — which mean
model wins, and on which assays — not in the mechanism.

## The four experiments, reordered by what they decide

The review listed four. Their order matters, because two of them can kill the project's framing and two of them refine it.

| # | experiment | decides | cost |
|---|---|---|---|
| 1 | ~~name the 9 side features~~ **DONE**: 1 LLR + 8 MSA statistics, no geometry | it turns out the block is evolutionary, which changes what separates us from Kermut | done |
| 2 | **identity-indicator ablation** (drop each, drop both) | whether the kernel class differs from Kermut's | closed-form refits, hours |
| 3 | **feature ablation**: mean-pooled ESM-2 / per-site ESM-C / both, same kernel | whether per-site granularity is worth anything | needs a pooled-feature cache, ~a day |
| 4 | **literature check**: equality-match kernels in KRR for proteins | whether the identity terms are new or standard | a reading pass, no compute |

**Run 1 first at any cost** — the structural block's 9 features are unnamed in every artifact, which is why the kernel
cannot currently be described in words in a paper. **Run 2 before committing to the metric work**, because the metric idea
is worth more if the kernel class already differs.

## What the paper can say afterwards, in the good case

> Kermut establishes composite-kernel GP regression with a prior mean for protein fitness. We hold that structure fixed
> and ask a different question: what makes two mutations similar enough to share an effect? We show that the answer is
> learnable, that it depends on the pair rather than on each mutation separately, and that the resulting kernel reduces
> exactly to a static composite kernel at zero — so the improvement is attributable to the learned relation rather than to
> extra capacity.

That is a claim about a function class, an ablation ladder that isolates it, and an exact reduction that makes the
attribution checkable. It is the strongest thing available here, and it is honest about starting from someone else's
framework.

## What the paper must not say

Anything of the form "we propose a novel structure-aware kernel for protein fitness prediction". On this evidence that is
false, and one reviewer who has read Groth et al. will end the discussion there.
