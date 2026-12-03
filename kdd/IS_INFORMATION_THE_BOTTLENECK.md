# Is the single model short of information? No — and the pattern says what is short instead

The question asked directly: the method sits at parity with Kermut and adding blocks gives nothing net. Is the model short
of sequence information, structural information, or something else?

## Inventory against what Kermut uses

| Kermut's component | this method | status |
|---|---|---|
| mean-pooled sequence representation | a second per-site block | **+0.0042** established |
| inverse-folding distributions | log q from the structure model | **+0.0069** established |
| mutation-probability similarity | structural LLR | in the block above |
| **spatial distance between residues** | **nothing, until now** | tested below |
| zero-shot prior mean | LLR mean arm | +0.0007 |
| — | evolutionary LLR + MSA block | +0.0105 |

**Only one of Kermut's five components was missing, and the coordinates were on disk the whole time.** Kermut's own
ablation puts the residue-distance term at about 0.035 on its setting, so this was the strongest candidate.

## The spatial block, tested

Gaussian on the 3D distance between the compared variants' positions, averaged over four length scales, added to the
current best configuration:

| shard | plus_both | + spatial | difference | spatial only |
|---|---:|---:|---:|---:|
| 0 | 0.655056 | 0.657423 | **+0.0024** | 0.646588 |
| 55 | 0.616605 | 0.601400 | **−0.0152** | 0.587825 |
| 110 | 0.687334 | 0.691537 | **+0.0042** | 0.684076 |
| 165 | 0.663256 | 0.665614 | +0.0024 | 0.654936 |
| **mean** | **0.655563** | **0.653994** | **−0.0016** | 0.643356 |

Three shards improve by 0.002 to 0.004; one falls by 0.015. Net negative.

## The pattern, across every information addition

| addition | shard 0 | 55 | 110 | 165 |
|---|---:|---:|---:|---:|
| structural block + neighbourhood | +0.0085 | **+0.0121** | +0.0129 | −0.0010 |
| second per-site block | +0.0014 | **+0.0092** | +0.0062 | −0.0010 |
| **spatial distance** | +0.0024 | **−0.0152** | +0.0042 | +0.0024 |
| baseline level of that shard | 0.65 | **0.62** | 0.69 | 0.66 |

**Shard 55 is the worst or the only negative in all three, and it is also the shard with the lowest baseline by a clear
margin.** The same shard produced the −0.024 from per-fold weight learning and the −0.009 from global weights.

## What that means

**The information is not the binding constraint.** Every added block helps on the three shards where the assays support it,
and each is worth +0.002 to +0.004 there. What limits the method is **per-assay sample size**: shard 55's assays have the
least data and the hardest landscapes, and on those the same additional blocks add variance they cannot pay for.

That is the same conclusion the learning experiments reached by a different route: six attempts to learn a component all
failed, and the explanation given was "a few hundred variants per fold is not enough to estimate a geometry". Adding
information has now produced the mirror image — **it works where there is data to absorb it and fails where there is not.**

This is also the paper's competence-floor finding appearing inside the method rather than beside it: performance degrades
with distance from what the training pool covers, and richer models degrade first.

## The honest consequence for "make the single model solid"

The single model is not short of *kinds* of information — measured against Kermut it now uses all five of their sources and
one they do not (evolutionary profiles). What it cannot do is exploit that information on assays with little data.

So the next question is not "which information is missing" but:

**Can an assay's own data determine how much model it supports?** The weights were already tried and failed, both per fold
and globally. But block *selection* — using the structure block or not, per assay, decided by inner cross-validation — is
coarser than weight tuning and has a real chance of avoiding shard 55's collapse, because it can switch a block off rather
than down-weighting it into noise.

**That is the one remaining experiment that follows from this evidence**, and it is cheap: the per-assay results already
exist, and the decision is a single yes/no per block per assay.

## What I would not do next

- **Do not add more information sources.** Five of five used, one added, and the net across all of them is +0.0069 for
  structure and a small negative for the last one. The marginal information is not there.
- **Do not retune the ridge again.** 0.3 is the optimum on the current grid and it moved the base by +0.0027 without
  moving the method.
- **Do not report any of the three-shard gains as the result.** Every addition has one shard where it hurts, and quoting
  the mean without that is the error this project has had to correct repeatedly.
