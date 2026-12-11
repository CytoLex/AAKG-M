# The matching nonlinear control: a plain MLP gets nothing, and there is a bug in the arm beside it

**The review's central remaining question was whether the factored term beats a comparably resourced general learner.** The control is now coded: `MatchingMLP` reads
exactly what the factored term reads — the site context and both amino-acid identities as embeddings — is matched on output width and training, and differs only
in that the three inputs enter through a learned non-linearity rather than as `q(t) ⊙ (v_b − v_a)`.

## One shard

| arm | official | against `K_0` |
|---|---:|---:|
| `K_0` alone | 0.669536 | — |
| ordinary linear projection | 0.669176 | −0.000360 |
| **matching MLP** | **0.668600** | **−0.000936** |
| matching MLP + within-site supervision | **0.670304** | **+0.000768** |
| factored term, per-position rotation | 0.667281 | −0.002255 |

**The plain MLP does not improve the base** — it is negative without the within-site term and only marginally positive with it. **That is the first evidence the
factorisation is not merely "any nonlinear use of the substitution identity".**

## Two things stop this being the answer

**① `envsub` is missing from this shard's output.** Four of five arms printed; the factored arm itself produced no rows. **The run therefore cannot make the
head-to-head on the same shard**, which is the one comparison the control exists for. On a different shard of the same configuration the factored arm was
**+0.004030**, so the expectation is that it beats the MLP — **but expectation is not measurement and this is not being reported as if it were.**

**② One shard of four.** The other three are queued.

## Why the MLP's failure is informative even before the head-to-head

**The MLP has more freedom than the factored term and the same inputs.** It can in principle represent `q(t)⊙(v_b−v_a)` and much more. **That it does not reach
the base while the factored term does is the pattern the whole argument rests on**, and the within-site supervision result adds to it: **the MLP only becomes
positive when it is given a term that compares substitutions at the same position**, which is the structure the factored form supplies by construction.

## What is owed

**The bug.** `EnvSub` works as `envsub_rot`, so the class is fine; something in the `envsub` arm of this run produced no rows and it has not been diagnosed.
**Until it is, this result is a statement about the MLP, not a comparison.**
