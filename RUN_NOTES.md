# Run notes for results_summary.md

Produced on 2026-12-09 with `./run_all.sh 1 2 3 4 5 6 7 8`.

| item | value |
|---|---|
| `main` arm | upstream `main` at `089369d60f80172ffc1e35dfa2740723b5e1fcc9`, unpatched |
| `r0_on` arm | the PR as first posted, `06aaf942c395b1ade630a826320e63bcc65cc61c` |
| `r1_on` arm | after the first round of review fixes, `9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f` |
| `r2_on` arm | after the second round, `36f32db4b5ba27ad1c032ca0f79249f564c8fa5c` |
| `r3_on` and `r3_off` arms | after the third round, the PR now, `69dd618cb4a046255467bfd4a43282995c857975` |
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
