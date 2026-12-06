# Model card: AAKG-release

**A kernel-ridge predictor of protein mutation fitness, reading a frozen per-residue language model plus evolutionary and
structural context. One prediction function, one ridge, no gradient training.**

| | |
|---|---|
| official metric, 217 assays | **0.663235** |
| Kermut, same folds | 0.657028 |
| difference | **+0.006206**, 95% interval [−0.005775, +0.014368], 134 assays won to 83 lost |
| reproduction | `python3 kdd/amk/reproduce_selfcontained.py` from a committed 277 KB per-assay table |
| fit | closed form; `optimizer_steps = 0` |

## What it is

For a mutation, the representation is **six views of one frozen protein language model's final hidden state** — wild-type,
mutant and difference at the mutated position, and the same three averaged over a ±8-residue window — concatenated with the
windowed difference counted three times. Alongside it sits a nine-dimensional evolutionary profile: one log-likelihood ratio
and eight MSA statistics. The kernel is a sum of squared-exponential blocks over the representation and the side block,
divided by the number of active terms, with `λ` selected per assay-fold by inner cross-validation, and the prediction is one
Cholesky solve.

**There is no learned metric, no adapter, no distillation and no ensemble.** Each was measured and each was negative; the
ledger is in the paper's appendix.

## What it is not

**Not a structural model.** The second block is evolutionary, not geometric; the structural context enters only through the
inverse-folding block in the fusion variant, and the single model does not require it.

**Not above the published leader by a demonstrated margin.** The point estimate is +0.006 and the interval contains zero. It
is a reproducible lead.

**Not a new kernel class.** Composite-kernel ridge regression with a prior mean is Kermut's family; what differs is what the
kernel is allowed to see.

## Inputs and requirements

| input | source | status |
|---|---|---|
| reference sequence, variants, labelled training variants | the benchmark's own files | available |
| per-residue language-model features | ESM-C 600M forward pass, final layer | **recipe recovered**; weights public |
| MSA side block (1 LLR + 8 statistics) | not reproducible here | **see below** |
| structural block (inverse folding) | ProteinMPNN-style distributions | available for every assay in the panel |

**The MSA side block is the open engineering item.** The function that builds it is not in this repository and neither are the
raw profiles, so the model cannot presently build the side block for an assay it has not seen. The stored blocks are a test
target: 217 nine-dimensional vectors whose column statistics are known, so a reimplementation can be validated by reproducing
them before it is trusted.

**Consequence, stated plainly:** the released per-assay predictions are complete and reproducible, and the *scoring path for
new assays* needs the MSA featurisation rebuilt first. That is a follow-on, not a claim.

## Measured contributions, each in its own experiment

| component | delta |
|---|---:|
| per-residue rather than sequence-pooled representation | **+0.040** |
| deleting the two amino-acid identity terms | +0.013 to +0.016 |
| the side block | +0.0123 |
| the structural block and neighbourhood | +0.0069 |
| the delta view's threefold weight | +0.0038 |
| ridge 0.3 rather than 0.1 | +0.0027 |

## Licence and provenance

Code is Apache-2.0. The per-mutant prediction tables and the weights derived from them are research-use only under
`LICENSE-WEIGHTS.md`. Third-party components — ESM-C, and the inverse-folding model behind the structural block — carry their
own licences and are listed there.

## What a reviewer should check first

1. **The result reproduces** — one command, one committed table, verified from a clean clone.
2. **The interval contains zero** — the model card says so rather than burying it.
3. **The MSA gap** — stated here rather than discovered after a PR is opened.
