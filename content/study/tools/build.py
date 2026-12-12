#!/usr/bin/env python3
"""Validate, merge and numerically check the ME46018 course data.

  python tools/build.py            # all units
  python tools/build.py u3         # one unit
  python tools/build.py --quiet
  python tools/build.py --pack ME46018   # read packs/ME46018, write packs/ME46018/built

Reads  site/data/src/uN/{unit.json, topic-*.json, pyq-solutions.json}, src/pyq-source.json
Writes site/data/uN.js, site/data/report.json
Exit code 0 only when there are no errors. Warnings do not fail the build.
"""
import json, math, os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)            # college/auto
SITE = os.path.join(ROOT, "site")
PACKS = os.path.join(ROOT, "packs")


def _opt(name):
    """--name VALUE or --name=VALUE; returns None when absent."""
    a = sys.argv[1:]
    for i, x in enumerate(a):
        if x == name and i + 1 < len(a):
            return a[i + 1]
        if x.startswith(name + "="):
            return x.split("=", 1)[1]
    return None


def _default_pack():
    if os.path.isdir(PACKS):
        found = [d for d in sorted(os.listdir(PACKS)) if os.path.isfile(os.path.join(PACKS, d, "course.json"))]
        if len(found) == 1:
            return found[0]
    return None


PACK_NAME = _opt("--pack")
EXPLICIT_PACK = PACK_NAME is not None
PACK_NAME = PACK_NAME or _default_pack()
PACK = os.path.join(PACKS, PACK_NAME) if PACK_NAME else None

if PACK and os.path.isfile(os.path.join(PACK, "units", "u1", "unit.json")):
    # pack layout
    SRC = os.path.join(PACK, "units")
    PYQ_PATH = os.path.join(PACK, "pyq-source.json")
    # an explicit --pack writes into the pack; with no --pack the live site/data is still the output
    OUT = os.path.join(PACK, "built") if EXPLICIT_PACK else os.path.join(SITE, "data")

    def book_path(u):
        return os.path.join(SRC, u, "book-numericals.json")
else:
    # legacy layout (before packs/)
    SRC = os.path.join(SITE, "data", "src")
    PYQ_PATH = os.path.join(ROOT, "src", "pyq-source.json")
    OUT = os.path.join(SITE, "data")

    def book_path(u):
        return os.path.join(SRC, f"book-numericals-{u}.json")

UNITS = ["u1", "u2", "u3", "u4", "u5"]
PDF_KEYS = {"lab", "notes", "scan", "heisler", "course", "gillespie", "syllabus"}
if PACK and os.path.isfile(os.path.join(PACK, "course.json")):
    _c = json.load(open(os.path.join(PACK, "course.json"), encoding="utf-8"))
    if _c.get("units"):
        UNITS = [x["id"] for x in _c["units"]]
    if (_c.get("resources") or {}).get("pdfs"):
        PDF_KEYS = set(_c["resources"]["pdfs"].keys())
NS = {k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "atan", "asin", "acos", "radians", "degrees", "pi", "log", "log10", "exp", "atan2", "fabs")}
NS["abs"] = abs; NS["min"] = min; NS["max"] = max; NS["round"] = round; NS["pow"] = pow

errors, warns, stats = [], [], {"checks": 0, "checks_failed": 0}
TOPICS_ONLY = "--topics-only" in sys.argv
ALL_TOPIC_IDS = set()


def prescan_topics():
    for tf in glob.glob(os.path.join(SRC, "u*", "topic-*.json")):
        try:
            ALL_TOPIC_IDS.add(json.load(open(tf, encoding="utf-8")).get("id"))
        except Exception:
            pass



def err(unit, where, msg):
    errors.append(f"[{unit}] {where}: {msg}")


def warn(unit, where, msg):
    warns.append(f"[{unit}] {where}: {msg}")


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError as e:
        errors.append(f"{os.path.relpath(path, ROOT)}: invalid JSON: {e}")
        return None


CTRL = re.compile(r"[\x00-\x08\x0b-\x1f]|[\t\n\r\f]")


