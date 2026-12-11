# At equal supervision the factored term has no advantage, and the real finding is what supervision is worth

**The comparison that decides the method question is not factored-versus-MLP. It is factored-versus-MLP when both are given the same supervision**, because the
factored form supplies a within-site comparison for free while a plain MLP does not. Pairing the factored arm's default against the MLP's default compares a
structure against a structure-plus-nothing.

| shard | `K_0` | factored | factored + within-site | MLP | **MLP + within-site** |
|---|---:|---:|---:|---:|---:|
| kk-0 | 0.613761 | 0.617353 | 0.618028 | 0.618636 | **0.620540** |
| kk-60 | 0.701649 | 0.705068 | 0.705527 | 0.704596 | **0.706093** |
| kk-120 | 0.669529 | 0.670928 | **0.670937** | 0.668590 | 0.670288 |
| kk-180 | 0.637325 | 0.639801 | **0.640562** | 0.637528 | 0.640362 |
| **mean vs `K_0`** | | **+0.002721, 4/4** | **+0.003197, 4/4** | **+0.001771, 3/4** | **+0.003755, 4/4** |

| comparison | mean | shards favouring the MLP |
|---|---:|---:|
| MLP − factored, **no supervision** | −0.000950 | 1 / 4 |
| **MLP − factored, same within-site supervision** | **+0.000557** | **2 / 4** |

## What this means, and it costs the method its claim

**The factored term's apparent advantage over the MLP exists only while the MLP is denied the within-site comparison.** Give both arms that term and the
MLP is slightly ahead. **So the thing that pays is not the factorisation — it is the within-site supervision, which the factored form happens to supply for
free and which a plain MLP can be given for the price of one extra loss term.**

**That is a real result about this problem, and it is not the result the method needs.** "Our structure gives you a within-site comparison for free" is a
convenience, not a contribution.

## And it explains the whole pattern

**The factored term was positive on every shard against the base, and that is still true** (+0.002721, 4 of 4). **But so is the MLP once supervised**
(+0.003755, 4 of 4, and higher). **The consistency I credited to the factorisation was the supervision's.**

**It also explains the rotation result**: destroying the cross-position frame costs the factored arm 0.0070, which is consistent with its gain depending on
cross-position geometry — **but the MLP with within-site supervision does not need a cross-position frame to beat it, so the geometry is not what the gain was.**

## What the paper can still say, and it is much less

**The base-relative result stands and is unchanged**: a factored substitution term improves the fixed kernel by about three thousandths on every shard
measured, with an interval that excludes zero over 182 assays. **What cannot be said is that this is because of the factorisation.**

**The honest framing is a single-predictor method whose gain comes from a cross-protein learned representation trained with within-site supervision**, with the
factored parameterisation reported as an implementation choice that makes that supervision free — **and a control showing that a plain MLP given the same
supervision does at least as well**, which is a limitation to state rather than a comparison to win.

## What I would do next, if there were time

**Train the MLP with within-site supervision and more capacity.** It is already ahead on the mean with only one extra loss term and no tuning. **The fair
comparison has to be against a control at its own best, and this one is not there yet — but it is close enough that the factored form's margin is unlikely to
survive.**
