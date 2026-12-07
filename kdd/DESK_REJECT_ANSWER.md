# Against "application of existing AI tools without significant methodological innovation or generalisability"

The concern is correct and the current draft is vulnerable to exactly that clause. The sentence in the introduction that says
**"the method itself is a two-equation construction that reproduces the published baseline"** is, read by a screening
reviewer, an admission under the clause.

The fix is not to claim more about the predictor. **It is to make the paper's actual contribution the instrument, and to
convert its central claim from an assertion into a test.**

## Why the clause bites, specifically

| the clause asks for | what the draft currently offers |
|---|---|
| methodological innovation | a composite kernel in Kermut's family, over a frozen language model |
| generalisability | one domain (protein fitness), one benchmark family |
| not an application of existing tools | ESM-C, and a kernel that already exists |

**Nothing in that row is wrong, and that is the problem.** The draft's real assets are not in those rows, so a screening
reviewer never sees them.

## The three assets it does have, and where they belong

**① A per-assay oracle bound on what any weighting of a fixed expert pool can capture.** It is measured, the intervals do not
overlap the expert lever, and it replicates on the indel benchmark. **This is an instrument**: it answers "can ensembling pay
here" *before* anything is built. Nothing in the protein-fitness literature does this, and it transfers to any multi-expert
predictor.

**② An estimability claim with a mechanism**: at a few hundred to a few thousand labels per fold there is signal to make a
**discrete** choice and none to estimate a **continuous** quantity. Eleven measured mechanisms are consistent with it, and the
pattern is monotone in how many parameters each one estimates.

**③ A control that changes how components should be evaluated**: a component that gains **+0.0071** when forced on returns
**−0.0006** when offered to the per-assay selection. Measured three times in this project. **Forced-on ablation overstates what
a component contributes under model selection** — that is a statement about methodology, not about proteins.

## What to do, in order of what it buys

### ① Test the estimability law instead of stating it — the single highest-value change

**Right now ② is a sentence.** It should be a measurement: **does the harm from a continuous-estimation mechanism grow as the
fold gets smaller?**

- For each assay, take labels-per-fold (already known) and the per-assay score of a continuous-estimation mechanism, and
  regress the harm on fold size.
- **If harm increases as folds shrink, the law is demonstrated and it is general**: it predicts which mechanisms a supervised
  task can support *from its sample size alone*.
- **If harm is flat, the explanation in the paper is wrong and should be replaced** — which is also worth knowing before
  submission.

**This is one experiment, and the infrastructure exists.** The per-assay pipeline is in place; only the per-assay results for
one failing mechanism need to be produced. **Note that the per-assay results for the eleven mechanisms are not in the
repository** — only their aggregate effects are — so this cannot be answered from what is on disk today.

**Why it matters for the clause**: it converts "we tried eleven things and they failed" into **"we identified the variable that
predicts whether a mechanism can work, and tested it."** That is methodological innovation with generalisability, and it is the
strongest possible answer to a screening review.

### ② Formalise the oracle bound

The paper currently estimates the bound empirically. **A five-line proposition** — under a fixed expert pool and Spearman
correlation, the best achievable score by any per-assay reweighting is the per-assay oracle, and its expectation over assays is
estimable with a paired bootstrap — **turns an empirical observation into a method with a name.** Cheap, and it changes which
section a reviewer reads the paper as.

### ③ Reframe the stack so the instrument leads

Currently: a predictor at parity, plus negative results. **Should be: an instrument for deciding whether a fusion can pay,
demonstrated on protein fitness, whose prescriptions produce a predictor at parity with the best published single model.**

That ordering is not spin; it is a more accurate description of what was built. **The predictor is an application of the
instrument's own prescription, which is precisely the relationship the clause is asking for** — the tool is used to demonstrate
a method, not the method used to apply a tool.

### ④ Say what the paper is not, in one place

A reviewer screening by clause needs one sentence that pre-empts it: **"This is a measurement of what a per-assay supervised
task can support, with an instrument that transfers; the predictor is the demonstration, not the contribution."** The draft
says something close in the discussion but it is scattered and late.

## What not to do

**Do not add a mechanism to look innovative.** Eleven have been measured and all are neutral or negative. **Adding a twelfth,
or claiming novelty for the kernel, is the one move that would turn a vulnerable-but-honest paper into a dishonest one** — and
reviewers who know Kermut would catch it immediately.

**Do not claim the +0.006 as an improvement.** The interval contains zero. **The paper's defence against the clause is rigour,
and a single overclaim forfeits it.**

## The honest position on the risk

**The clause may still bite**, and the paper's best defence is that its negative results are exhaustive rather than
illustrative: eleven mechanisms, three learned components up to ten million parameters, a backbone ten times larger, all
measured on one panel under one protocol. **"We applied ESM-C" is not what this paper says; "we found out what this task can
support, and here is the instrument that tells you for your task" is.**

**② is what makes that sentence true rather than aspirational, and it is one experiment.**
