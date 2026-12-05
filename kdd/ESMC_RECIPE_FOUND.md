# The featurisation is found: ESM-C 600M through the `esm` package, layer 35

The reconstruction through transformers gave a maximum cosine of 0.2277 across 37 hidden states and five position shifts,
which is noise. **The same search through the `esm` package gives 0.9142.**

| route | best cosine | where |
|---|---:|---|
| transformers port | 0.2277 | layer 36, chunk 6, shift 0 |
| **`esm` package** | **0.9142** | **layer 35, chunk 3, shift −1** |

**0.914 is a match, not noise.** It is not 1.0, so a normalisation or a residual remains, but the identification is decisive:
**the cache was produced by the `esm` package's ESMC, not by the transformers port of the same weights.**

That is exactly what the lead predicted — ProteinGym's `evoscale` baseline scores mutations through `esm.models.esmc.ESMC`,
and the legacy `.pth` weights exist because that package needs that format.

## Why the two routes disagree so sharply

The two ports do not expose the same thing. The transformers port returns its own hidden-state stack; the `esm` package's
`logits(..., LogitsConfig(return_hidden_states=True))` returns 36 states of shape `(1, 43, 1152)` with its own tokenisation
conventions. Searching one and concluding the cache was unreproducible was a mistake of tool, not of hypothesis — which is why
finding the library mattered enough to spend a session on.

## What is established now

1. **The checkpoint**: `biohub/ESMC-600M`, `hidden 1152`, 36 layers, loaded through `esm==3.5.0`.
2. **The library**: `esm`, not `transformers`. Installable on this mirror with `regex==2025.11.3` (2026.12.2 404s and
   2024.11.6 is too old for transformers), `esm --no-deps`, `zstd`, then iteratively filling `biotite`, `brotli`,
   `msgpack_numpy`, `Bio`, `tenacity`.
3. **The layer**: 35, the final one, for chunk 3 of the nine.
4. **The position**: shift −1, one earlier than the natural `pos + off − 1`.
5. **The network route**: `HF_ENDPOINT=https://hf-mirror.com`; `huggingface.co` is unreachable.

## What remains before a 6B swap

**The other eight chunks are not yet identified.** Chunk 3 matching at layer 35 says the construction draws on the last
hidden state, but the remaining eight could be other layers, other positions, or the wild-type representation. **The search
must be run per chunk** — for each of the nine, report its best (layer, shift) — and that is one job with the tooling now
working.

**Then**: reproduce one assay exactly (all nine chunks), finish the 6B download from `biohub/ESMC-6B`, extract with the same
recipe, swap only the `main` block, and compare against **+0.0077**, which is what a 4.3-fold ESM-2 parameter increase was
worth on 55 assays.

## The lesson, stated plainly

Four sessions were spent reconstructing a featurisation that turned out to be recoverable in one command once the right
library was installed. The hypothesis was right each time — the cache is ESM-C features — and the tool was wrong each time.
**The thing to do first was to find what wrote those files**, and the search that eventually found it took one grep across
the filesystem for the ProducerGym evoscale baseline.
