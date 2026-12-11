# Submission checklist, with the state of each item rather than an intention

**Deadlines, in Beijing time**: abstract **2027-01-05 19:59**, full paper **2027-01-12 19:59**. **No rebuttal.** Special tracks share the main-conference
dates.

## The document

| item | state |
|---|---|
| body ≤ 7 pages, references ≤ 2 | **8 pages total, 7 body** — passes, verified by `build.sh` gating on body only |
| worst overfull box | **17 pt** (was 443 pt) |
| undefined citations | **0** |
| anonymity | **`\author{}` empty, no self-identification, no repository link, no local path, no email** — grepped |
| `ijcai27.sty` and `named.bst` | **hash-identical to the official `FormattingGuidelines-IJCAI-27.zip`** |
| numbers cross-checked | **20 of 20 key values present and matching the result records**; no value appears more than twice |

## What the paper now claims, and where each claim is measured

| claim | value | evidence |
|---|---|---|
| the reported method | **0.663235** vs 0.657028 Kermut | +0.006206, interval $[-0.0058,+0.0144]$ spanning zero, 134 won / 83 lost |
| one joint read-out replaces the five-predictor average | **0.658654** vs 0.655252 | +0.0024, 131 of 217, Wilcoxon $p=0.0002$ |
| a factored substitution term beats the base | **+0.003326** on 182 assays | protein-clustered $[+0.001508,+0.005036]$, every resample positive |
| an ordinary learned projection does not | **$-0.000279$** | same 182 assays, same folds |
| the gain depends on a cross-position frame | **$-0.003667$** from a per-position rotation | negative on 10 of 10 shards across two bases |
| it acts within a position | **$+0.0147$ within against $+0.0041$ between** | 289 cells, base within-site 0.4645 against between 0.7580 |
| it needs labels and coverage | $+0.0043$ full fold, $+0.0007$ at 512, $+0.00005$ at 128 | four shards each |

## What is not done, and cannot be done from here

**① ORCID verification and author registration.** Every author must register on the submission system and verify an ORCID. **This is an account action by
people, not a file.**

**② The abstract registration on 2027-01-05.** It has to be entered in the system; the text is the paper's abstract, 271 words.

**③ The fourth-block number inside the reported pipeline.** The 0.663235 pipeline and the 182-assay base-relative measurement are different configurations.
**The paper reports both and does not add them**, which is the honest option and also the one that leaves the headline unchanged.

**④ Supplementary material, ≤ 50 MB, anonymised PDF or ZIP.** Not assembled. The `repro/` directory is the natural content and it is written.

## What a co-author should do first

**The paper is submittable as it stands.** The three things that need a person are the ORCID verification, the abstract registration and the upload. **The
one thing worth a last look is whether the 0.663235 headline and the 0.649438 single-predictor result should be presented in that order** — the paper argues
the single predictor is the better object, so a reader may wonder why the larger historical number leads. **It leads because it is the number the benchmark
would score, and the single-predictor result is measured on a wider panel against a different base.** That ordering is defensible and should be stated once.
