# The 6B route is unblocked: checkpoint loads, recipe recovered

Both blockers that stood for four sessions are gone.

## What works now

```
config {'hidden_size': 2560, 'num_hidden_layers': 80, 'num_attention_heads': 40}
LOADED 6B
states 80 (1, 43, 2560)  d_model 2560
```

| item | state |
|---|---|
| **6B checkpoint** | **complete**, six shards, 25.4 GB, at `biohub_esmc_6b`, loads through `esm==3.5.0` |
| 600M checkpoint | loads, and reproduces the cache — chunk 3 at cosine 0.9249 |
| **recipe** | **8 of 9 chunks**: final layer, shift −1, wt/mut/delta at the site and over a ±8 window |
| install recipe | documented, with the version pins that resolve both mirror defects |
| expected return | ~+0.01, extrapolated from a 4.3× ESM-2 parameter increase worth +0.0077 on 55 assays |

## The two things that cost the most

**The library, not the model.** The transformers port of the same weights gives a maximum cosine of 0.2277 across 37 hidden
states — noise. The `esm` package gives 0.9142 on the first real search. Two different ports of one checkpoint expose
different stacks with different tokenisation, and searching the wrong one produced four sessions of "unreproducible".

**Two specific wheels.** The mirror 404s `regex-2026.12.2` (so pin 2025.11.3, which also satisfies transformers) and
`idna-3.21` (so pin 3.10 with `huggingface_hub==0.23.5`). A plain `pip install transformers` fails on the first; a plain
`pip install huggingface_hub` fails on the second. Neither failure names the real problem.

Also worth recording: the legacy `EvolutionaryScale/esmc-6b-2024-12` checkpoint uses pre-alignment config field names
(`d_model`, `n_layers`) and the current library **refuses to load it** even after the names are rewritten. Only
`biohub/ESMC-6B` works — and its own 4/6-shard state was blocking a second download with a disk quota error that was really
the stale legacy copy occupying 24 GB.

## The extraction, ready to run

For each assay and each variant, following the recovered recipe:

1. embed the wild-type sequence once, and each mutant sequence, with ESM-C 6B
2. take **layer 79** — the analogue of the 600M's layer 35 — at the mutated position with shift −1
3. build three site views (wt, mut, delta) and three ±8-window views, eight of the nine blocks
4. assemble into the same 9 × `d_model` layout the 600M cache uses, and substitute for the `main` block

**Cost**: roughly 620,000 sequences through an 80-layer 2560-dimension model. That is hours, not minutes, on one 4090, and it
should be sharded across assays — the same eight-way partition every other run in this campaign used.

**One caution before it runs**: the block width changes from 10,368 to a different value, so the kernel's length scale
(proportional to block width) and the ridge strength both need re-selection per fold rather than carried over. The measured
comparison must be against the current model at *its* best ridge, not against a stale one.

## Where the whole project stands

| asset | state |
|---|---|
| **the method** | **0.663235 against Kermut's 0.657028 on identical folds, +0.006206, 95% CI [−0.0058, +0.0144]** |
| reproduction | one command from a committed 277 KB per-assay table; verified from a clean clone |
| the paper | 7 body pages, the single-model result in, at the page limit |
| the learned metric | −0.0016, recorded as a negative result |
| backbone fine-tuning | high bar: the cross-assay linear channel is weak (0.307 vs 0.624) and non-additive (−0.008), and got worse when widened |
| **backbone scale** | **the one untested direction, now unblocked** |

**The claim stays what the artefact says**: a reproducible lead, not a demonstrated improvement. The 6B extraction is the
only remaining experiment that could change that, because it is the only one that changes what the model can see.
