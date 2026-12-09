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

## How to read the default-path check

Two runs of identical unpatched code (`main` and `main_repeat`) already differ in 13 of 736 result lists:
the beam breaks some score ties in an order that `PYTHONHASHSEED` does not fully fix. `fix_off` differs from
`main` in the same 13 lists. In both comparisons **no answerable question changes rank**, so with the flag off
the answer is found at the same place as on `main`.

## What the second round of fixes changed on this data

`mid_on` and `fix_on` differ in 119 of 736 result lists, almost all in filler rows. On the answerable
questions the only rank moves are: 4 persona questions ("How does the user spend Sunday mornings?") go from
rank 5 to not shown, and 1 chat question goes from not shown to rank 5. The cause is the rule that a row with
no measured similarity keeps its slot when the list is cut to `limit`: a lexical-only filler row now holds
the last slot that a canonical persona slot had. Rank 1 does not change (54.2% in both arms).

`bit_probe.py` checks the bit-storage rule against a real database (not a monkeypatch):

```
env -i ... VT=bit python bit_probe.py .arms/fix_src   ->  adapter says dense_score is cosine: False
env -i ... VT=int8 / float32 / unset                  ->  adapter says dense_score is cosine: True
```