def lint_strings(unit, where, obj, path=""):
    """Control characters in a string almost always mean a single-backslash LaTeX slip (\\times -> tab)."""
    if isinstance(obj, str):
        if CTRL.search(obj):
            bad = CTRL.search(obj).group(0)
            err(unit, where + path, f"control character {bad!r} in string (unescaped LaTeX backslash?): {obj[:70]!r}")
        if obj.count("$") % 2:
            warn(unit, where + path, f"odd number of $ delimiters: {obj[:70]!r}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            lint_strings(unit, where, v, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            lint_strings(unit, where, v, f"{path}.{k}")


def run_checks(unit, where, checks):
    if not checks:
        return 0
    n = 0
    for c in checks:
        stats["checks"] += 1
        n += 1
        try:
            val = eval(c["py"], {"__builtins__": {}}, NS)
            exp = float(c["expect"])
            tol = float(c.get("tol", 0.01))
            if abs(float(val) - exp) > tol:
                stats["checks_failed"] += 1
                err(unit, where, f"check '{c.get('name','?')}' computed {val:.6g}, expected {exp:.6g} (tol {tol}) from `{c['py']}`")
        except Exception as e:  # noqa
            stats["checks_failed"] += 1
            err(unit, where, f"check '{c.get('name','?')}' failed to evaluate `{c.get('py')}`: {e}")
    return n


def need(unit, where, d, keys):
    for k in keys:
        if k not in d or d[k] in (None, "", []):
            err(unit, where, f"missing required '{k}'")


def build_unit(u, pyq_source, all_fig_ids, catalog_files):
    base = os.path.join(SRC, u)
    if not os.path.isdir(base):
        warn(u, "src", "no source folder yet; skipped")
        return None
    meta = load_json(os.path.join(base, "unit.json"))
    if TOPICS_ONLY:
        meta = meta or {"id": u, "topicOrder": []}
    elif meta is None:
        err(u, "unit.json", "missing or invalid")
        return None
    if not TOPICS_ONLY:
        lint_strings(u, "unit.json", meta)
        need(u, "unit.json", meta, ["id", "no", "title", "syllabus", "blurb", "weight", "topicOrder", "numericalTypes", "revision"])
        rev = meta.get("revision", {})
        for k in ("formulas", "definitions", "mustDraw", "twoMarkers", "sevenMarkers", "checklist"):
            if not rev.get(k):
                err(u, "unit.json.revision", f"'{k}' is empty")
    topics = []
    seen_fig, seen_ids = set(), set()
    for tf in sorted(glob.glob(os.path.join(base, "topic-*.json")), key=lambda p: int(re.search(r"topic-(\d+)", p).group(1))):
        tn = os.path.basename(tf)
        t = load_json(tf)
        if t is None:
            continue
        lint_strings(u, tn, t)
        need(u, tn, t, ["id", "unit", "order", "title", "priority", "intro", "beginner", "definitions", "exam", "recall", "summary"])
        if not isinstance(t.get("figures"), list):
            err(u, tn, "missing required 'figures' (a list, may be empty)")
        if t.get("unit") != u:
            err(u, tn, f"unit field is {t.get('unit')!r}")
        if t.get("priority") not in ("high", "medium", "low"):
            err(u, tn, "priority must be high|medium|low")
        if t.get("id") in seen_ids:
            err(u, tn, f"duplicate topic id {t['id']}")
        seen_ids.add(t.get("id"))
        if len(t.get("beginner", [])) < 2:
            err(u, tn, "needs >= 2 beginner blocks")
        for k in ("dense", "book", "simple", "real"):
            if not t.get("definitions", {}).get(k):
                err(u, tn, f"definitions.{k} missing")
        s = t.get("summary", {})
        if len(s.get("takeaways", [])) != 5:
            err(u, tn, f"summary.takeaways must be exactly 5 (has {len(s.get('takeaways', []))})")
        for fg in t.get("figures", []):
            fid = fg.get("id")
            if fid in all_fig_ids or fid in seen_fig:
                err(u, tn, f"duplicate figure id {fid}")
            seen_fig.add(fid)
            need(u, f"{tn}.figure {fid}", fg, ["kind", "alt", "caption", "explain"])
            if fg.get("kind") == "img":
                p = os.path.join(SITE, fg.get("src", ""))
                if not os.path.isfile(p) and PACK:  # GS27: each pack keeps its own images in extra/img
                    p = os.path.join(PACK, "extra", fg.get("src", ""))
                if not os.path.isfile(p):
                    err(u, f"{tn}.figure {fid}", f"image file not found: {fg.get('src')}")
            elif fg.get("kind") == "svg":
                if "<svg" not in fg.get("svg", ""):
                    err(u, f"{tn}.figure {fid}", "svg missing")
            else:
                err(u, f"{tn}.figure {fid}", "kind must be img|svg")
        for gi, g in enumerate(t.get("gallery", [])):
            gw = f"{tn}.gallery[{gi}]"
            need(u, gw, g, ["id", "concept", "search"])
            for it in g.get("items", []):
                need(u, gw + ".item", it, ["file", "alt", "caption", "credit"])
                if not os.path.isfile(os.path.join(SITE, it.get("file", ""))) and not (PACK and os.path.isfile(os.path.join(PACK, "extra", it.get("file", "")))):
                    err(u, gw, f"gallery image not found: {it.get('file')}")
                cr = it.get("credit", {})
                for k in ("title", "author", "license", "url"):
                    if not cr.get(k):
                        err(u, gw, f"credit.{k} missing for {it.get('file')}")
                if not re.search(r"(?i)^(cc0|public domain|pd|cc[ -]by(-sa)? ?[0-9.]*)", str(cr.get("license", "")).strip()):
                    err(u, gw, f"license not allowed (need CC0, public domain, CC BY or CC BY-SA): {cr.get('license')!r} for {it.get('file')}")
        for sec in ("examples",):
            for ex in t.get(sec, []):
                w = f"{tn}.example {ex.get('id')}"
                need(u, w, ex, ["id", "level", "question", "steps", "answer", "check"])
                if ex.get("level") not in ("easy", "exam"):
                    err(u, w, "level must be easy|exam")
                run_checks(u, w, ex.get("check"))
        rc = t.get("recall", {})
        for q in rc.get("numerical", []):
            w = f"{tn}.numerical {q.get('id')}"
            need(u, w, q, ["id", "marks", "question", "steps", "answer", "check"])
            run_checks(u, w, q.get("check"))
        for q in rc.get("mcq", []):
            w = f"{tn}.mcq {q.get('id')}"
            if len(q.get("options", [])) != 4 or not isinstance(q.get("answer"), int) or not (0 <= q["answer"] < 4):
                err(u, w, "mcq needs 4 options and answer index 0-3")
            if len(q.get("why", [])) != 4:
                err(u, w, "mcq needs 4 'why' explanations")
        for q in rc.get("short", []):
            need(u, f"{tn}.short {q.get('id')}", q, ["id", "marks", "q", "a"])
        if len(rc.get("short", [])) < 3:
            err(u, tn, "recall.short needs >= 3")
        if len(rc.get("mcq", [])) < 3:
            err(u, tn, "recall.mcq needs >= 3")
        for r in t.get("resources", {}).get("pdf", []):
            if r.get("key") not in PDF_KEYS:
                err(u, tn, f"unknown pdf key {r.get('key')}")
        topics.append(t)
    all_fig_ids |= seen_fig
    topic_ids = [t["id"] for t in topics]
    if TOPICS_ONLY:
        return {"topics": topics, "pyqs": []}
    for tid in meta.get("topicOrder", []):
        if tid not in topic_ids:
            err(u, "unit.json", f"topicOrder references missing topic {tid}")
    for tid in topic_ids:
        if tid not in meta.get("topicOrder", []):
            warn(u, "unit.json", f"topic {tid} not in topicOrder")
    # figure refs in revision/summary
    for t in topics:
        for fid in t.get("summary", {}).get("mustDraw", []):
            if fid not in seen_fig and fid not in all_fig_ids:
                warn(u, t["id"], f"summary.mustDraw refs unknown figure {fid}")
    # PYQs
    sols = load_json(os.path.join(base, "pyq-solutions.json")) or {}
    lint_strings(u, "pyq-solutions.json", sols)
    pyqs = []
    mine = [p for p in pyq_source if (sols.get(p["id"], {}).get("topic", "").startswith(u + "-")) or (p["id"] not in sols and p["slotUnit"] == u)]
    # also include sols for ids authored here whose source slot is another unit
    ids_here = set(p["id"] for p in mine)
    src_by_id = {p["id"]: p for p in pyq_source}
    for pid in sols:
        if pid not in src_by_id:
            err(u, "pyq-solutions.json", f"unknown PYQ id {pid} (not in src/pyq-source.json)")
    for p in pyq_source:
        if p["slotUnit"] == u and p["id"] not in sols:
            err(u, "pyq-solutions.json", f"PYQ {p['id']} ({p['label']} {p['year']}) has no solution entry")
    for pid, s in sols.items():
        p = src_by_id.get(pid)
        if not p:
            continue
        w = f"pyq {pid}"
        need(u, w, s, ["topic", "kind", "repeat", "solution"])
        sol = s.get("solution", {})
        need(u, w + ".solution", sol, ["why", "steps", "answer", "checklist"])
        if s.get("topic") not in ALL_TOPIC_IDS and s.get("topic") not in topic_ids:
            err(u, w, f"topic {s.get('topic')!r} is not an existing topic id in any unit")
        elif s.get("topic") not in topic_ids:
            warn(u, w, f"topic {s.get('topic')} belongs to another unit (cross-reference)")
        rp = s.get("repeat", {})
        if rp.get("type") not in ("none", "exact", "concept", "extension"):
            err(u, w, "repeat.type must be none|exact|concept|extension")
        elif rp["type"] in ("exact", "concept") and not rp.get("of"):
            err(u, w, "exact/concept repeat needs repeat.of")
        if s.get("kind") in ("numerical", "mixed") and not s.get("check"):
            err(u, w, "numerical PYQ needs check[]")
        if "text" in s:
            err(u, w, "do not author 'text'; wording is injected from pyq-source.json")
        if not sol.get("figures") and not sol.get("figureHint") and s.get("kind") in ("sketch", "mixed"):
            warn(u, w, "sketch/mixed PYQ has neither figures[] nor figureHint")
        for fid in sol.get("figures", []):
            if fid not in seen_fig and fid not in all_fig_ids:
                warn(u, w, f"figure ref {fid} not defined yet")
        run_checks(u, w, s.get("check"))
        pyqs.append({**p, **{k: s[k] for k in ("topic", "kind", "repeat", "solution")}, "check": s.get("check", [])})
    # topic -> pyqRefs sanity
    pyq_ids = {p["id"] for p in pyqs}
    for t in topics:
        for r in t.get("pyqRefs", []):
            if r not in src_by_id:
                err(u, t["id"], f"pyqRefs unknown id {r}")
    data = dict(meta)
    data["topics"] = topics
    data["pyqs"] = pyqs
    bn = load_json(book_path(u))
    if bn:
        data["bookNumericals"] = bn
    return data


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-") and a != PACK_NAME]
    quiet = "--quiet" in sys.argv
    units = args or UNITS
    pyq_source = load_json(PYQ_PATH) or []
    if not pyq_source:
        errors.append("pyq-source.json missing")
    prescan_topics()
    all_fig_ids, report = set(), {}
    os.makedirs(OUT, exist_ok=True)
    for u in units:
        before = len(errors)
        data = build_unit(u, pyq_source, all_fig_ids, set())
        if data is not None and TOPICS_ONLY:
            report[u] = {"topics_only": True, "topics": len(data["topics"]), "errors": len(errors) - before}
            continue
        if data is None:
            report[u] = {"built": False, "errors": len(errors) - before}
            continue
        js = "window.UNITS = window.UNITS || {};\nwindow.UNITS[%s] = %s;\n" % (json.dumps(u), json.dumps(data, ensure_ascii=False))
        # only write when this unit has no errors, so a half-finished unit never ships a broken page
        ok = len(errors) == before
        if ok and not TOPICS_ONLY:
            with open(os.path.join(OUT, f"{u}.js"), "w", encoding="utf-8") as f:
                f.write(js)
        report[u] = {"built": ok, "errors": len(errors) - before, "topics": len(data["topics"]), "pyqs": len(data["pyqs"]),
                     "examples": sum(len(t.get("examples", [])) for t in data["topics"]),
                     "figures": sum(len(t.get("figures", [])) for t in data["topics"])}
    rep = {"report": report, "stats": stats, "errors": errors, "warnings": warns}
    with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, ensure_ascii=False)
    if not quiet:
        for u, r in report.items():
            print(u, r)
        print(f"numerical checks: {stats['checks']} run, {stats['checks_failed']} failed")
        for w in warns[:40]:
            print("WARN", w)
        for e in errors[:80]:
            print("ERROR", e)
        if len(errors) > 80:
            print(f"... {len(errors)-80} more errors, see site/data/report.json")
    print("BUILD", "FAILED" if errors else "OK", f"({len(errors)} errors, {len(warns)} warnings)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
