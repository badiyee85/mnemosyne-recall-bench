# mnemosyne-recall-bench

A synthetic memory and a small harness for one question: when an explicit `mnemosyne_recall` merges the
canonical arm with the beam, does the right text come first?

It exists to check [mnemosyne-oss/mnemosyne#1472](https://github.com/mnemosyne-oss/mnemosyne/pull/1472)
(opt-in dense-scale merge for the canonical arm, issues #1227 and #1422) without any private data.
The numbers in that pull request first came from a private memory store that cannot be shared. **Nothing
in this repository comes from a real person or a real memory store.** Names, places, suppliers and values
are drawn from small word lists by a seeded random generator.

## What a bank looks like

Each seed builds one bank of 704 texts in a fresh Mnemosyne SQLite database, written with the real write
path and the real local embedder (`BAAI/bge-small-en-v1.5` through fastembed, no API key):

| kind | count | what it is |
|---|---|---|
| canonical slots | 94 | 70 topic summaries (about 60% list the label of every detail they track, the rest do not) and 24 short persona slots |
| working facts | 210 | one sentence about one detail of one topic |
| conversation fragments | 400 | 210 short user messages about one detail, and 190 lines of unrelated chat |

There are 70 topics in 10 kinds (pottery studio, apiary, home NAS, web shop, walking club, book club,
van, allotment, language study, choir), seven topics per kind. Topics of one kind share the same eight
details, so a question about one topic has six look-alike distractors. Details 0 and 1 are stored only in
the canonical summary, details 2 to 4 only as working facts, details 5 to 7 only as conversation fragments.

Each bank has 92 questions (two disjoint sets of 46, `dev` and `heldout`), in five classes:

| class | n per bank | where the answer lives |
|---|---|---|
| `canonical` | 16 | only in a topic summary (the canonical arm is right) |
| `persona` | 16 | only in a short persona slot (the canonical arm is right) |
| `fact` | 28 | only in one working fact (the beam is right, a diffuse summary competes) |
| `chat` | 24 | only in one conversation fragment (the beam is right, a diffuse summary competes) |
| `unanswerable` | 8 | nowhere (a ghost topic name): any canonical row shown is noise |

A question counts as answered at rank *r* when the *r*-th result contains every `must` string of the
question (case-insensitive). The generator checks that every answerable question matches exactly one
stored text, so a hit is never an accident.

## Arms

| arm | adapter code | flag |
|---|---|---|
| `main` | upstream `main`, unpatched | off |
| `main_repeat` | the same, run again (noise floor) | off |
| `r0_on` | the PR as first posted (`06aaf94`) | `MNEMOSYNE_RECALL_CANONICAL_SEMANTIC=1` |
| `r1_on` | after the first round of review fixes (`9a7ee79`) | on |
| `r2_on` | after the second round (`36f32db`) | on |
| `r3_off` | after the third round (`69dd618`) | off (must equal `main`) |
| `r3_on` | after the third round (`69dd618`) | on |
| `r4_off` | after the fourth round (`d127655`) | off (must equal `main`) |
| `r4_on` | after the fourth round (`d127655`) | on |
| `r5_off` | the PR now, after the fifth round (`c8f1f4b`) | off (must equal `main`) |
| `r5_on` | the PR now (`c8f1f4b`) | on |

Every arm calls the real `MnemosyneMemoryProvider.handle_tool_call("mnemosyne_recall", ...)` on a copy of
the same database file (recall writes `recall_count` back, so each arm gets its own copy).

## Run it

```bash
# 1. a Mnemosyne clone with the PR branch checked out, and its venv
git clone --branch fix/recall-canonical-dense-scale https://github.com/badiyee85/mnemosyne.git
cd mnemosyne && git remote add upstream https://github.com/mnemosyne-oss/mnemosyne.git && git fetch upstream
uv venv .venv --python 3.13 && uv pip install --python .venv/bin/python -e ".[embeddings]" -e ./integrations/hermes
cd ..

# 2. this repository
git clone https://github.com/badiyee85/mnemosyne-recall-bench.git && cd mnemosyne-recall-bench
./setup_arms.sh ../mnemosyne                      # builds .arms/{main_src,r0_src,r1_src,r2_src,r3_src,r4_src,r5_src}
export PY=$PWD/../mnemosyne/.venv/bin/python MAIN_SRC=$PWD/.arms/main_src R0_SRC=$PWD/.arms/r0_src R1_SRC=$PWD/.arms/r1_src R2_SRC=$PWD/.arms/r2_src R3_SRC=$PWD/.arms/r3_src R4_SRC=$PWD/.arms/r4_src R5_SRC=$PWD/.arms/r5_src
./run_all.sh 1 2 3 4 5 6 7 8                      # about 10 minutes on 8 CPU cores, writes results_summary.md
```

`run_all.sh` starts every process with `env -i`, so a `MNEMOSYNE_*` variable or an API key in your shell
cannot change the embedder. It also sets `PYTHONHASHSEED=0`: the beam breaks score ties in set order, so
without it two runs of the same unpatched code can differ by a few rows. The first run downloads the
embedding model (about 65 MB) into `~/.cache/mnemosyne-bench/fastembed`.

The banks are deterministic: every memory id comes from the seed and the text id, and every row has one
fixed time stamp (recall decays a score by the row's age against the wall clock, and breaks exact ties by id,
so random ids and real time stamps made a rebuilt bank rank a near-tie differently). To check your own build
against another one, run `python check_bank_determinism.py banks/seed1/bank.db <other>/seed1/bank.db`. See
`RUN_NOTES.md` for the proof and for the exact commits and versions behind `results_summary.md`.

`bit_probe.py` is a small check of one rule of the PR (bit storage): it builds a database under each
`MNEMOSYNE_VEC_TYPE` and prints whether the adapter treats the beam's `dense_score` as a cosine.

`e2e_traces.py` drives the real provider and the real beam to reproduce two review findings (a stale vector after `mnemosyne_validate update`, and the shared-surface score sort). See `RUN_NOTES.md`, round 5.

## Limits

* The data is invented. It copies the shape of the failure in #1227 (a diffuse canonical summary beside a
  specific beam fact), so it can show whether the merge fixes that shape. It cannot show how often that
  shape happens in a real store.
* One embedder (`bge-small-en-v1.5`). Cosine values depend on the model, and so does the admission floor.
* 8 seeds, 672 answerable questions per arm. Intervals in `results_summary.md` are paired bootstrap
  intervals over questions, not over seeds.
* Vectors from other ONNX or fastembed versions can move a near-tie by one place.
