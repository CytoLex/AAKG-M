# Compliance against the IJCAI 2027 AI4Science call, checked 2026-12-09

Verified against the live call page (modified 2026-12-06) and the official `FormattingGuidelines-IJCAI-27.zip`, both fetched today. **The
local `ijcai27.sty` and `named.bst` are byte-identical to the official kit** — checked by hash, not by inspection.

## Structural requirements

| requirement | state | evidence |
|---|---|---|
| **9 pages maximum, 7 body and 2 references** | **8 pages, 7 body** | one page spare |
| **no appendix** | **removed** | the special track states no appendix allowance, and the two closing pages may carry only references, acknowledgements, a contribution statement or an ethics statement |
| **official 2027 style and bibliography style** | **identical to the kit** | `ijcai27.sty` and `named.bst` hash-match the downloaded zip |
| **anonymity** | **no author block, no self-identification** | `\author{}`; grepped the sections for "our previous", repository URLs and acknowledgements, none present |
| complete | bibliography present, all sections present | eight sections and a reference list |

## The two symmetric desk-reject prongs

**The call rejects a paper both for being too applied and for being too general**, and the paper now addresses each explicitly.

**Prong A — "application of existing AI tools without significant methodological innovation or generalisability."** The introduction now
opens with the scientific problem and states the AI contribution as its own claim: **the resolution at which a frozen model is read,
established on the same knob in both directions (+0.040 for per-residue reading, −0.037 for cutting the representation), and an encoder
trained through the closed-form solve.** That is generalisable in the call's sense — it is a statement about composite kernels, not about
one benchmark.

**Prong B — "general-purpose AI techniques without a substantive contribution at the intersection of AI and sciences."** The new "Two
claims, and which is which" paragraph states both and says **neither is offered without the other**: a general statement about kernels
would say nothing about proteins, and applying a language model to a benchmark would say nothing about AI. The scientific content is that
**a substitution's effect is local, so the representation has to be read locally**, which is why the per-residue reading pays and why
per-assay estimation of anything continuous does not.

**The call also rejects** papers that fail to articulate relevance to sciences, and impact claims without theoretical, computational or
empirical support. **The paper now opens on the scientific problem** (variant effect prediction as a rate-limiting step in enzyme
engineering and variant interpretation) and every claim carries a number from the same panel.

## No rebuttal, so the objections are pre-empted in the text

**The special tracks have no author-response period** — verified on both the call page and the submission-process page. Everything a
reviewer forms an impression of is final, so the introduction now states the two things most likely to be held against it *as claims*:

> **What we do not claim.** That the interval around the lead excludes zero, because it does not; the point estimate is reported with its
> interval and the interval is the claim. That this is the best number on the benchmark — a four-expert fusion from separate work reaches
> 0.692 by the benchmark's own script, **and it is an ensemble**; the scope here is a single predictor.

## Two items on the earlier plan that the call deletes

**Reciprocal reviewer: not required.** The submission-process page says the requirement "applies only to the Main Track: submissions to the
special tracks do not need to designate a reciprocal reviewer." **That item is removed from the plan.**

**Abstract deadline of 01-04 does not appear on the AI4Science page.** The page lists a single "Author information and Full paper
submission deadline" of **2027-01-11**. Planning for 01-04 is safe and costs nothing; the binding date is 01-11.

## What is still open, and it is not a paper problem

**The supervised encoder has no number yet.** It is written (`kdd/amk/bilevel_train.py`) and **cannot be run because the Inspire session
expired** (`oauth: expired, refresh 0s`) and the account backups are legacy. **The paper currently states the AI contribution as the
measured resolution finding and the training formulation**, which is defensible, **but a trained result would strengthen prong A
considerably.**

**Everything else the call asks for is now in the draft**: relevance to sciences stated first, both prongs addressed, innovation and
scientific contribution separated and linked, objections pre-empted, format and page limit compliant, anonymity clean.
