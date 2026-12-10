# Run notes for results_summary.md

Produced on 2026-12-09 with `./run_all.sh 1 2 3 4 5 6 7 8`.

| item | value |
|---|---|
| `main` arm | upstream `main` at `089369d60f80172ffc1e35dfa2740723b5e1fcc9`, unpatched |
| `r0_on` arm | the PR as first posted, `06aaf942c395b1ade630a826320e63bcc65cc61c` |
| `r1_on` arm | after the first round of review fixes, `9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f` |
| `r2_on` arm | after the second round, `36f32db4b5ba27ad1c032ca0f79249f564c8fa5c` |
| `r3_off` and `r3_on` arms | after the third round, `69dd618cb4a046255467bfd4a43282995c857975` |
| `r4_off` and `r4_on` arms | after the fourth round, `d1276556e1aef9ce702641c29ccb97d6fd3944b8` |
| `r5_off` and `r5_on` arms | after the fifth round, the PR now, `c8f1f4baf603a72543a9b865be728e25591df572` |
| core | `mnemosyne-memory` 4.2.5 from the same clone (editable) |
| embedder | `BAAI/bge-small-en-v1.5`, local fastembed 0.9.1, onnxruntime 1.32.0, numpy 2.5.5, 384 dimensions |
| vector storage | the default (`int8`); the bit-storage rule of round 2 is not exercised by this benchmark |
| Python | 3.13.18 |
| seeds | 1 to 8 (704 texts and 92 questions each; 672 answerable questions per arm in total) |
| settings | `env -i`, `PYTHONHASHSEED=0`, flag `MNEMOSYNE_RECALL_CANONICAL_SEMANTIC` set only in the `*_on` arms |

## The banks are deterministic

A first version of `build_bank.py` used random memory ids and wall-clock time stamps. Recall decays a row's
score by its age (half-life 168 hours) and breaks exact ties by id, so a rebuilt bank ranked a near-tie
differently: a fresh-clone reproduction of seed 2 differed by one question in Top 5. Re-running the same arm
on the same bank always gave the same ranks, so the cause was the bank build and not the run.

`build_bank.py` now derives every memory id from the seed and the text id, and stamps every row with one
fixed time. `check_bank_determinism.py` compares every row of `working_memory`, `canonical_facts` and
`memory_embeddings` of two banks. Two builds of seed 1, three seconds apart, are identical in all three
tables, and the same check reports `DIFFERENT` (exit 1) against a bank from the first version. All numbers
in `results_summary.md` come from the deterministic banks.

## How to read the default-path check

`main_repeat` (the baseline run a second time) and `r3_off` (the PR with the flag off) return exactly what
`main` returns, in all 736 result lists. With the flag off, nothing changes.

## What each round changed on this data

* **Round 0 to round 1** (`r0_on` to `r1_on`): the placeholder rule. Rank 1 rises from 51.5% to 53.9%, and
  tokens per query fall from 146 to 102. The first version let an unrelated canonical row replace a
  lexical-only hit: Rank 1 for questions that a chat fragment answers was 0.0% and is 34.9%.
