# Run notes for results_summary.md

Produced on 2026-12-09 with `./run_all.sh 1 2 3 4 5 6 7 8`.

| item | value |
|---|---|
| `main` arm | upstream `main` at `089369d60f80172ffc1e35dfa2740723b5e1fcc9`, unpatched |
| `prefix_on` arm | the PR as first posted, `06aaf942c395b1ade630a826320e63bcc65cc61c` |
| `mid_on` arm | the PR after the first round of review fixes, `9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f` |
| `fix_on` and `fix_off` arms | the PR after the second round, `36f32db4b5ba27ad1c032ca0f79249f564c8fa5c` |
| core | `mnemosyne-memory` 4.2.5 from the same clone (editable) |
| embedder | `BAAI/bge-small-en-v1.5`, local fastembed 0.9.1, onnxruntime 1.32.0, numpy 2.5.5, 384 dimensions |
| vector storage | the default (`int8`); the bit-storage rule of the second round is not exercised by this benchmark |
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

`main_repeat` (the baseline run a second time) and `fix_off` (the PR with the flag off) return exactly what
`main` returns, in all 736 result lists. With the flag off, nothing changes.

## What the second round of fixes changed on this data

`mid_on` and `fix_on` differ in 94 of 736 result lists. On the answerable questions the only rank moves are:
3 persona questions ("How does the user spend Sunday mornings?") go from rank 5 to not shown, and 3 chat
questions go from not shown to rank 5. The cause is the rule that a row with no measured similarity keeps its
slot when the list is cut to `limit`: a lexical-only filler row now holds the last slot that a canonical
persona slot had, and in other lists the same rule frees a slot for a fact. Rank 1 does not change (53.9% in
both arms) and pooled Top 5 is the same (79.8%).

`bit_probe.py` checks the bit-storage rule against a real database (not a monkeypatch):

```
env -i ... VT=bit python bit_probe.py .arms/fix_src   ->  adapter says dense_score is cosine: False
env -i ... VT=int8 / float32 / unset                  ->  adapter says dense_score is cosine: True
```
