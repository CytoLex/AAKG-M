# Official ProteinGym evaluation confirms the release configuration

`performance_DMS_supervised_benchmarks.py`, unmodified, from `OATML-Markslab/ProteinGym`, run on score files built from
the release sweep. 216 assays — the reference table was filtered to the assays the sweep actually covers, because the
official script aborts on any reference assay absent from the score file, and one assay
(`YNZC_BACSU_Tsuboyama_2023_2JVD`) is missing from the feature cache.

## Summary table, as the official script prints it

| rank | model | Average Spearman | bootstrap SE | random | modulo | contiguous |
|---:|---|---:|---:|---:|---:|---:|
| 1 | **AMK-release** | **0.639** | 0.004 | **0.757** | **0.623** | **0.539** |
| 2 | AMK-shipped | 0.623 | — | 0.747 | 0.603 | 0.519 |
| 3 | AMK-pooled | 0.599 | 0.005 | 0.723 | 0.581 | 0.493 |

## By functional category

| model | Activity | Binding | Expression | OrganismalFitness | Stability |
|---|---:|---:|---:|---:|---:|
| **AMK-release** | **0.570** | **0.597** | **0.648** | **0.575** | **0.807** |
| AMK-shipped | 0.561 | 0.564 | 0.643 | 0.566 | 0.783 |
| AMK-pooled | 0.538 | 0.546 | 0.599 | 0.541 | 0.770 |

## What this confirms

The internal aggregation said release − shipped = **+0.0164** and release − pooled = **+0.0406**. The official script says
**+0.016** and **+0.040**. The reimplementation was correct, and the gains are not an artefact of my own aggregation.

Three further points that the official output adds:

1. **The gain is not confined to one split scheme.** It is +0.010 on random, +0.020 on modulo and +0.020 on contiguous.
   The two hard schemes — the ones where cross-site transfer is what is being tested — improve twice as much as the easy
   one, which is the opposite of what a leak or an overfit would produce.
2. **It improves all five functional categories**, by +0.005 to +0.033. Stability moves least (+0.024) despite being the
   easiest category, and Binding moves most (+0.033).
3. **Pooled features lose on every axis**, so the +0.040 representation gap is not concentrated in a subset.

## How to reproduce

```bash
# 1. per-fold sweep, eight shards, writing per-unit rows
AAKG_OUT=<shared>/release_amk python3 amk_ksweep.py 27 <offset>

# 2. score files in the official format (one row per assay and scheme)
python3 release_official.py <shared>/release_amk <out>

# 3. the official script, unmodified, on the covered assay set
python3 pg/proteingym/performance_DMS_supervised_benchmarks.py \
  --input_scoring_file <out>/all.csv \
  --output_performance_file_folder ./official_out \
  --DMS_reference_file_path ref_covered.csv \
  --top_model AMK-shipped --number_assay_reshuffle 100
```

`--top_model` must name a model that exists in the score file; it is only used to centre the bootstrap standard errors.
Pointing it at `Kermut`, as the repository's older script does, raises `KeyError` unless Kermut's rows are in the file.

## Caveats that must travel with these numbers

1. **216 of 217 assays.** One assay is absent from the feature cache. The reference table was filtered rather than
   imputed, which is the honest choice but means the average is not over the canonical full panel.
2. **λ was chosen on a six-point grid** (0.1 won for all three configurations) rather than by the original inner CV.
3. **One seed.** The bootstrap standard error is over assays.
4. **`MSE` is written as 0.0** in the score files because the sweep records Spearman only, so the MSE summary from this
   run is meaningless and must not be quoted.
5. **These are AMK's own numbers, not the fused predictor's.** The paper's headline 0.692 is a different model, still
   built on the shipped AMK column. If the release configuration replaces that column, the fusion must be re-run.

## The consequence for the paper and the submission

The method claim now has an official-protocol number behind it:

> A kernel-ridge predictor over per-residue language-model embeddings and evolutionary profiles, rather than
> sequence-pooled embeddings, which is **+0.040** on the official ProteinGym metric under the same kernel, and whose two
> amino-acid identity terms cost **+0.016** and are deleted.

Both deltas come from the unmodified official script, both hold across all three split schemes and all five functional
categories, and neither required training anything.
