#!/usr/bin/env python3
"""Past questions as one Markdown file each, so a class rep can add or fix a paper in GitHub's web editor.

  python content/study/tools/questions_md.py export ME46051   # JSON -> packs/ME46051/questions/*.md (one time)
  python content/study/tools/questions_md.py import ME46051   # questions/*.md -> pyq-source.json + pyq-solutions.json
  python content/study/tools/questions_md.py check  ME46051   # export to a temp folder, import back, compare

A question file is YAML front matter between --- lines, then the question text as Markdown:

  ---
  id: 26-5d                # year-question+part; m26a-2 for an MST
  year: '2026'
  exam: End-sem Nov-Dec 2026
  label: Q5(d)
  marks: 7
  unit: u5                 # the unit page the question appears on
  order: 23                # position in the paper list; sol_order: position on the unit page
  solution:                # the worked answer (same fields as every other question)
    asks: ...
    steps:
      - say: 'Step I: ...'
        latex: $$...$$
    answer: ...
  check:                   # numbers the build recomputes; a wrong number fails the build
    - {name: D, py: '2/2 + 1.5/1', expect: 2.5, tol: 0.01}
  ---
  The question exactly as printed.

A file with `draft: true` (written by draft_solutions.py and not yet read by a person) is skipped by import, so
an unchecked answer never reaches the site. Import is the step publish.py runs first, so the Markdown files are
the source once a pack has a questions/ folder.
"""
import json, os, sys, tempfile, shutil
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PACKS = os.path.join(os.path.dirname(HERE), "packs")
# pyq-source.json fields kept in the front matter, in this order; "text" becomes the body
SRC_KEYS = ["id", "year", "exam", "label", "marks", "or", "slotUnit", "figure", "source", "unclear", "code", "marksNote"]
SOL_KEYS = ["topic", "kind", "repeat", "solution", "check"]


class Dumper(yaml.SafeDumper):
    pass


def _str(d, s):
    return d.represent_scalar("tag:yaml.org,2002:str", s, style="|" if "\n" in s else None)


Dumper.add_representer(str, _str)


def load(p):
    return json.load(open(p, encoding="utf-8"))


def units_of(pack):
    return sorted(d for d in os.listdir(os.path.join(pack, "units")) if os.path.isfile(os.path.join(pack, "units", d, "pyq-solutions.json")))


def export(code, out=None):
    pack = os.path.join(PACKS, code)
    out = out or os.path.join(pack, "questions")
    os.makedirs(out, exist_ok=True)
    src = load(os.path.join(pack, "pyq-source.json"))
    sols = {}
    for u in units_of(pack):
        for j, (qid, s) in enumerate(load(os.path.join(pack, "units", u, "pyq-solutions.json")).items()):
            sols[qid] = (u, s, j)
    for i, q in enumerate(src):
        fm = {k: q[k] for k in SRC_KEYS if k in q}
        fm["order"] = i
        extra = [k for k in q if k not in SRC_KEYS and k != "text"]
        for k in extra:
            fm[k] = q[k]
        if q["id"] in sols:
            u, s, j = sols[q["id"]]
            fm["unit"] = u
            fm["sol_order"] = j
            for k in s:
                fm[k] = s[k]
        body = q.get("text", "")
        with open(os.path.join(out, q["id"] + ".md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("---\n" + yaml.dump(fm, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=110) + "---\n" + body + "\n")
    return len(src)


def read_md(p):
    t = open(p, encoding="utf-8").read()
    if not t.startswith("---\n"):
        raise ValueError(f"{p}: must start with a --- line")
    end = t.index("\n---\n", 4)
    fm = yaml.safe_load(t[4:end]) or {}
    body = t[end + 5:]
    if body.endswith("\n"):
        body = body[:-1]
    return fm, body


def import_(code, src_dir=None, dest=None):
    pack = os.path.join(PACKS, code)
    src_dir = src_dir or os.path.join(pack, "questions")
    dest = dest or pack
    rows, sols, drafts, errors = [], {}, [], []
    for f in sorted(os.listdir(src_dir)):
        if not f.endswith(".md"):
            continue
        try:
            fm, body = read_md(os.path.join(src_dir, f))
        except Exception as e:
            errors.append(f"{f}: {e}"); continue
        if fm.get("draft"):
            drafts.append(f); continue
        if fm.get("id") != f[:-3]:
            errors.append(f"{f}: id '{fm.get('id')}' must match the file name"); continue
        q = {k: v for k, v in fm.items() if k not in SOL_KEYS + ["unit", "order", "sol_order", "draft"]}
        q["text"] = body
        keyed = {k: q[k] for k in SRC_KEYS if k in q}
        keyed["text"] = body
        for k in q:
            if k not in keyed:
                keyed[k] = q[k]
        order = [k for k in SRC_KEYS[:SRC_KEYS.index("slotUnit") + 1] if k in keyed] + ["text"] + [k for k in keyed if k not in SRC_KEYS[:SRC_KEYS.index("slotUnit") + 1] and k != "text"]
        rows.append((fm.get("order", 10 ** 6), {k: keyed[k] for k in order}))
        if "solution" in fm:
            u = fm.get("unit") or fm.get("slotUnit")
            sols.setdefault(u, []).append((fm.get("sol_order", fm.get("order", 10 ** 6)), fm["id"], {k: fm[k] for k in SOL_KEYS if k in fm}))
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    rows.sort(key=lambda r: r[0])
    with open(os.path.join(dest, "pyq-source.json"), "w", encoding="utf-8") as f:
        json.dump([r[1] for r in rows], f, ensure_ascii=False, indent=1)
    sols = {u: {qid: sol for _, qid, sol in sorted(v, key=lambda t: t[0])} for u, v in sols.items()}
    for u, d in sols.items():
        os.makedirs(os.path.join(dest, "units", u), exist_ok=True)
        with open(os.path.join(dest, "units", u, "pyq-solutions.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    print(f"{code}: {len(rows)} questions, {sum(len(d) for d in sols.values())} solutions" + (f", {len(drafts)} drafts skipped: {', '.join(drafts)}" if drafts else ""))
    return len(rows)


def check(code):
    pack = os.path.join(PACKS, code)
    tmp = tempfile.mkdtemp()
    try:
        export(code, os.path.join(tmp, "q"))
        import_(code, os.path.join(tmp, "q"), tmp)
        ok = load(os.path.join(tmp, "pyq-source.json")) == load(os.path.join(pack, "pyq-source.json"))
        for u in units_of(pack):
            a = load(os.path.join(pack, "units", u, "pyq-solutions.json"))
            p = os.path.join(tmp, "units", u, "pyq-solutions.json")
            b = load(p) if os.path.exists(p) else {}
            if a != b:
                ok = False
                print(f"{code} {u}: solutions differ after the round trip")
        print(f"{code}: round trip {'identical' if ok else 'DIFFERENT'}")
        return ok
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("export", "import", "check"):
        sys.exit(__doc__)
    cmd, code = sys.argv[1], sys.argv[2].upper()
    if cmd == "export":
        print(f"{code}: wrote {export(code)} question files")
    elif cmd == "import":
        import_(code)
    else:
        sys.exit(0 if check(code) else 1)
