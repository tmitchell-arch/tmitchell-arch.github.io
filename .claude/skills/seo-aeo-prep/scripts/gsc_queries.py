#!/usr/bin/env python3
"""Turn a Google Search Console query export into a content plan starting point.

Usage:
  gsc_queries.py export.zip            # the zip Search Console downloads
  gsc_queries.py Queries.csv           # or the Queries.csv inside it
  gsc_queries.py Queries.csv --all     # keep every query, not just question-style ones
  gsc_queries.py Queries.csv --brand "mitchell strategies,mitchell"

Prints markdown: tagged queries sorted by impressions, plus "quick wins"
(ranking 5-20 with real impressions). Grouping into topics is done by Claude
from this output; see references/content-plan.md.
"""
import argparse
import csv
import io
import re
import sys
import zipfile

# Same idea as the regex you paste into Search Console > Query > Custom (regex).
QUESTION_RE = re.compile(
    r"^(who|what|where|when|why|how|which|is|are|can|does|do|should|will|best|top)\b"
    r"|\bvs\.?\b|\bversus\b|\bnear me\b|\bcost\b|\bprice\b|\bpricing\b|\bhow much\b"
    r"|\bcompare\b|\breview(s)?\b|\balternative(s)?\b",
    re.I,
)

INTENTS = [
    ("cost", r"\b(cost|price|pricing|how much|cheap|affordable|budget)\b"),
    ("compare", r"\b(vs\.?|versus|compare|comparison|alternative|or)\b"),
    ("best/local", r"\b(best|top|near me)\b"),
    ("how-to", r"^(how|what|why|when|where|who|which|can|should|is|are|does|do)\b"),
    ("reviews", r"\breviews?\b"),
]


def load(path):
    if path.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if n.lower().startswith("queries")), None)
            if not name:
                sys.exit("No Queries.csv in the zip. Export from Performance > Search results.")
            text = z.read(name).decode("utf-8-sig")
    else:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        keys = {k.lower().strip(): v for k, v in r.items() if k}
        q = keys.get("top queries") or keys.get("query") or keys.get("queries")
        if not q:
            continue
        num = lambda k, d="0": float(str(keys.get(k, d)).replace("%", "").replace(",", "") or 0)
        rows.append({
            "q": q.strip(),
            "clicks": int(num("clicks")),
            "impr": int(num("impressions")),
            "ctr": num("ctr"),
            "pos": num("position"),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("export")
    ap.add_argument("--all", action="store_true", help="Keep all queries, not just questions")
    ap.add_argument("--brand", default="", help="Comma-separated brand terms to drop")
    ap.add_argument("--top", type=int, default=150)
    args = ap.parse_args()

    rows = load(args.export)
    total = len(rows)
    brand = [b.strip().lower() for b in args.brand.split(",") if b.strip()]
    if brand:
        rows = [r for r in rows if not any(b in r["q"].lower() for b in brand)]
    if not args.all:
        rows = [r for r in rows if QUESTION_RE.search(r["q"])]
    for r in rows:
        r["tags"] = [name for name, pat in INTENTS if re.search(pat, r["q"], re.I)] or ["other"]
    rows.sort(key=lambda r: r["impr"], reverse=True)

    print("# Search Console query review\n")
    print(f"{total} queries in export, {len(rows)} kept"
          + ("" if args.all else " (question, comparison, cost, local)")
          + (f", brand terms removed: {', '.join(brand)}" if brand else "") + ".\n")

    wins = [r for r in rows if 5 <= r["pos"] <= 20 and r["impr"] >= 20]
    if wins:
        print("## Quick wins\n")
        print("Already ranking on page 1 or 2. A dedicated page or a better answer section can push these up.\n")
        print("| Query | Impr | Clicks | Pos |\n|---|---:|---:|---:|")
        for r in wins[:25]:
            print(f"| {r['q']} | {r['impr']} | {r['clicks']} | {r['pos']:.1f} |")
        print()

    print("## All kept queries by impressions\n")
    print("| Query | Intent | Impr | Clicks | CTR | Pos |\n|---|---|---:|---:|---:|---:|")
    for r in rows[: args.top]:
        print(f"| {r['q']} | {', '.join(r['tags'])} | {r['impr']} | {r['clicks']} | {r['ctr']:.1f}% | {r['pos']:.1f} |")
    if len(rows) > args.top:
        print(f"\n{len(rows) - args.top} more not shown. Use --top to see them.")


if __name__ == "__main__":
    main()
