# The AI4Science CFP has been published — five assumptions checked

Retrieved 2027-01-01 from `https://2027.ijcai.org/ijcai-2027-call-for-papers-ai4science/`. The placeholder is gone and the page
now carries the full call.

## The five assumptions: all five consistent, no format change needed

| # | assumption | CFP text | verdict |
|---|---|---|---|
| 1 | 7 body pages + up to 2 for references | "the maximum length of 9 pages in total: 7 pages for the body of the paper and 2 pages for references" | **consistent** |
| 2 | double-blind, no author block | desk reject if "the submission does not comply with the conference's anonymity requirements"; format follows the main track | **consistent** |
| 3 | no track-specific mandatory section | only "missing a bibliography or essential sections" | **consistent** |
| 4 | no purchasable pages | no mention anywhere | **consistent** |
| 5 | no separate abstract deadline | only "Full paper submission deadline: January 11, 2027" | **consistent** |

**Our build is 7 pages total, 5 body** — inside the confirmed limit with two body pages spare.

**Camera-ready is May 24, 2027**, which matches our sheet. An earlier fetch today showed May 21; the page has since been
corrected, so the record should stand at 05-24.

## One thing that changed and is in our favour

**Reciprocal reviewing is not required for this track.** The CFP says papers "do not need to designate a reciprocal reviewer",
unlike the main track. Our submission sheet recorded a reciprocal reviewer as mandatory before 01-11 and non-recoverable.
**That item can be dropped.**

## One thing that is a real risk and is not about format

The desk-reject criteria include:

> "The paper primarily demonstrates the application of existing AI tools to scientific scenarios without significant
> methodological innovation or generalisability."

**A measurement paper about a kernel-ridge predictor is exactly what that sentence can be read against.** The defence has to be
present in the paper, not in a covering note:

- the finding is **generalisable and stated as such** — at a few hundred labels per fold there is signal for a discrete choice
  and none for an estimate, with eight mechanisms measured against it;
- the contributions are framed as **AI methodology**, not as a protein result;
- the negative results are **evidence about a method class**, which is what "valuable beyond a single application case" asks for.

**The current draft already carries this in the abstract and §5, and the scope paragraph is on the right side of it.** Nothing
needs rewriting now; what it needs is that the cover letter and the introduction do not read as "we applied a kernel to
ProteinGym".

## Two further facts worth recording

- **Submission limit**: at most 8 submissions as a co-author across the main track and all special tracks combined.
- **No rebuttal phase** for this track, so the paper has to stand alone; there is no opportunity to answer a reviewer.
- **Primary Paper Initiative**: USD 100, waived when none of the authors appears on any other IJCAI 2027 submission.

## What to watch next

Nothing about the CFP. The remaining items are ours: the container-restricted score, ESM-C inference in the wrapper, the
Dockerfile, and the offline check.
