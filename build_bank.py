#!/usr/bin/env python3
"""Build one synthetic bank: generate the texts, then write them into a fresh
Mnemosyne SQLite database with the real write path and the real local embedder.

    python build_bank.py --seed 1 --out banks/seed1
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import benchenv  # noqa: E402

benchenv.clean_env()

import synth_corpus  # noqa: E402
from mnemosyne.core.beam import BeamMemory  # noqa: E402
from mnemosyne.core.canonical import remember_canonical  # noqa: E402

OWNER = "default"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    model = benchenv.assert_local_embedder()

    docs, topics, rng = synth_corpus.build(args.seed)
    dev, held = synth_corpus.questions(topics, rng)
    problems = synth_corpus.check(docs, [dev, held])
    if problems:
        raise SystemExit(f"{len(problems)} ambiguous question(s): {problems[:2]}")

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    db = out / "bank.db"
    if db.exists():
        db.unlink()
    (out / "docs.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in docs))
    (out / "questions.json").write_text(json.dumps(dev + held, indent=1, ensure_ascii=False))

    beam = BeamMemory(session_id="bench", db_path=db)
    for d in docs:
        if d["kind"] == "canonical":
            cat, name = d["slot"].split("/", 1)
            remember_canonical(OWNER, cat, name, d["text"], source="bench", db_path=db)
        elif d["kind"] == "working_fact":
            beam.remember(d["text"], source="fact", importance=0.7)
        else:
            beam.remember("[USER] " + d["text"], source="conversation", importance=0.5)
    n = beam.conn.execute("select count(*) from working_memory").fetchone()[0]
    c = beam.conn.execute("select count(*) from canonical_facts").fetchone()[0]
    e = beam.conn.execute("select count(*) from memory_embeddings").fetchone()[0]
    beam.conn.commit()
    print(f"seed {args.seed}: {len(docs)} texts -> working_memory={n} canonical_facts={c} embeddings={e} model={model} -> {db}")
    if n + c != len(docs) or e < n:
        raise SystemExit("ingest count mismatch: the bank is incomplete")


if __name__ == "__main__":
    main()
