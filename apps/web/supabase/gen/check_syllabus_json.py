#!/usr/bin/env python3
"""Check one syllabus seed JSON written from a source PDF.

  python check_syllabus_json.py <seed.json> <INDEX.json> [--pages DIR]

Checks: valid shape; every subject code is a target; semester 7; units numbered 1..n with text; for subjects whose
page is a text page (DIR/<page>.txt exists), at least 85% of each unit's words occur on that page (and the next one,
since units run over). Prints one line per subject and ends with PASS or FAIL.
"""
import json, os, re, sys

seed, index = sys.argv[1], sys.argv[2]
pages = sys.argv[sys.argv.index("--pages") + 1] if "--pages" in sys.argv else os.path.dirname(index)
S = json.load(open(seed, encoding="utf-8"))
I = json.load(open(index, encoding="utf-8"))
targets = set(I["targets"])
words = lambda s: re.findall(r"[a-z]{3,}", s.lower())
bad = 0


def page_text(p):
    out = ""
    m = re.match(r"(s\d+)-p(\d+)$", str(p))
    if not m:
        return None
    for k in (0, 1, 2):
        f = os.path.join(pages, f"{m.group(1)}-p{int(m.group(2)) + k:03d}.txt")
        if os.path.exists(f):
            out += open(f, encoding="utf-8").read() + " "
    return out if out.strip() else None


for key in ("meta", "subjects"):
    if key not in S:
        print(f"missing top-level '{key}'"); bad += 1
for s in S.get("subjects", []):
    probs = []
    if s.get("code") not in targets:
        probs.append("code not a target")
    if s.get("semester") != 7:
        probs.append("semester is not 7")
    u = s.get("units") or []
    if [x.get("no") for x in u] != list(range(1, len(u) + 1)) or not u:
        probs.append(f"units not numbered 1..n ({len(u)})")
    if any(len((x.get("text") or "").strip()) < 40 for x in u):
        probs.append("a unit has under 40 characters")
    src = page_text(s.get("page"))
    cover = None
    if src:
        pool = set(words(src))
        ws = [w for x in u for w in words(x.get("text", ""))]
        cover = sum(w in pool for w in ws) / max(1, len(ws))
        if cover < 0.85:
            probs.append(f"only {cover:.0%} of unit words are on the cited pages")
    print(f"{'OK ' if not probs else 'BAD'} {s.get('code')} units {len(u)}" + (f" words-on-page {cover:.0%}" if cover is not None else " (image page, not word-checked)") + ("" if not probs else " | " + "; ".join(probs)))
    bad += bool(probs)
done = {s.get("code") for s in S.get("subjects", [])} | {n.get("code") for n in S.get("not_found", [])}
missing = sorted(targets - done)
if missing:
    print("targets neither filled nor in not_found:", " ".join(missing)); bad += 1
print("PASS" if not bad else f"FAIL ({bad})")
sys.exit(1 if bad else 0)
