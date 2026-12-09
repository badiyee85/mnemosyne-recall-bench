# Run notes for results_summary.md

Produced on 2026-12-09 with `./run_all.sh 1 2 3 4 5 6 7 8`.

| item | value |
|---|---|
| `main` arm | upstream `main` at `089369d60f80172ffc1e35dfa2740723b5e1fcc9`, unpatched |
| `prefix_on` arm | the PR as first posted, `06aaf942c395b1ade630a826320e63bcc65cc61c` |
| `fix_on` and `fix_off` arms | the PR after the review fixes, `9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f` |
| core | `mnemosyne-memory` 4.2.5 from the same clone (editable) |
| embedder | `BAAI/bge-small-en-v1.5`, local fastembed 0.9.1, onnxruntime 1.32.0, numpy 2.5.5, 384 dimensions |
| Python | 3.13.18 |
| seeds | 1 to 8 (704 texts and 92 questions each; 672 answerable questions per arm in total) |
| settings | `env -i`, `PYTHONHASHSEED=0`, flag `MNEMOSYNE_RECALL_CANONICAL_SEMANTIC` set only in the `*_on` arms |

How to read the table of default-path checks: two runs of identical unpatched code (`main` and
`main_repeat`) already differ in a few filler rows at a score tie (10 of 736 lists, all in the `chat`
class, none of them the answer). `fix_off` differs from `main` by the same kind of rows (16 of 736). No
answerable question changes rank in either comparison, so the default path is unchanged for every
question that has an answer.
