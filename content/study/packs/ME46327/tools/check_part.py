"""Validate one pyq-solutions JSON file against the pack rules, without the full build.

  python tools/check_part.py units/u2/pyq-solutions.json 22-2a 23-2a ...   (ids this file must contain)

Checks: valid JSON, required keys, no control characters (single-backslash LaTeX), even $ count,
every check[].py evaluates to expect within tol, numerical/mixed entries have check[], and the key numbers in
ref-answers.json for that id appear somewhere in the entry (rounded to 2 decimals) as a soft warning.
Exit 0 only when there are no errors.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
NS = {k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "atan", "asin", "acos", "radians", "degrees", "pi", "log", "log10", "exp", "atan2", "fabs")}
NS.update(abs=abs, min=min, max=max, round=round, pow=pow)
CTRL = re.compile(r"[\x00-\x08\x0b-\x1f]")
TOPICS = {"u1-t1", "u1-t2", "u1-t3", "u2-t1", "u2-t2", "u2-t3", "u2-t4", "u3-t1", "u3-t2", "u4-t1", "u4-t2", "u5-t1", "u5-t2", "u5-t3", "u5-t4"}

path = sys.argv[1]
want = sys.argv[2:]
errs, warns, n_checks = [], [], 0
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as e:
    print("ERROR invalid JSON:", e); sys.exit(1)
ref = json.load(open(os.path.join(PACK, "ref-answers.json"), encoding="utf-8"))


def walk(o, where):
    if isinstance(o, str):
        if CTRL.search(o):
            errs.append(f"{where}: control character (single backslash?) in {o[:60]!r}")
        if o.count("$") % 2:
            warns.append(f"{where}: odd number of $ in {o[:60]!r}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f"{where}[{i}]")
    elif isinstance(o, dict):
        for k, v in o.items():
            walk(v, f"{where}.{k}")


for qid in want:
    if qid not in data:
        errs.append(f"missing entry {qid}")
for qid, e in data.items():
    walk(e, qid)
    if e.get("topic") not in TOPICS:
        errs.append(f"{qid}: topic {e.get('topic')!r} not a valid topic id")
    if e.get("kind") not in ("numerical", "theory", "mixed", "derivation"):
        errs.append(f"{qid}: kind must be numerical|theory|mixed")
    rp = e.get("repeat") or {}
    if rp.get("type") not in ("none", "exact", "concept", "extension"):
        errs.append(f"{qid}: repeat.type invalid")
    if rp.get("type") in ("exact", "concept") and not rp.get("of"):
        errs.append(f"{qid}: repeat.of missing")
    s = e.get("solution") or {}
    for k in ("asks", "why", "steps", "answer", "checklist"):
        if not s.get(k):
            errs.append(f"{qid}: solution.{k} missing")
    if "text" in e:
        errs.append(f"{qid}: do not author 'text'")
    if e.get("kind") in ("numerical", "mixed") and not e.get("check"):
        errs.append(f"{qid}: numerical/mixed needs check[]")
    for c in e.get("check", []):
        n_checks += 1
        try:
            v = eval(c["py"], {"__builtins__": {}}, NS)
            if abs(v - c["expect"]) > c.get("tol", 1e-6):
                errs.append(f"{qid}: check {c.get('name')} gives {v:.6g}, expect {c['expect']} (tol {c.get('tol')}) from `{c['py']}`")
        except Exception as ex:
            errs.append(f"{qid}: check {c.get('name')} failed to eval `{c.get('py')}`: {ex}")
    if qid in ref:
        blob = json.dumps(e)
        nums = []
        def grab(o):
            if isinstance(o, (int, float)) and not isinstance(o, bool):
                nums.append(o)
            elif isinstance(o, list):
                [grab(x) for x in o]
            elif isinstance(o, dict):
                [grab(x) for x in o.values()]
        grab(ref[qid])
        miss = []
        for x in nums:
            if abs(x) < 1e-9 or float(x).is_integer() and abs(x) < 10:
                continue
            cands = {f"{x:.2f}", f"{x:.3f}", f"{x:.4f}", f"{round(x, 2):g}", f"{round(x, 3):g}"}
            if not any(c in blob for c in cands):
                miss.append(round(x, 4))
        if miss:
            warns.append(f"{qid}: reference numbers not found in the entry (check you used them): {miss[:12]}")

for w in warns:
    print("WARN", w)
for e in errs:
    print("ERROR", e)
print(f"{path}: {len(data)} entries, {n_checks} checks, {len(errs)} errors, {len(warns)} warnings")
sys.exit(1 if errs else 0)
