# The `esm` package now imports in this environment — the exact recipe

The reconstruction through transformers failed. The recovery route — the `esm` package, which is what ProteinGym's
`evoscale` baseline uses and therefore what almost certainly produced the cache — was blocked on installation. **That
blocker is cleared.** `from esm.models.esmc import ESMC` now imports successfully.

## The install sequence that works

`pip install esm` alone fails on this mirror. This sequence works:

```bash
M='--index-url http://nexus.sii.shaipower.online/repository/pypi/simple/ --trusted-host nexus.sii.shaipower.online'

pip install -q $M 'regex==2024.11.6'                      # the newest regex wheel 404s on the mirror
pip install -q $M transformers accelerate huggingface_hub  # WITH dependencies, not --no-deps
pip install -q $M esm --no-deps                            # esm without its unresolvable deps
pip install -q $M zstd zstandard

# then fill whatever is still missing, iteratively:
for i in $(seq 1 12); do
  MISS=$(python3 -c 'from esm.models.esmc import ESMC' 2>&1 | grep -oP "No module named '\K[^']+" | head -1)
  [ -z "$MISS" ] && break
  pip install -q $M "$MISS"
done
```

## What it actually needs

Five passes were needed because each import revealed one more gap. In order: `transformers`, `accelerate`,
`huggingface_hub`, `zstd`, then in one sweep `biotite`, `brotli`, `msgpack_numpy`, `Bio` (biopython) and `tenacity`.

**Two mistakes cost time and are worth recording:**

1. `pip install transformers accelerate esm --no-deps` applies `--no-deps` to **all** of them, so transformers itself ends
   up without `huggingface_hub`. Only `esm` should carry the flag.
2. `import esm` succeeds before `from esm.models.esmc import ESMC` does, because the package imports lazily. **The
   dependency probe must import the class, not the package**, or it reports success while the next line fails.

## Environment facts that also matter

| fact | detail |
|---|---|
| `huggingface.co` | unreachable from the cluster; **`HF_ENDPOINT=https://hf-mirror.com` works** |
| checkpoint to use | **`biohub/ESMC-600M`** — `hidden_size 1152`, 36 layers. `EvolutionaryScale/esmc-600m-2024-12` is the legacy `.pth` format with a two-byte config and will not load as transformers weights |
| CUDA | driver 12080 is older than this torch expects, so the model runs on CPU; fine for one 41-residue sequence |
| numpy | torch warns about the numpy 2 ABI throughout; it is a warning, not the failure |

## Where the run stands

The correlation job reached `ESMC importable` and entered the model-loading phase, and was still running when this was
written. **The question it answers is unchanged and specific**: does any layer of `esmc_600m`, at the mutated position, match
any of the nine 1,152-dimension chunks in the cache? The transformers port gave a maximum cosine of 0.2277 across 37 hidden
states, which is noise. If the `esm` package gives a match near 1.0, the recipe is recovered and 6B extraction is mechanical.
If it also gives noise, the cache came from something else again and the route needs the original script.

## Why this is worth recording even though the answer is pending

Four sessions of work on this route were spent almost entirely on infrastructure: repository layout, wheel availability,
remote-code shims, a DNS block, Hugging Face rate limits, CUDA version, and a nine-package dependency chain with two subtle
flag/mis-import traps. **None of it was scientific.** The command above is the combined result, and it means the next attempt
starts from a working import rather than from a mirror that refuses to install `esm`.
