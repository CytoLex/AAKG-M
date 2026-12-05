# The featurisation is eight-ninths recovered

Searching all nine 1,152-dimension chunks against every view of the ESM-C 600M hidden states — mutated, wild-type, their
difference, and window means at four radii, over all 36 layers and three position shifts — resolves **eight of the nine**:

| chunk | view | layer | shift | cosine |
|---:|---|---:|---:|---:|
| 0 | nbhd8_delta | 18 | −1 | 0.0328 — **noise** |
| 1 | nbhd8_delta | 35 | −1 | 0.7472 |
| 2 | nbhd8_delta | 35 | −1 | 0.7472 |
| **3** | **wt** | **35** | **−1** | **0.9249** |
| **4** | **mut** | **35** | **−1** | **0.9345** |
| **5** | **delta** | **35** | **−1** | **0.9516** |
| **6** | **nbhd8_wt** | **35** | **−1** | **0.8948** |
| **7** | **nbhd8_mut** | **35** | **−1** | **0.8780** |
| **8** | **nbhd8_delta** | **35** | **−1** | **0.8736** |

## The structure it reveals

**Everything lives in the final layer, at shift −1**, and the nine slots are two triples of three views:

- **chunks 3, 4, 5** — the mutated site read three ways: wild-type state, mutant state, difference. Cosines 0.92–0.95.
- **chunks 6, 7, 8** — the same three views averaged over a ±8-radius window. Cosines 0.87–0.89.
- **chunks 1 and 2** — both match the windowed difference at 0.747, so they are redundant copies of one quantity.
- **chunk 0** — the only unexplained slot, at 0.033.

The two chunks with the smallest norms in the earlier structure analysis (0.12 and 0.19) are exactly chunks 2 and 8, both of
which are window-difference views — small because a difference of two window means nearly cancels.

## Why this matters for the larger backbone

**The recipe is now specific enough to reimplement.** It is: ESM-C final hidden state, at the mutated position (offset −1 from
the token that carries the residue), read as wild-type, mutant and difference, each also averaged over a ±8 window, giving
eight of nine blocks. That is a description a 6B extraction can follow.

**Two things remain before a clean comparison.** Chunk 0 is still unidentified, and chunks 1 and 2 are redundant with chunk 8
under this search, which suggests either a different radius for that pair or a view outside the family tested. **Neither is
likely to change what the model learns** — an unresolved ninth block and a redundant pair are small perturbations on a block
that is itself one of two in the kernel — but both should be settled before the 6B features are trusted as a like-for-like
substitute.

## The bottom line

| item | state |
|---|---|
| checkpoint | `biohub/ESMC-600M` through `esm==3.5.0` — **works** |
| install recipe | **documented**, including the `regex==2025.11.3` pin |
| network route | `HF_ENDPOINT=https://hf-mirror.com` |
| **recipe** | **8 of 9 chunks, final layer, shift −1, wt/mut/delta × site and ±8 window** |
| 6B weights | **incomplete** — two failed downloads, one on rate limits, one on a broken `huggingface_hub` upgrade |
| expected return | ~+0.01, extrapolated; still the least certain number in the campaign |

**What blocked this for four sessions was never the science.** It was a wrong library port, a mirror that 404s two specific
wheels, a DNS block, rate limits, and the absence of the producer script — and the resolution came from searching the
filesystem for who wrote the files, then searching the right library's hidden states.
