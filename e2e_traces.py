"""End-to-end traces for two review findings through the REAL provider, the REAL beam and (for finding 10) the REAL validate tool.

  e2e_traces.py validate <bank> <hermes-src>   finding 10: update a word-only row with mnemosyne_validate, recall again
  e2e_traces.py surface  <bank> <hermes-src> <out.json>   finding 11: recall every question with a shared surface read
"""
import json
import pathlib
import re
import shutil
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import benchenv  # noqa: E402

mode, bank, src = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
benchenv.clean_env(flag=True)
sys.path.insert(0, src)
import mnemosyne_hermes as mh  # noqa: E402
from mnemosyne.core.beam import BeamMemory  # noqa: E402

assert pathlib.Path(mh.__file__).resolve().is_relative_to(pathlib.Path(src).resolve()), mh.__file__
benchenv.assert_local_embedder()
questions = json.load(open(bank / "questions.json"))


def fresh():
    work = pathlib.Path(tempfile.mkdtemp(prefix="e2e5-"))
    shutil.copy(bank / "bank.db", work / "bank.db")
    p = mh.MnemosyneMemoryProvider()
    p._beam = BeamMemory(session_id="bench", db_path=work / "bank.db")
    p._agent_context = "primary"
    return p, work


def recall(p, q):
    return json.loads(p.handle_tool_call("mnemosyne_recall", {"query": q, "limit": 5}))["results"][:5]


if mode == "validate":
    p, _ = fresh()
    target = None
    for q in questions:
        rows = recall(p, q["q"])
        canon_at = next((i for i, r in enumerate(rows) if r.get("canonical_name")), None)
        for i, r in enumerate(rows):
            if canon_at is not None and canon_at < i and not (r.get("dense_score") or 0) and r.get("tier") == "working":
                target = (q, r)
                break
        if target:
            break
    if not target:
        print("NO CASE FOUND: no question places a canonical row ahead of a word-only row")
        sys.exit(2)
    q, row = target
    print("question:", q["q"])
    print("word-only row:", row["content"][:70], "| id", row["id"])
    print("before update:", [("C " if r.get("canonical_name") else "  ") + r["content"][:38] for r in recall(p, q["q"])])
    new_text = row["content"] + " and this note was corrected today"
    out = json.loads(p.handle_tool_call("mnemosyne_validate", {"memory_id": row["id"], "action": "update", "new_content": new_text}))
    print("validate tool says:", {k: out.get(k) for k in ("status", "action", "memory_id") if k in out}, "| keys:", sorted(out)[:6])
    db = p._beam.conn
    print("db: validated_at", db.execute("select validated_at from working_memory where id=?", (row["id"],)).fetchone()[0],
          "| vector created_at", db.execute("select created_at from memory_embeddings where memory_id=?", (row["id"],)).fetchone()[0])
    after = recall(p, q["q"])
    print("after update: ", [("C " if r.get("canonical_name") else "  ") + r["content"][:38] for r in after])
    contents = [r["content"] for r in after]
    ci = next((i for i, r in enumerate(after) if r.get("canonical_name")), None)
    ui = contents.index(new_text) if new_text in contents else None
    print(f"RESULT updated row at {ui}, canonical row at {ci}: " +
          ("updated row is AHEAD of the canonical row (stale vector not used)" if ui is not None and ci is not None and ui < ci
           else "canonical row is ahead of the updated row (stale vector used)" if ui is not None and ci is not None
           else "row or canonical not in the top 5"))

else:
    out_path = pathlib.Path(sys.argv[4])
    p, work = fresh()
    surface = BeamMemory(session_id="surface", db_path=work / "surface.db")
    p._shared_surface_read = True
    p._shared_surface_bank = "shared"
    p._ensure_surface_beam = lambda: None
    p._surface_beam = surface
    rows = []
    for q in questions:
        res = recall(p, q["q"])
        texts = [str(r.get("content", "")) for r in res]
        rank = None
        if q["must"]:
            for i, t in enumerate(texts, 1):
                if all(re.search(re.escape(m), t, re.I) for m in q["must"]):
                    rank = i
                    break
        rows.append(dict(id=q["id"], cls=q["cls"], must=q["must"], rank=rank, texts=texts,
                         canon=[bool(r.get("canonical_name")) for r in res]))
    out_path.write_text(json.dumps(rows))
    ans = [r for r in rows if r["must"]]
    print(f"{src}: {len(rows)} questions with a shared surface read | rank1 {sum(r['rank'] == 1 for r in ans)}/{len(ans)} | top5 {sum(r['rank'] is not None for r in ans)}/{len(ans)}")
