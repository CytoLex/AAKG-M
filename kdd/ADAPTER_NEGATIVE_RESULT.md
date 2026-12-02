# The structure-conditioned adapter fails at −0.0026, and the reason is that there is no structure

Two experiments ran in parallel across four shards each. One positive, one negative, both decisive.

## ① The panel baselines: granularity is the only surviving positive difference

215 assays, λ = 0.1, one aggregation across every cell:

| sequence block | mean arm | identity terms | score |
|---|---|---|---:|
| **per-site ESM-C** | **LLR** | **off** | **0.6540** |
| per-site ESM-C | constant | off | 0.6533 |
| per-site ESM-C | LLR | on (what ships) | 0.6411 |
| pooled ESM-2 | LLR | off | 0.6143 |
| pooled ESM-2 | LLR | on | 0.5989 |

| comparison | value |
|---|---:|
| per-site vs pooled | **+0.0397** |
| removing the identity terms | **+0.0130 / +0.0144** |
| LLR arm vs constant mean | +0.0007 |

This reproduces the eight-configuration sweep run earlier in the session (identity −0.0158, mean model +0.0006), on an
independent implementation, and adds the comparison that one lacked: **per-residue against sequence-pooled, +0.0397**.
The granularity effect is an order of magnitude larger than anything the identity terms or the mean model contribute.

## ② The adapter: negative in all four shards

| shard | adapter | nested baseline | difference |
|---|---:|---:|---:|
| 0 | 0.6382 | 0.6418 | −0.0036 |
| 55 | 0.6347 | 0.6385 | −0.0038 |
| 110 | 0.6792 | 0.6799 | −0.0007 |
| 165 | 0.6536 | 0.6558 | −0.0022 |
| **mean** | **0.6514** | **0.6540** | **−0.0026** |

*(The right-hand column is a cross-script comparison; see the correction below before using it.)*

### CORRECTED 2026-12-02: the adapter is inert, not harmful

The table above compares the adapter against a baseline taken from a different script. Running `amk_adapter.py` with
`epochs = 0` keeps the last update matrix at zero, so it reports **that script's own** untrained score — the true nested
baseline. On shard 0, same 55 assays, same code path:

| run | score |
|---|---:|
| `epochs = 0`, the nested baseline | **0.638043** |
| `epochs = 30`, the adapter | 0.638200 |
| the baseline quoted in the table above | 0.641800 |

**The adapter's net training effect is +0.000157.** The −0.0036 attributed to it on that shard is almost entirely a
+0.0038 disagreement between the two scripts' baselines, not an effect of the transform.

So the correct reading is not that the adapter learned something harmful, but that **thirty epochs of training move the
prediction by less than the difference between two implementations of the same baseline.** The design does not fail by
pointing the geometry the wrong way; it fails by being unable to move it at all.

That changes the diagnosis, and it is a better one to act on:

- A transform whose gradient steps produce a +0.0002 change is not expressing a mechanism that the data rejects. It is
  either barely being trained — a zero-initialised low-rank branch has to grow its own gradient, and thirty epochs on a
  Huber objective may not be enough for `B` to leave zero — or the inner task is not informative about the outer one.
- **The first of the three cheap attempts becomes the obvious one**: select on Spearman rather than Huber, and check
  whether `B` actually moves away from zero. If it never moves, the failure is optimisation, not mechanism, and the
  design is untested rather than refuted.

The +0.0038 baseline disagreement between the two scripts also needs resolving before either is quoted: the panel sweep
selected λ per shard and the adapter script may not use the same λ or the same identity setting.

### Why it fails, in the order the evidence supports

1. **There is no structural context to condition on.** This is the fatal one and it was hidden until the side block was
   identified. AMK's two blocks are ESM-C per-residue embeddings and LLR-plus-MSA evolutionary statistics. **Neither
   contains a structural feature.** A "structure-conditioned metric" cannot be built on a model that has no structure in
   it; that would require adding ProteinMPNN distributions or per-residue burial first, which is a different project, not
   a modification of the kernel.
2. **The inner objective is not the reported metric.** The adapter's inner tasks minimise Huber error on query labels;
   the outer evaluation is Spearman. This paper measures those two to diverge (metric dependence, §3.6; rank-warped
   targets worth +0.014 in a separate campaign), so an adaptor driven by the wrong objective is expected to learn an
   alignment that does not transfer.
3. **Site-isolated inner tasks remove the information the outer task has.** Splitting support and query by position makes
   the inner problem harder than the outer one in a way that is not aligned with the evaluation.
4. Rank, perturbation scale and epoch count were first guesses and were not tuned.

## What the proposal's premise now looks like

The review proposed learning a transform of the mutation representation conditioned on structure, inside the kernel, and
asked for a pairwise-conditioned identity weight as the escape from Kermut's family. The measurement supports the second
half and demolishes the first:

- **The escape is real in principle** — a pairwise-conditioned weight is an object Kermut's per-side kernel cannot
  express.
- **But we have no structural variable with which to condition it**, and the conditioning variable we do have
  (evolutionary context) produced a transform worth −0.0026.

So the honest statement is narrower than the proposal: **the adaptor would have to be *evolutionarily* conditioned, not
structurally, or structural features would have to be added first.**

## What stands as a method contribution right now

One sentence, and it is defensible:

> A kernel-ridge predictor over **per-residue** language-model embeddings and evolutionary profiles, which beats the
> sequence-pooled alternative by **+0.0397** inside an otherwise identical kernel, and whose two amino-acid identity terms
> cost **+0.013 to +0.014** and should be deleted.

That is an information-granularity contribution, not a new kernel. It is what ProteinGym's policy calls "a new use of
data/features", and unlike every adapter and distillation attempt in this session, it has a measured number behind it.

## Three cheap attempts before abandoning the adapter

All three are worth one run each because each targets a named cause rather than hoping for a better result:

1. **Select on Spearman, not Huber.** If the −0.0026 is objective misalignment, this is the fix, and it is a few lines.
   Given this paper's own metric-dependence finding, it is the most likely single cause.
2. **Drop the site isolation** in the inner tasks — random or mutation-identity splits instead of position splits.
3. **Add real structural featurisation** (per-residue burial, inverse-folding context) before conditioning on structure
   again. This is the only way "structure-conditioned" becomes true, and it is a separate project.

**My recommendation**: run 1 and 2 (both cheap, both diagnose rather than gamble), and treat 3 as a decision for whoever
owns the next stage. If 1 and 2 both leave the adapter negative, the design is dead and the granularity result is the
contribution.
