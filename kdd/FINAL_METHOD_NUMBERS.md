# The final method numbers, at both ridge strengths

Everything below is on the 217-assay panel with the official aggregation, paired bootstraps over assays with the
aggregation recomputed inside each resample (1000 resamples).

## The ridge strength mattered, but less than expected

A value the coarse grid never contained (0.3) is better than 0.1, confirming the parallel work's finding:

| configuration | λ = 0.1 | λ = 0.3 | change |
|---|---:|---:|---:|
| two-block kernel, all 217 | 0.639534 | **0.642200** | +0.0027 |
| **method** (structure where available), all 217 | 0.648052 | **0.648058** | ~0 |
| method on the 182 with structure | 0.651978 | 0.651772 | −0.0002 |

**So tuning the ridge raises the baseline and leaves the method where it was: the structural gain shrinks by about as much
as the baseline gains.** The method figure is **0.6481 at either ridge strength**, which is a more stable statement than
either single run.

## The paired intervals at both strengths

| comparison | λ = 0.1 | λ = 0.3 |
|---|---|---|
| **method − base, all 217** | **+0.008518** [+0.004384, +0.012694], P=1.000 | **+0.005858** [+0.001512, +0.010517], P=0.996 |
| struct + neighbourhood − base, 182 | **+0.009808** [+0.004717, +0.014482], P=1.000 | **+0.006852** [+0.001383, +0.012077], P=0.996 |
| struct alone − base, 182 | +0.006026 [+0.000316, +0.011065], P=0.982 | +0.004670 [−0.001284, +0.009921], P=0.935 |

**Three things follow.**

1. **The structural contribution survives tuning**: +0.0069 with an interval excluding zero at the better ridge strength.
   Smaller than at 0.1, but not marginal.
2. **The simpler structural block loses significance** at 0.3 — its interval straddles zero. The neighbourhood is doing
   real work, and reporting "a structural block" without it would overstate a weaker variant.
3. **The headline should be the λ=0.3 interval**, because 0.3 is the better ridge strength and a reviewer will ask why the
   reported configuration sits on a value the grid was assumed not to reach.

## Sequence enrichment, bootstrapped

On top of the method, at λ = 0.1, 217 assays:

| addition | effect | interval | verdict |
|---|---:|---|---|
| second per-site block | +0.002965 | [+0.001211, +0.004583], P=1.000 | **established, small** |
| both blocks | **+0.004237** | **[+0.001876, +0.006453]**, P=1.000 | **established, the best of the three** |
| difference (mut − WT) | +0.001926 | [−0.000523, +0.004425], P=0.923 | **not established** |

The difference representation — the one the distilled encoder was built to approximate — is the only one whose interval
straddles zero. Two independent lines now say the same thing about it.

**Adding both blocks to the method would put it near 0.652**, which has not been run at λ=0.3 and is the next thing to do.

## Where the method ends up

| version | score | established? |
|---|---:|---|
| two-block kernel, λ=0.1 | 0.6395 | — |
| two-block kernel, λ=0.3 | 0.6422 | — |
| **+ structure and neighbourhood** | **0.6481** | **yes, +0.0059 [+0.0015, +0.0105]** |
| + second per-site block | ~0.652 | yes at λ=0.1, +0.0042 [+0.0019, +0.0065] |
| learned metric | — | **no: −0.0016, 8 of 8 configurations negative** |

**For reference: Kermut 0.6625, the four-expert fusion 0.6917.** The method remains below the published leader on raw
score; what is established is the mechanism and its size, not a new best result.

## What is still open, in order

1. **The enriched method at λ=0.3** — every reported number there is at 0.1.
2. **One seed.** Seed variance is unmeasured, though the fit has no random initialisation.
3. **The paired comparison against Kermut on the same folds** — the number a reviewer asks for first, and not yet run.
4. **The structural features are a summary**, not coordinates or distances, which are available and unused.
