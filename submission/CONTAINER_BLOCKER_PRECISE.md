# The container: weights obtained, and the blocker is now precise

## What was achieved

**The ESM-C 600M checkpoint is downloaded and persisted**, 2,300,275,866 bytes, at
`/inspire/hdd/global_user/tangkezheng-253108540239/esmc_600m.pth`. Two routes work: `hf_hub_download` against `hf-mirror.com` and against
`huggingface.co` directly.

**Two obstacles were diagnosed and cleared on the way.** The download initially failed at 3.4 MB because `/inspire/ssd` had **2.0 GB free
against a 2.3 GB file** --- the flash filesystem is full, and the checkpoint had to go to the HDD. And the `esm` package lives at `pkgs/esm`,
so `pkgs` is what belongs on `sys.path`, not `pkgs/esm`.

## What is blocked, and it is not a missing fact

**Loading the checkpoint requires `esm` 3.4.2's dependency stack, and that stack does not fit this image.**

The package metadata asks for `torch>=2.11.0`; the NGC image ships **torch 2.7.1**, compiled against NumPy 1.x. Installing the dependencies
pulled **NumPy 2.5.5**, after which torch itself reports *"Failed to initialize NumPy: A module that was compiled using NumPy 1.x cannot be
run in NumPy 2.5.5."* The remaining `transformers` import failure is downstream of that.

**This is a dependency-resolution problem, not an unknown.** Every missing package was identified from `esm-3.4.2.dist-info/METADATA`, and
the conflict is between that pin and the image's torch build.

## Why I am stopping rather than continuing

**Each further `pip install` makes the environment worse.** The image's torch was compiled against NumPy 1.x, so anything that upgrades NumPy
breaks the very thing the experiments need. **Continuing would trade a working training environment for a broken one**, and the recovery is
not worth that.

## What the actual fix is, and it is the Dockerfile

**The container is supposed to have its own consistent stack.** Building an image where torch, NumPy and `esm` are resolved together ---
rather than pip-installing a second ecosystem into the NGC image --- is the correct path, and it is the work the Dockerfile already describes.

**So the container task and the recovery task are the same task**, and it needs an image build rather than a shell session. **That is a
different kind of work from everything else in this session**, which has all been runs against an existing environment.

## What is still unknown, stated precisely

**Whether the stored 10,368-dimensional block can be regenerated from this checkpoint.** The composition is $3$ layers $\\times$ $3$ slots
$\\times$ 1152, with a third slot whose variance is near zero and which no hidden state should produce. **`reverse_compose.py` is written and
will answer it** --- it searches every layer and three position offsets for the slice that reproduces each of the nine sub-blocks, and if
nothing matches then the block did not come from this model and the container cannot reproduce it at all.

**The script has never run past the import.** It is not an open question about the method; it is an open question about whether an image
build is worth the effort.
