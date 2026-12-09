#!/usr/bin/env python3
"""Run every question of one bank through the real `mnemosyne_recall` tool.

    python run_arm.py --bank banks/seed1 --arm patch_on --hermes-src <dir with mnemosyne_hermes> --flag 1

The provider, the beam and the canonical store are the real ones. Only the
database file is copied first, because recall writes recall_count back to it.
"""
import argparse
import json
import pathlib
import re
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import benchenv  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--bank", required=True)
ap.add_argument("--arm", required=True)
ap.add_argument("--hermes-src", required=True, help="directory that contains the mnemosyne_hermes package")
ap.add_argument("--flag", type=int, default=0)
ap.add_argument("--k", type=int, default=5)
args = ap.parse_args()

benchenv.clean_env(flag=bool(args.flag) if args.flag else None)
sys.path.insert(0, args.hermes_src)

import mnemosyne_hermes as mh  # noqa: E402
from mnemosyne.core.beam import BeamMemory  # noqa: E402

assert pathlib.Path(mh.__file__).resolve().is_relative_to(pathlib.Path(args.hermes_src).resolve()), mh.__file__
model = benchenv.assert_local_embedder()

bank = pathlib.Path(args.bank)
work = pathlib.Path(tempfile.mkdtemp(prefix="bench-arm-"))
db = work / "bank.db"
shutil.copy(bank / "bank.db", db)

provider = mh.MnemosyneMemoryProvider()
provider._beam = BeamMemory(session_id="bench", db_path=db)
provider._agent_context = "primary"

rows = []
for q in json.load(open(bank / "questions.json")):
    raw = provider.handle_tool_call("mnemosyne_recall", {"query": q["q"], "limit": args.k})
    results = json.loads(raw).get("results", [])[: args.k]
    texts = [str(r.get("content", "")) for r in results]
    canon = [bool(r.get("canonical_name") or r.get("trust_tier") == "CANONICAL") for r in results]
    rank = None
    if q["must"]:
        for i, t in enumerate(texts, 1):
            if all(re.search(re.escape(m), t, re.I) for m in q["must"]):
                rank = i
                break
    rows.append(dict(id=q["id"], set=q["set"], cls=q["cls"], q=q["q"], must=q["must"], rank=rank,
                     tokens=sum(len(t) for t in texts) // 4, n_canonical=sum(canon), top_is_canonical=bool(canon and canon[0]),
                     texts=texts, canon=canon))

out = bank / "results"
out.mkdir(exist_ok=True)
(out / f"{args.arm}.json").write_text(json.dumps(
    dict(arm=args.arm, flag=args.flag, k=args.k, model=model, adapter=str(mh.__file__), rows=rows), indent=1, ensure_ascii=False))
answerable = [r for r in rows if r["must"]]
print(f"{args.arm}: {len(rows)} questions | rank1 {sum(r['rank'] == 1 for r in answerable)}/{len(answerable)} "
      f"| top{args.k} {sum(r['rank'] is not None for r in answerable)}/{len(answerable)} | model {model}")