* **Round 1 to round 2** (`r1_on` to `r2_on`): the cut to `limit` keeps unmeasured rows. 94 of 736 result
  lists differ. On the answerable questions, 3 persona questions ("How does the user spend Sunday
  mornings?") go from rank 5 to not shown, and 3 chat questions go from not shown to rank 5. Rank 1 does not
  change (53.9% in both arms) and pooled Top 5 is the same (79.8%).
* **Round 2 to round 3** (`r2_on` to `r3_on`): a longer row that extends a canonical row survives
  deduplication. **0 of 736 result lists differ.** This data has no such row, so the benchmark neither
  supports nor contradicts this fix. Its evidence is the unit tests and the mutant (see the pull request).

`bit_probe.py` checks the bit-storage rule of round 2 against a real database (not a monkeypatch):

```
env -i ... VT=bit python bit_probe.py .arms/r3_src   ->  adapter says dense_score is cosine: False
env -i ... VT=int8 / float32 / unset                 ->  adapter says dense_score is cosine: True
```

* **Round 3 to round 4** (`r3_on` to `r4_on`): a word-only beam row is placed by the cosine of its stored
  vector. See the next section.

## Round 4: an attempt to make the patch measurably better

The question was whether a further change makes the patch better by a test that was fixed in advance. The
plan, written before any candidate ran, set nine criteria and two data sets: seeds 1 to 8 for design (already
seen, used for diagnosis only) and seeds 9 to 16 for the decision. The seeds 9 to 16 were built before any
candidate existed and were run once, with the final code, after the design was frozen. No constant was tuned.

**What the design data showed (seeds 1 to 8).** Two losses of the patch were traced to code, not luck. A word-only
beam row has no measured cosine, so it is never displaced, and a canonical row that answers the question lands
behind it (canonical Rank 1 72.7% against 85.2% on `main`). And with the flag on the canonical lookup is by
cosine alone, so a short canonical row that cosine ranks low is never admitted (persona Rank 1 17.2% against
20.3%).

**Candidates, all reported:**

| candidate | result on design data | outcome |
|---|---|---|
| G: keep `main`'s word-lookup canonical rows as extra rows | fact Top 5 95.1% to 85.7%, more canonical rows on unanswerable questions (51 to 60) | rejected |
| E: embed the word-only rows to give them a cosine | canonical Rank 1 72.7% to 78.9%, Top 5 on chat questions 84.4% to 82.8%, unanswerable canonical rows 51 to 55 | placement idea kept, the cost rejected |
| F: score a canonical row by its best sentence as well as its whole body | alone: no change in MRR. With E: canonical Rank 1 86.7% but Top 5 -0.3 against the stored-vector variant, 10 better and 13 worse | not carried forward |
| P: use the cosine for placement only, and keep the unmeasured protection from the cut | removes E's chat cost and the extra unanswerable rows | kept |
| **EP, as committed (`r4`)**: read the cosine from the vector the beam already stores in `memory_embeddings` | see below | **adopted** |

**Deviation from the plan.** The spike embedded the word-only rows. The committed code reads the vector that the
beam stored when it wrote the row, so it needs no embedder call and no new cache. The decision data was run on
the committed code, not on the spike.

**Result on the decision seeds (9 to 16, 672 answerable questions, one run):**

| | main | r3 (previous round) | r4 (now) |
|---|---|---|---|
| Rank 1 | 24.1% | 53.1% | 54.5% |
| Top 5 | 78.3% | 78.0% | 78.4% |
| MRR | 0.475 | 0.635 | 0.645 |
| tokens per query | 111 | 98 | 98 |

* `r4_on` against `r3_on`: MRR +0.0097 (95% bootstrap interval +0.0041 to +0.0161), Rank 1 +1.3 points
  (+0.6 to +2.2), Top 5 +0.4 points (0.0 to +1.0). 15 questions rank better and 5 rank worse. 103 of 736 result
  lists differ. In 8 of 8 banks MRR is not lower.
* Per class, Rank 1 (r3 to r4): canonical 75.0% to 82.0% (`main`: 81.2%), persona 21.1% to 21.1%, fact and chat unchanged.
* With the flag off, `r4_off` returns what `main` returns in all result lists of both seed sets.
* Seeds 1 to 8 (design data, for completeness): `r4_on` against `r3_on` Rank 1 +1.0 points (+0.3 to +1.9),
  Top 5 +0.3 (0.0 to +0.7), 18 better and 6 worse by rank. Canonical Rank 1 is 78.9% (`main`: 85.2%).

**Criteria, as written before the run:**

| | criterion | result |
|---|---|---|
| A1 | MRR change against `r3`, interval lower bound above 0 | met: +0.0097 (+0.0041 to +0.0161) |
| A2 | Top 5 not below -0.5 points | met: +0.4 |
| A3 | No class more than 1.0 point lower in Rank 1 | met: no class is lower |
| A4 | Flag off equals `main` | met |
| A5 | Canonical rows shown for unanswerable questions not above `main` | met: 44 against 45 (decision), 51 against 51 (design) |
| A6 | Tokens not above `main`; embedder calls | met: 98 against 111. Zero extra embedder calls. One extra SQLite read per recall, and only when a word-only row is in the list |
| A7 | Private real corpus, run locally, not lower | met: better on some questions, worse on none. Only the direction is reported here |
| A8 | Red-first tests, all mutants killed, suite green | met: 13 new tests (4 fail on the round-3 code, the other 9 are controls for the fallbacks), 6 new mutants and all 15 mutants killed, 1193 passed and 3 skipped |
| A9 | About 60 added lines or fewer | **missed on the letter**: 74 added and 7 removed lines in the adapter, about 20 of them docstring |

**What did not change.** The persona loss is still there (Rank 1 21.1% on the decision seeds against 25.0% on
`main`) because a short canonical row that cosine ranks low is still not admitted. The change does not touch
that. On the unanswerable questions a canonical row is at Rank 1 for 34 of 64 questions (design seeds) against
31 for `r3` and 41 for `main`.

## Round 5: two review findings on round 4

CodeRabbit reviewed the round-4 commit and raised two findings on the new code. Both were checked against the
real code before any change, and both were real.

1. **A stale vector.** `mnemosyne_validate update` rewrites a row's text and leaves its old vector in
   `memory_embeddings`. Round 4 placed a word-only row by that vector. Fix: a vector is used only when it is newer
   than the row's `validated_at`; a store that cannot show this yields no placement.
2. **The shared-surface score sort.** With shared-surface reads on, the handler sorts the merged list by score. The
   core returns beam rows out of score order (25 of 92 lists on seed 1), so copying only the neighbour's score
   let a later row jump over the canonical row. Fix: the canonical row takes the highest score among the rows it
   was placed ahead of.

**Proof, in three parts.**

* Unit tests (52 in the file), 7 of them fail on the round-4 code, and 18 hand-made mutants are all killed.
* `e2e_traces.py validate` uses the real `mnemosyne_validate` tool. On the round-4 tree the canonical row stays
  ahead of the updated row (the stale vector is used). On the round-5 tree the updated row is ahead.
* `e2e_traces.py surface` recalls every question with a shared surface read (an empty surface bank, so only the
  score sort acts). On 16 banks (1472 questions) round 5 differs from round 4 in 160 lists. 14 answerable
  questions rank better and none rank worse. Rank 1 and Top 5 totals do not change.

**The standard arms do not change.** `r5_on` equals `r4_on` in all 1472 result lists of banks 1 to 16, because the
banks have no validated rows and no shared surface. `r5_off` equals `main` in all 1472 lists. So the two fixes are
supported by the tests, the mutants and the traces above, and not by the table in `results_summary.md`.
