#!/usr/bin/env python3
"""Prove that building the same seed twice gives the same bank.

    python check_bank_determinism.py banks_a/seed1/bank.db banks_b/seed1/bank.db

Compares every row of the three tables recall reads (ids, text, time stamps, importance, embeddings).
Exit code 1 and the first difference if the two banks are not identical.
"""
import hashlib
import sqlite3
import sys

TABLES = {
    "working_memory": "select id, content, source, timestamp, importance, created_at from working_memory order by id",
    "canonical_facts": "select id, owner_id, category, name, body, created_at from canonical_facts order by id",
    "memory_embeddings": "select memory_id, embedding_json, model from memory_embeddings order by memory_id",
}


def digest(path):
    con = sqlite3.connect(path)
    out = {}
    for name, query in TABLES.items():
        h = hashlib.sha256()
        n = 0
        for row in con.execute(query):
            h.update(repr(row).encode())
            n += 1
        out[name] = (n, h.hexdigest()[:16])
    return out


a, b = digest(sys.argv[1]), digest(sys.argv[2])
same = True
for name in TABLES:
    ok = a[name] == b[name]
    same &= ok
    print(f"{name:18} rows={a[name][0]:4} vs {b[name][0]:4}  hash {a[name][1]} vs {b[name][1]}  {'SAME' if ok else 'DIFFERENT'}")
print("BANKS IDENTICAL" if same else "BANKS DIFFER")
sys.exit(0 if same else 1)
