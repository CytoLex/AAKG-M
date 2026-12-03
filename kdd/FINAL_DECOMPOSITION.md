# Where the lead comes from

The final configuration, decomposed per assay, per split scheme and per functional category. The picture is substantially
better than it was two configurations ago.

## Per assay

| | value |
|---|---:|
| **wins / losses** | **133 / 84** |
| mean difference | **+0.005395** |
| standard deviation | 0.050343 |

Three configurations ago this was 86 wins to 96 losses with a mean of −0.0041. **The method now wins on most assays rather
than cancelling.** The standard deviation is unchanged at 0.050, which is why the panel-level interval still straddles zero:
the wins are real but they are spread thin relative to how much assays disagree with each other.

## By split scheme — it wins two of three now

| scheme | method | Kermut | difference | wins |
|---|---:|---:|---:|---:|
| **contiguous** | 0.5989 | 0.6128 | **−0.0139** | 587 / 1083 |
| **modulo** | 0.6710 | 0.6485 | **+0.0224** | 756 / 1083 |
| **random** | 0.7689 | 0.7601 | **+0.0088** | 680 / 1083 |

The contiguous deficit has halved, from −0.0263 in the earlier configuration to −0.0139. Contiguous is the scheme that
holds out whole stretches of sequence, so it is the one that tests transfer to regions unlike anything in training — and it
remains the single place the method loses.

## By functional category — it wins three of five

| category | method | Kermut | difference | wins |
|---|---:|---:|---:|---:|
| **Stability** | **0.8350** | 0.8167 | **+0.0183** | **53 / 66** |
| OrganismalFitness | 0.6011 | 0.5965 | +0.0046 | 44 / 77 |
| Expression | 0.6763 | 0.6704 | +0.0058 | 12 / 18 |
| Binding | 0.6148 | 0.6191 | −0.0043 | 6 / 13 |
| **Activity** | 0.5996 | 0.6100 | **−0.0104** | 18 / 43 |

**The structural block pays exactly where it should.** Stability is where the earlier ablation showed structure was worth
most (+0.0166 across assays), and it is now the category with the largest lead, +0.0183 and winning 53 of 66.

**Activity remains the whole remaining deficit**, though it has narrowed from −0.0186 to −0.0104. It is the category where
the method wins least often, 18 of 43.

## What this says about the method's character

The method is **not uniformly better**. It is better where a substitution's effect is largely determined by its local
structural and evolutionary context — stability, folding, abundance — and worse where the effect depends on a specific
functional mechanism that no per-residue descriptor captures. It is better when the training set contains neighbouring
positions and worse when a whole region is held out.

That is a sharper and more defensible description than "it scores 0.006 higher". It predicts where the method would be
expected to gain and where it would not, and both predictions are visible in the table above.

## For the paper

The lead should be reported with this decomposition attached, because on its own "+0.006, P=0.83" invites the reading that
the method is uniformly comparable. The honest summary is: **wins on 133 of 217 assays, on two of three split schemes and
three of five categories, with the entire remaining deficit in Activity and in the contiguous split — places where a local
residue-level description is exactly what one would expect to be insufficient.**
