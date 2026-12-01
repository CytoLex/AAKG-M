# What to do next, given the corrected picture

The status changed materially in the last two rounds, and the change points at one experiment rather than at a programme
of work.

## What the correction changed

`prepare_side` builds AMK's side block as **one LLR plus eight MSA statistics**, and its own schema string says
`"LLR,MSA8; no geometry/new information"`. So:

| | Kermut | AMK |
|---|---|---|
| sequence block | ESM-2 **mean-pooled over the mutant sequence**, 1280 dims | ESM-C **per-site**, 10368 dims |
| second block | **ProteinMPNN inverse folding** (structural) + spatial distance | **LLR + MSA profiles** (evolutionary) |
| identity terms | none | `1[wt]`, `1[mut]` |
| fitting | GP, hyperparameters by Type II marginal likelihood | KRR, Cholesky, per-assay standardisation, per-fold λ |

**AMK contains no structural featurisation at all.** The repository's description of it as an "assay-adaptive mixed
structure kernel" is wrong and has to be fixed before anything is submitted.

That also means the differentiation is not "our structure kernel is lighter than Kermut's". It has to be found among
three things: per-site granularity, the evolutionary second block, or the identity indicators.

## The uncomfortable fact the numbers already contain

| pair | members' scores | joint |
|---|---|---:|
| Kermut + AMK | 0.66254, 0.66203 | **0.68797** (+0.0254) |
| AMK + D | 0.66203, 0.65621 | **0.66454** (+0.0025) |

D is our structural kernel. So **"different information source" is not what produces complementarity** — AMK (evolutionary)
plus D (structural) are as different in source as two things get, and they gain almost nothing together. The pair that
gains ten times more is Kermut + AMK.

The two pairs differ in something else: Kermut's sequence block is **pooled over the mutant sequence**, AMK's is
**per-site**. Granularity, not source, is the surviving hypothesis.

## The one experiment that decides the next six weeks

**Running now**: same kernel, same side block, same identity indicators, same standardisation, same ridge, same folds;
vary only the sequence block between **per-site ESM-C**, **mean-pooled ESM-2**, and **both**. Forty assays first, then the
panel.

The result forks the plan three ways.

**If per-site clearly beats pooled.** Granularity is the contribution, and it is a clean one: *residue-level resolution
carries information that sequence-level pooling destroys*. Then the learned metric should be built on the per-site block,
because that is where the information is, and the separation from Kermut writes itself. This is the best outcome and the
one to hope for.

**If pooled matches or beats per-site.** AMK's headline feature adds nothing over what Kermut already had, and the
differentiation has to come from the identity indicators or the adaptation protocol. Then the indicator ablation becomes
the gate, and if that is also empty, **the honest conclusion is that AMK is a re-parameterisation of Kermut and cannot
carry a method claim** — which is worth knowing before six weeks are spent on it.

**If both beats either.** The two blocks are complementary and the contribution is their **composition** — with the twist
that Kermut has only one of them. A single kernel holding both a pooled and a per-site sequence block would then be the
natural submission, and the story is "we add the resolution Kermut lacks", which is concrete, checkable and cheap.

## What I would not do

**Do not build the structure-conditioned metric adapter yet.** It is the interesting idea, and it is downstream: its
design depends on which of the three answers holds. On per-site, the adapter learns site-level similarity; on composition,
it learns how to condition the mixture; if the features are not the difference, the adapter is decorating a
re-parameterisation.

**Do not chase 0.700.** The evidence says the performance-carrying parts are the parts Kermut has. The benchmark's best
entry was built by automated search over exactly this space.

**Do not leave the description wrong.** `data/README.md` says "structure kernel" for something with no structure in it.
That is a one-line fix and it is the kind of error a reviewer catches in the first pass.

## The sequence, concretely

| step | what | decided by |
|---|---|---|
| 1 | feature ablation, 40 assays → then the panel | which of the three stories holds |
| 2 | identity-indicator ablation | whether the kernel class differs from Kermut's at all |
| 3 | literature check on equality-match kernels in KRR | whether the identity terms are new |
| 4 | **only then**: the adapter, designed for whichever block carries the signal | steps 1–2 |

Steps 1–3 are closed-form refits on cached features. They cost compute hours, not research weeks. Step 4 is where the
proposal's method work belongs, and it should not start until step 1 has answered.

## The thing I would say to the reviewer of this plan

The temptation is to keep the exciting idea — a learnable metric of mutation similarity — and defend it. The evidence
says the dull question comes first: **does our feature set actually see anything Kermut's does not?** If it does, the
exciting idea has a foundation. If it does not, the exciting idea is a new parameterisation of the same information, and
that is exactly the criticism already levelled at the current method.

Answer the dull question first. It is running.
