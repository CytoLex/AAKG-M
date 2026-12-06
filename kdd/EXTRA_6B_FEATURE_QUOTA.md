# The 6B extraction hit the storage quota, and reported success while doing it

## What happened

217 feature files were written and every shard reported success. **168 of them are 512-byte empty archives; 49 load.**

| | |
|---|---|
| files written | 217 |
| files that load | **49** |
| median file size | **512 bytes** (should be ~131 MB) |
| `du` on the directory | **5.7 GB** (should be ~28 GB) |
| 5.7 GB ÷ 49 valid files | 116 MB each — exactly right per file |
| free space on the mount | **2.0 TB** |

**So the files are individually correct until the quota is reached, and then `torch.save` produces an archive with a header
and no payload without raising.** The shard loop printed "saved" for each and exited zero.

**This is the same limit that stopped the 6B download with `Disk quota exceeded`**, so it is a per-user quota on the project
store, not the filesystem:

| item | size |
|---|---:|
| 6B weights | 25 GB |
| 600M weights | 2.2 GB |
| 6B features, complete | **28 GB** |
| **total** | **55 GB** |

## The evaluation on top of it

Eight evaluation shards ran and produced **zero rows** — every assay was skipped because `torch.load` raised on its feature
file. The file-level `except` in the evaluator turned a corrupted input into silent coverage loss rather than an error, which
is exactly the pattern this campaign has had to correct before: **a run that covers nothing should fail, not finish.**

## What the failure does not touch

The 6B checkpoint is complete and loads — 80 layers, 2,560 dimensions, verified. The recipe is eight-ninths recovered. The
extraction code is correct: **49 assays produced files of exactly the right size and shape.** What is missing is storage and,
separately, a check that would have caught this on the first shard instead of the 217th.

## Three ways forward, in order of cost

**① Compute the features on the fly during evaluation.** No storage at all: embed each assay's variants inside the evaluator,
score, discard. Slower per assay — the extraction was 87 seconds for 762 variants, so a full panel pass is about 20 hours of
embedding spread over the shards — but it removes the 28 GB entirely. **This is the option that needs only compute, and compute
is what is available.**

**② Store less.** Six blocks instead of nine (the three duplicate blocks are reconstructible at load time): 19 GB instead of
28. Still may not fit under a quota that appears to be around 30 GB, and it keeps the whole pipeline blocked on a resource
question.

**③ Get more quota.** Correct and cheap to ask for, and outside what can be done from here.

## The fix that should be applied before any of them

**Verify the first file of the first shard before launching 217.** A one-line check — open the file just written, compare its
size against `n × 9 × d × 2`, fail loudly otherwise — would have caught this in the first minute. The same check belongs in
every script in this campaign that writes artefacts, because three separate failures this week (this one, the 6B download, and
the earlier partial checkpoint) were all "wrote something, reported success, wrote nothing".

## Where the project stands after this

**Unchanged from before the extraction**: the method is at **0.663235 against Kermut's 0.657028, +0.006206 with a 95% interval
of [−0.0058, +0.0144]**, reproduced from a committed per-assay table by a five-kilobyte script.

**The 6B question is answered as "not yet testable", not "tested and negative."** That distinction matters for the paper: the
backbone-scale lever remains open, and the only thing between it and a result is a resumable extraction that fits in the
available storage.
