# The head-to-head does not support the strong claim, and I have to correct a single-shard reading

**Four shards, same payload, same folds, local output so nothing is lost to the quota. Three arms: the base, the matched MLP, the factored term.**

| shard | `K_0` | matching MLP | factored | MLP − `K_0` | factored − `K_0` | **factored − MLP** |
|---|---:|---:|---:|---:|---:|---:|
| kk-0 | 0.613761 | 0.618636 | 0.617353 | +0.004875 | +0.003592 | **−0.001283** |
| kk-60 | 0.701649 | 0.704596 | 0.705068 | +0.002947 | +0.003419 | +0.000472 |
| kk-120 | 0.669529 | 0.668590 | 0.670928 | −0.000939 | +0.001399 | +0.002338 |
| kk-180 | 0.637325 | 0.637528 | 0.639801 | +0.000203 | +0.002476 | +0.002273 |
| **mean** | | | | **+0.001771, 3 / 4** | **+0.002721, 4 / 4** | **+0.000950, 3 / 4** |

## What I said before, and what the four shards say

**On one shard the MLP was −0.000939 and I reported that it "does not reach the base". Four shards later it is +0.001771 and positive on three of four.** The
single-shard reading was mine to make and it was wrong: **the MLP does help, and on the first shard it helps more than the factored term does.**

## What survives, and it is smaller

**① The factored term is the only arm positive on every shard** — +0.002721, 4 of 4. **That consistency is real and it is the strongest thing in the table.**

**② The margin over the matched MLP is +0.000950 and it is not consistent**: 3 of 4, and the shard where it loses, it loses by more (+0.001283) than it wins by
on two of the three where it wins. **Against shard-to-shard variation of 0.0036, this is not a demonstrated advantage.**

**③ So "the factorisation matters" is not established by this.** What is established is that **the factored term is reliably above the base while a comparably
resourced general learner is above it only sometimes.** That is a difference in reliability, not in ceiling.

## What should change in the paper

**Nothing that is already stated, because the paper never claimed the factored term beats a matching MLP** — and it should not start. **What must not be
written, now that it would be false, is the sentence I was about to add: that the factorisation is what makes the gain possible.**

**The defensible sentence is the narrower one**: on every shard measured, the factored substitution term improves the base, while an ordinary linear projection
never does and a matched MLP does on three of four — **so the factored form is the only learned arm whose gain has not yet failed to reproduce.**

## What would settle it

**The paired interval on `factored − MLP`.** Four shards give a mean of +0.00095 with a spread that includes −0.0013; **that interval almost certainly contains
zero, and computing it would say so.** Two more shards would not change that. **What would is a different MLP — more epochs, a better-conditioned training
schedule, or the same within-site supervision it benefits from — because the fair comparison has to be against a control that is at its own best.**
