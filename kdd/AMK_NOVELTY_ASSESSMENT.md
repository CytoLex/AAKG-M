# Is the AMK design our own methodological innovation?

**Reissued 2026-12-01 after the side-block provenance was recovered.** The first version of this document compared AMK
against Kermut on the assumption that its second kernel block was structural. It is not: the side block is one
log-likelihood ratio plus eight MSA statistics, and `prepare_side`'s own schema string says so explicitly —

```python
side = cat(llr, msa_side(prob, stats, positions, wt, mut, [1, 4, 16, 64]))   # 1 + 8
schema = "LLR,MSA8; no geometry/new information"
```

**There is no structure and no geometry anywhere in AMK.** `data/README.md` called it an "assay-adaptive mixed structure
kernel" and the repository called it "our structural expert"; both were wrong and are now corrected.

## The comparison, done properly

| | Kermut | AMK | same? |
|---|---|---|---|
| framework | composite-kernel GP with a prior mean | composite-kernel KRR with a prior mean | **same family** |
| first block | ESM-2 **mean-pooled over the sequence**, 1280 dims | ESM-C **per-site**, 10,368 dims | same kernel form, **different granularity** |
| second block | **ProteinMPNN inverse-folding distributions** (structure), Hellinger distance, plus probability similarity and spatial distance | **1 LLR + 8 MSA statistics** (evolution), squared-exponential | **different information source entirely** |
| identity terms | absent | `1[wt equal]`, `1[mut equal]` | a design element Kermut lacks |
| adaptation | hyperparameters by marginal likelihood | per-assay standardisation + per-fold λ by inner CV | different mechanism |
| uncertainty | GP posterior | none | ours is weaker |

So the earlier conclusion — "AMK is a simplified version of Kermut's structure kernel" — was **wrong**. AMK uses
**evolutionary and per-site** information where Kermut uses **inverse-folding structure and pooled sequence**
information. That is a genuine difference in what the model can see, not a simplification.

## What can be claimed, and what is still missing

**Claimable on the information axis.** Per-site ESM-C features versus sequence-pooled ESM-2, and a LLR-plus-MSA block
versus a structural block. This is exactly what ProteinGym's policy lists as acceptable — "a new use of data/features".
It requires the feature ablation in the worklist (pooled versus per-site, with and without the side block) but the claim
is now well-founded rather than speculative.

**Not claimable.** That the *kernel machinery* is new. The composite-kernel-plus-prior-mean construction is Kermut's, and
the identity indicators are the standard categorical matching kernel, which predates this work in protein sequence
kernels. I should not have called that "unverified"; it is settled, and it is not novel.

**Where the real contribution has to sit.** The proposal's third tier: make the identity terms **pairwise and
conditional**,

```
w_mut(x, y) = g_θ(t_x, t_y, a→b)
```

"whether the same substitution can transfer between two sites depends on whether their environments agree" is a
**pairwise** object. Kermut's kernel is built from per-side quantities, so it cannot express a pairwise-conditioned
weight. That is the escape from the family, and it is also where the closed-form fit makes iteration cheap.

## The claim I withdraw

The previous version said "the two elements most responsible for AMK's performance are the two most likely to be
recognised as Kermut's". **There is no ablation behind that sentence.** What is supported is that those elements resemble
existing work; their contribution share is unmeasured.

## What settles the rest

| experiment | settles | cost |
|---|---|---|
| identity-term ablation (drop `1[wt]`, drop `1[mut]`, drop both) | whether the kernel class actually differs from Kermut's | closed-form refits, hours |
| feature ablation (mean-pooled versus per-site, ±side block) | what the per-site granularity and the evolutionary block are worth | needs pooled feature cache, about a day |
| literature check on exact-match kernels in KRR | now settled: standard categorical kernel | reading |
| pairwise gated identity terms vs static | whether the third tier escapes the family | the method work |
