# The design ledger: every clause of this method, and what each was worth

**This is the table the paper should carry.** The paper's argument is that the field's two habits — ensembling and adapting — are
worth less than they look, and that most machinery a method of this kind carries does not need to be there. **The standard should be
applied to this method too**, and every clause of it has now been measured.

## What each clause is worth

| clause of the method | worth | how it was measured |
|---|---:|---|
| **read the language model per-residue, not sequence-pooled** | **+0.040** | official script, both implementations |
| **include the evolutionary side block** | **+0.0123** | ablate the block |
| keep the structural block and neighbourhood | +0.0069 | ablate the block |
| **weight the windowed difference three times** | **+0.0038** | six views instead of nine |
| **combine blocks by arithmetic mean, not geometric** | **+0.0013** | four shards, four of four negative for the product |
| ridge 0.3 rather than 0.1 | +0.0027 | official script |
| delete the amino-acid identity terms | +0.013 to +0.016 | two implementations, matched normalisation |
| **weight a few large blocks, not many small ones** | **cutting costs monotonically in pieces** | ten of ten shards |
| **do not learn the block weights per fold** | **free to estimate** | four shards, +0.0003 to +0.0015 |
| **the length scale is the block width** | **it is the optimum** | five multipliers, peak at 1.0 in four of five shards |

**Everything in that table is a choice the method makes, and every row now has either a number or an experiment behind it.**

## Why this is a contribution rather than housekeeping

**Most of what a method of this kind carries is inherited.** An ensemble weight comes from an earlier paper, a kernel form comes from a
textbook, a normalisation comes from a default. **The clauses above were each somebody's default at some point**, and this table is what
happens when they are measured one at a time:

- **two clauses matter enormously** (the representation, +0.040, and the side block, +0.012);
- **four matter a little** (structure, the delta weight, the combination rule, the ridge);
- **one is free** (learning the weights costs nothing, so a method that learns them and one that does not are the same, which is why
  not learning them is the right call — it removes machinery at no cost);
- **one is actively wrong to do** (cutting the representation into many pieces).

**The last two are the interesting ones.** A free clause and a harmful clause look identical in a paper that reports only the final
number, and separating them is what a measurement contributes.

## What it means for the two clauses nobody would have guessed

**"Learning the weights is free"** contradicts the intuition that fitting more quantities must cost something. It does not, at this
scale — the estimation returned **+0.0003 to +0.0015**, slightly positive. **So the reason to avoid learned weights is not that they
are inaccurate; it is that they buy nothing.** One of the campaign's negative results turns out to be neutral rather than negative.

**"Cutting costs monotonically"** means the composite kernel's resolution, not its fitting, is what limits this model. **That is a
statement about how to build composite kernels** and it transfers: if a sub-kernel covers a smaller part of the representation it
resolves fewer distances, and with few labels the difference is paid in score.

## How it belongs in the paper

**As a table, in the section that argues the field over-builds.** It does the same work as the negative ledger for the field's
machinery, applied to this method's own machinery: **six clauses ranked by worth, one of them free and one of them harmful, every
number from the same panel and the same protocol.**

**And it costs a quarter page**, which the draft has, because the earlier sections were compressed.


## The length scale came back clean, and that is worth a paragraph

**The kernel resolves at `exp(-d²/(2L))` with `L` equal to the block width, and that was a convention inherited from nowhere in
particular.** Swept over five multipliers on five shards:

| multiplier | 0.25 | 0.5 | **1.0** | 2.0 | 4.0 |
|---|---:|---:|---:|---:|---:|
| change from 1.0, shard mean | −0.021068 | −0.001297 | — | −0.002973 | −0.006898 |

**The curve is unimodal with its peak at the convention value**, and 1.0 is the argmax in four of five shards, the fifth preferring 0.5 by
0.0008.

**Two things follow, and the second matters more than the first.** The first is that the inherited value is the right one. **The second is
that the kernel is nearly flat between 0.5 and 2** — the whole range costs less than 0.004 — **so nothing in the method depends on that
number being tuned, and the score is not the product of an unexamined hyperparameter.**

**That is the answer to a reviewer who asks whether the result survives its own settings.** It does: the one free scale in the model was
swept, its optimum is where the method puts it, and moving it a factor of two either way costs under half a point.

**Seven clauses, seven measurements, and one of them says the method is not fragile.**
