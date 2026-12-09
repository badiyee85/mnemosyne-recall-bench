#!/usr/bin/env python3
"""Compare arms over one or more banks. Prints Markdown.

    python compare.py --banks banks/seed1 banks/seed2 --baseline main --arms patch_off patch_on
"""
import argparse
import json
import pathlib
import random


def load(banks, arm):
    out = {}
    for b in banks:
        p = pathlib.Path(b) / "results" / f"{arm}.json"
        out[b] = {r["id"]: r for r in json.load(open(p))["rows"]}
    return out


def metrics(rows):
    ans = [r for r in rows if r["must"]]
    if not ans:
        return {}
    n = len(ans)
    return dict(
        n=n,
        r1=sum(r["rank"] == 1 for r in ans) / n,
        r3=sum(bool(r["rank"]) and r["rank"] <= 3 for r in ans) / n,
        r5=sum(r["rank"] is not None for r in ans) / n,
        mrr=sum(1 / r["rank"] for r in ans if r["rank"]) / n,
        tokens=sum(r["tokens"] for r in rows) / len(rows),
    )


def pct(x):
    return f"{100 * x:.1f}%"


def bootstrap(pairs, key, reps=4000, seed=7):
    rng = random.Random(seed)
    base = [key(a) for a, _ in pairs]
    new = [key(b) for _, b in pairs]
    diffs = []
    for _ in range(reps):
        idx = [rng.randrange(len(pairs)) for _ in pairs]
        diffs.append(sum(new[i] - base[i] for i in idx) / len(idx))
    diffs.sort()
    return sum(new) / len(new) - sum(base) / len(base), diffs[int(0.025 * reps)], diffs[int(0.975 * reps)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--banks", nargs="+", required=True)
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--arms", nargs="+", required=True)
    args = ap.parse_args()
    arms = [args.baseline] + args.arms
    data = {a: load(args.banks, a) for a in arms}

    def rows_of(arm, cls=None, bank=None):
        banks = [bank] if bank else args.banks
        return [r for b in banks for r in data[arm][b].values() if cls is None or r["cls"] == cls]

    print(f"## Pooled over {len(args.banks)} synthetic banks ({len(rows_of(args.baseline))} questions per arm)\n")
    print("| arm | Rank 1 | Top 3 | Top 5 | MRR | tokens per query |")
    print("|---|---|---|---|---|---|")
    for a in arms:
        m = metrics(rows_of(a))
        print(f"| {a} | {pct(m['r1'])} | {pct(m['r3'])} | {pct(m['r5'])} | {m['mrr']:.3f} | {m['tokens']:.0f} |")

    print("\n## By question class (Rank 1 / Top 5)\n")
    classes = ["canonical", "persona", "fact", "chat"]
    print("| arm | " + " | ".join(f"{c} (n={metrics(rows_of(args.baseline, c))['n']})" for c in classes) + " |")
    print("|---|" + "---|" * len(classes))
    for a in arms:
        cells = []
        for c in classes:
            m = metrics(rows_of(a, c))
            cells.append(f"{pct(m['r1'])} / {pct(m['r5'])}")
        print(f"| {a} | " + " | ".join(cells) + " |")

    print("\n## Unanswerable questions (nothing stored answers them): canonical rows shown in the top 5\n")
    print("| arm | questions | canonical row at Rank 1 | canonical rows shown (total) |")
    print("|---|---|---|---|")
    for a in arms:
        rs = rows_of(a, "unanswerable")
        print(f"| {a} | {len(rs)} | {sum(r['top_is_canonical'] for r in rs)} | {sum(r['n_canonical'] for r in rs)} |")

    print("\n## Per bank: Rank 1 / Top 5\n")
    print("| bank | " + " | ".join(arms) + " |")
    print("|---|" + "---|" * len(arms))
    for b in args.banks:
        cells = []
        for a in arms:
            m = metrics(rows_of(a, bank=b))
            cells.append(f"{pct(m['r1'])} / {pct(m['r5'])}")
        print(f"| {pathlib.Path(b).name} | " + " | ".join(cells) + " |")

    print("\n## Paired comparison against the baseline (answerable questions)\n")
    print("| arm | Rank 1 change (95% bootstrap interval) | Top 5 change | questions better / worse by rank | tokens change |")
    print("|---|---|---|---|---|")
    for a in args.arms:
        pairs = [(data[args.baseline][b][i], data[a][b][i]) for b in args.banks for i in data[a][b] if data[a][b][i]["must"]]
        d1 = bootstrap(pairs, lambda r: 1.0 if r["rank"] == 1 else 0.0)
        d5 = bootstrap(pairs, lambda r: 1.0 if r["rank"] is not None else 0.0)

        def pos(r):
            return r["rank"] if r["rank"] else 99

        better = sum(pos(y) < pos(x) for x, y in pairs)
        worse = sum(pos(y) > pos(x) for x, y in pairs)
        tb, ta = metrics(rows_of(args.baseline))["tokens"], metrics(rows_of(a))["tokens"]
        print(f"| {a} | {100 * d1[0]:+.1f} points ({100 * d1[1]:+.1f} to {100 * d1[2]:+.1f}) | "
              f"{100 * d5[0]:+.1f} points ({100 * d5[1]:+.1f} to {100 * d5[2]:+.1f}) | {better} / {worse} | {100 * (ta - tb) / tb:+.0f}% |")

    print("\n## Default path check: does the arm return what the baseline returns?\n")
    print("`main_repeat` is the baseline run a second time: it shows the run-to-run noise floor.\n")
    for a in args.arms:
        diff = [(b, i) for b in args.banks for i in data[a][b] if data[a][b][i]["texts"] != data[args.baseline][b][i]["texts"]]
        ranks = [(b, i) for b in args.banks for i in data[a][b] if data[a][b][i]["rank"] != data[args.baseline][b][i]["rank"]]
        print(f"- `{a}` vs `{args.baseline}`: {len(diff)} of {len(rows_of(a))} result lists differ, "
              f"{len(ranks)} answerable questions change rank")


if __name__ == "__main__":
    main()
