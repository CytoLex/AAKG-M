# What the IJCAI 2027 AI4Science call actually requires — read from the call, 2026-12-09

Source: `2027.ijcai.org/ijcai-2027-call-for-papers-ai4science/`, page last modified **2026-12-06**; and
`2027.ijcai.org/ijcai-2027-submission-process/`. **The track exists** — an earlier assumption in this project that IJCAI-ECAI 2026's track
list applied was wrong; 2026 had no AI4Science track, **2027 does.**

## Dates

| item | date |
|---|---|
| **author information and full paper submission** | **2027-01-11** |
| non-primary paper payment | 2027-01-18 |
| notification | 2027-04-21 |
| camera-ready | **2027-05-24** |

**23:59 Anywhere On Earth (UTC−12).**

**Two corrections to what this project had recorded.** The abstract deadline of **01-04 does not appear on the AI4Science page** — the
call lists a single "Author information and Full paper submission deadline" of **01-11**, and the separate submission-process page
describes a mandatory abstract as part of that same submission flow. **Planning for 01-04 is safe; planning the paper as due 01-11 is
correct.** And **camera-ready is 05-24, not 05-21.**

## The two desk-reject prongs, and they point in opposite directions

**This is the most important thing on the page and it is symmetric:**

> **A.** "The paper primarily demonstrates the application of existing AI tools to scientific scenarios without significant methodological
> innovation **or generalisability**."
>
> **B.** "The paper proposes **general-purpose AI or machine learning techniques without establishing a substantive contribution at the
> intersection of artificial intelligence and sciences**."

**A paper can be rejected for being too applied and for being too general.** The track's own scoping paragraph says the same from both
sides: it "does not focus solely on AI applications to scientific scenarios" and it seeks AI contributions "valuable beyond a single
application case".

**Also desk-rejectable**: anonymity violations; **exceeding 9 pages total**; incompleteness; failure to articulate relevance to sciences;
**scientific-impact claims without theoretical, computational or empirical support.**

**And papers deemed out of scope cannot be transferred to the Main Track or any other track.** The track choice is binding.

## What that means for this paper, concretely

**It sits in the middle of the two prongs and must satisfy both.** The version drafted a week ago leaned on "we applied a frozen language
model to protein fitness" — **prong A**. The version pushed toward "a general ML finding about kernel resolution" — **prong B**.

**The paper that passes both says something about AI that is established on a scientific problem where the scientific choice matters.**
The material for that already exists:

| requirement | what the paper has |
|---|---|
| methodological innovation in AI | a per-block encoder trained **through** the closed-form ridge solve (19 parameters, bilevel, differentiable Cholesky) — pending the run |
| contribution beyond one application | the resolution finding: reading per-residue is worth 0.040 and cutting the representation costs 0.037, on the same knob |
| **substantive AI∩science contribution** | the representation question *is* scientific: what a protein language model must be asked for, given that a substitution's effect is local |
| rigorous evaluation | 13-clause ledger, official script, ten-shard replication, every number from one panel |
| relevance to sciences stated | protein fitness, 217 assays, 696,311 mutants — must be said in the first paragraph |

## Other rules that change the plan

**No rebuttal phase.** "Except that there will be no rebuttal phase." **Every objection a reviewer forms is final**, so the paper has to
pre-empt the obvious ones in the text — the interval containing zero, the small lead, the ensemble question. **This raises the value of the
limitations paragraph considerably.**

**No reciprocal reviewer.** The requirement is **Main Track only**; this project had a reciprocal-reviewer designation on its list for
2027-01-11. **That item is deleted.**

**Submission limit** 8 co-authorships across all tracks combined.

**ORCID validation is compulsory** and "submissions may be rejected without review if any co-author fails to register".

**PPI fee USD 100**, waived if no author appears on any other IJCAI 2027 submission; **payment 01-18**.

**Formatting from `ijcai.org/authors_kit`** — the style files must be the 2027 kit, and the current draft builds with a `named` bibliography
style from an earlier kit. **Worth reconciling before the deadline, not on it.**

**The AI4Science submission site is "TBA"** — the Main Track uses ChairingTool, so the link will appear there.

## Page budget, checked against the rule

**The rule is 9 pages total: 7 body and 2 references.** The current draft is **9 pages total, 6 body** — inside the limit with **one body
page and the reference allowance spare**, which is enough for the supervised-method section if it lands.

## Contacts

Track chairs: **Carl Yang** (Emory), **Tao Qin** (Zhongguancun Academy); enquiries to **ai4science@2027.ijcai.org**.
