# Research-line convergence, pass 1 — what changed and what is next

Done in response to the review, in the review's own priority order. **P0 is complete; P1 and P2 are not started and P1 needs the
cluster.**

## P0 — one credible main result, and the statistics that support it

**The four versions are now in one table where the main result is reported**, not scattered across the ablation, the reproducibility
section and a discussion:

| version | score | against Kermut |
|---|---:|---:|
| **reported: 3 seeds averaged, top-five configurations averaged** | **0.663235** | **+0.006206** |
| top-five averaging, best single seed | 0.664786 | +0.007758 |
| **one configuration, no averaging** | **0.655548** | **−0.001480** |
| **independently rebuildable** | **0.654535** | **−0.002493** |

**And the three qualifications are stated beside it**: that 0.663235 is the **mean of three run scores, not the score of a
seed-averaged prediction** — the arithmetic mean of 0.664786, 0.663097 and 0.661821 is that figure to six decimals, and the two
operations are not the same; that the top-five averaging carries **0.007687** against a total lead of **0.006206**, so the averaging is
where the lead comes from; and that the rebuildable artefact is **below** Kermut.

**"Not an ensemble" is gone.** The averaging is named as **model averaging** — several fitted read-outs contribute to one prediction —
with the note that it is hyperparameter marginalisation and an ensemble at the same time, and both descriptions are true.

**"No training" is corrected throughout.** The method now says *closed-form supervised adaptation on frozen representations* and
states that the read-out and the mean function are estimated from labels. The claim that survived is the narrow true one: no gradient
fitting of a representation or a kernel metric.

**Four statistical statements fixed.** *Parity* is no longer claimed from an interval containing zero. The sign test is no longer
offered as evidence about the macro-average, with the reason given: **217 assays cover 186 UniProt entries**, so a win-rate test treats
correlated units as independent. The **538-assay power figure** is labelled an equally-weighted approximation that does not map onto the
hierarchical aggregation. The claim that the interval width is heterogeneity rather than estimation noise is **withdrawn**, because it
compared a panel-level seed spread with a per-assay standard deviation.

**Two missing core references added**: ESM-C and the inverse-folding model behind the structural block. Neither was cited, and both are
the method's backbone.

**The layout problems are fixed.** Three tables ran off the page by up to **443 points** — every column was natural width so prose could
not wrap, widths were sized against the page rather than the column in a two-column paper, and the float environment disagreed with the
unit. Worst overflow is now **17 points** and the build is **9 pages total, 7 body**, exactly at the limit.

## What is not done, and it is the part the review called most valuable

**P1, the label-budget × adaptation-freedom experiment, has not been run.** The design is specified and the encoder is written
(`kdd/amk/bilevel_train.py`), **but the Inspire session expired** — `oauth: expired, refresh 0s`, account backups legacy.

**Per the operating rule now in force**: the main account is **tkz** and access to its develop notebook is through **`ssh qz`**, verified
this session — fresh connection, no multiplexing, strict host key checking, `hostname && id -un` returned
`develop--e0a272623fa5-5mzzkcaqz6` and `root` with **exit code 0**. **Notebook status and job management go through the CLI with an
explicit `--account tkz`**, and no separate notebook SSH is opened.

**So the blocker is an authentication step, not a design step.** Once `inspire login --account tkz` completes, the bilevel training and
the label-budget sweep can be submitted as specified, and the paper can acquire the mechanism figure the review asked for.

## The three contributions the paper should converge on

**Not yet restructured into them**, and this is the next text-side job:

1. **A rebuildable fixed-representation supervised baseline**, with the contribution of representation granularity, evolutionary and
   structural information quantified — the 12-clause ledger already is this.
2. **A controlled intervention on label budget and adaptation freedom** identifying when adaptation pays — **the experiment that is
   blocked**.
3. **A verification that the law changes candidate ordering**, which is what the shortlist analysis becomes once (2) exists.

**Contribution 1 is written. Contribution 2 is designed and blocked. Contribution 3 depends on 2.**
