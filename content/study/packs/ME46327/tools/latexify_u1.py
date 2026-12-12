"""Convert plain-text maths in packs/ME46327/units/u1/pyq-solutions.json to inline LaTeX ($...$).

Scope: every string leaf under each item's "solution" object. The keys check, repeat, topic and
kind are never touched, and text already inside $...$, $$...$$ or `code` is left as it is.
Formatting only: the script refuses to write if any string's sequence of numbers changes, if a
string ends up with an odd number of $, or if anything outside "solution" changes.

  python packs/ME46327/tools/latexify_u1.py                  rewrite the JSON in place
  python packs/ME46327/tools/latexify_u1.py --dry            verify only, write nothing
  python packs/ME46327/tools/latexify_u1.py --dry --show X   also dump old/new pairs to file X

How it works: plain text is split into tokens. Single-letter variables, subscripted names
(x1, sigma_i), Greek names, A^T / P^-1 style superscripts, numbers and operators can form a
math run. English words break a run. A run is wrapped in $...$ only if it contains a variable,
a norm, a root, an "=" next to a number, a times/dot sign, a bracket matrix or a tuple.
Exact phrases that the tokenizer cannot read (for example "sqrt(eigenvalue of A^T A)") are
handled first by PRE.
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), "units", "u1", "pyq-solutions.json")
SKIP_KEYS = {"check", "repeat", "topic", "kind"}

GREEK = {
    "lambda": r"\lambda", "sigma": r"\sigma", "Sigma": r"\Sigma", "beta": r"\beta",
    "alpha": r"\alpha", "theta": r"\theta", "mu": r"\mu", "pi": r"\pi", "chi": r"\chi",
    "kappa": r"\kappa", "rho": r"\rho",
}
FUNCS = {
    "det": r"\det", "trace": r"\operatorname{trace}", "rank": r"\operatorname{rank}",
    "diag": r"\operatorname{diag}",
}
MULTI = {"Ax", "Ab", "Ay", "Bx", "XY", "PD", "PDP", "ad", "bc", "pt", "qs", "rt", "qu", "pu", "rs"}
ARTICLE_NEXT = {"negative", "set", "unit", "grey"}  # "A" followed by these is the article
NOT_VARS = {"Q"}  # Q1, Q3 are question labels, not variables

# Exact phrases the tokenizer cannot read. Applied first; output is finished LaTeX.
PRE = [
    ("sigma_i = sqrt(eigenvalue of A^T A), always >= 0.",
     r"$\sigma_i = \sqrt{\text{eigenvalue of } A^TA}$, always $\geq 0$."),
    ("sigma_i = sqrt(eigenvalue of B^T B).",
     r"$\sigma_i = \sqrt{\text{eigenvalue of } B^TB}$."),
    ("sigma_i = square root of the eigenvalues of A^T A",
     r"$\sigma_i = \text{square root of the eigenvalues of } A^TA$"),
    ("Ax_hat", r"$A\hat{x}$"),
    ("y_hat = X beta_hat", r"$\hat{y} = X\hat{\beta}$"),
]
# Regex pre-rules on plain text. m x n is a size, not a variable x.
PRE_RE = [
    (re.compile(r"\b([mn]) x ([mn])\b"), lambda m: "$" + m.group(1) + r"\times " + m.group(2) + "$"),
    (re.compile(r"(\d)x(\d)"), lambda m: m.group(1) + " x " + m.group(2)),
    (re.compile(r"\bsqrt (\d+)"), lambda m: "sqrt" + m.group(1)),
]

SPLIT = re.compile(r"(\$\$[\s\S]*?\$\$|\$[^$\n]*\$|`[^`]*`)")
TOK = re.compile(r"""
    (?P<norm>\|\|[^|]+?\|\|)
  | (?P<sqrtp>sqrt\([^()]*\))
  | (?P<dots>\.\.\.)
  | (?P<sup>\^(?:-?\d+|T|\+|\{[^}]*\}))
  | (?P<num>\d+(?:\.\d+)?)
  | (?P<word>[A-Za-z][A-Za-z0-9]*(?:_(?:\{[^}]*\}|[A-Za-z0-9]+))?(?:'[A-Za-z]+)?)
  | (?P<ge>>=)
  | (?P<le><=)
  | (?P<op>[=+\-*/()\[\],.<>|])
  | (?P<ws>\s+)
  | (?P<other>[\s\S])
""", re.X)

PH_IE, PH_EG = "", ""  # placeholders so "i.e." and "e.g." are not read as maths
FRONT_TRIM = {",", "+", "/", r"\cdot", r"\times", r"\geq", r"\leq", "<", ">", r"\dots"}
BACK_TRIM = {",", "+", "-", "/", r"\cdot", r"\times", r"\geq", r"\leq", "<", ">", r"\dots"}


class It:
    def __init__(self, k, tex, raw, fn=False):
        self.k = k      # M math name/func/norm, N number, O operator, W space, P possible dot,
        self.tex = tex  # E English word, B break char
        self.raw = raw
        self.fn = fn    # root or norm, used for the times-sign decision


def sub_tex(digits, sub):
    if digits:
        return "_" + digits if len(digits) == 1 else "_{" + digits + "}"
    if sub:
        s = sub[1:]
        if s.startswith("{"):
            return "_" + s
        return "_" + s if len(s) == 1 else "_{" + s + "}"
    return ""


def classify(raw, s, st, en):
    if "'" in raw:
        return It("E", raw, raw)
    m = re.fullmatch(r"([A-Za-z]+)(\d*)((?:_(?:\{[^}]*\}|[A-Za-z0-9]+))?)", raw)
    if not m:
        return It("E", raw, raw)
    name, digits, sub = m.groups()
    rest = s[en:]
    prev_c = s[st - 1] if st > 0 else ""
    next_c = s[en] if en < len(s) else ""
    if name == "sqrt" and digits:
        return It("M", r"\sqrt{" + digits + "}", raw, True)
    if name in GREEK:
        return It("M", GREEK[name] + sub_tex(digits, sub), raw)
    if name in FUNCS:
        ok = (name == "det"
              or (name == "trace" and re.match(r"\s*(=|\()", rest))
              or (name in ("rank", "diag") and rest.startswith("(")))
        return It("M", FUNCS[name], raw, True) if ok else It("E", raw, raw)
    if name in MULTI and not digits and not sub:
        return It("M", name, raw)
    if len(name) == 1 and name not in NOT_VARS:
        if name == "a":
            ok = (prev_c in "([,+-=/*" and next_c in "+-=,/)]*"
                  and not (prev_c == "(" and next_c == ")"))
            return It("M", "a" + sub_tex(digits, sub), raw) if ok else It("E", raw, raw)
        if name == "A" and not digits and not sub:
            mm = re.match(r"\s+([A-Za-z]+)", rest)
            if mm and mm.group(1) in ARTICLE_NEXT:
                return It("E", raw, raw)
        return It("M", name + sub_tex(digits, sub), raw)
    return It("E", raw, raw)


def build(s):
    items = []
    for m in TOK.finditer(s):
        kind, raw = m.lastgroup, m.group(0)
        if kind == "norm":
            items.append(It("M", r"\lVert " + tex_of(raw[2:-2]) + r"\rVert", raw, True))
        elif kind == "sqrtp":
            items.append(It("M", r"\sqrt{" + tex_of(raw[5:-1]) + "}", raw, True))
        elif kind == "dots":
            items.append(It("O", r"\dots", raw))
        elif kind == "sup":
            v = raw[1:]
            if v == "T" or re.fullmatch(r"\d", v):
                tex = "^" + v
            elif v.startswith("{"):
                tex = "^" + v
            else:
                tex = "^{" + v + "}"
            items.append(It("M", tex, raw))
        elif kind == "num":
            items.append(It("N", raw, raw))
        elif kind == "word":
            items.append(classify(raw, s, m.start(), m.end()))
        elif kind == "ge":
            items.append(It("O", r"\geq", raw))
        elif kind == "le":
            items.append(It("O", r"\leq", raw))
        elif kind == "op":
            if raw == "*":
                items.append(It("O", r"\cdot", raw))
            elif raw == ".":
                items.append(It("P", ".", raw))
            else:
                items.append(It("O", raw, raw))
        elif kind == "ws":
            items.append(It("W", raw, raw))
        else:
            items.append(It("B", raw, raw))
    return items


def neighbours(items, i):
    p = i - 1
    while p >= 0 and items[p].k == "W":
        p -= 1
    q = i + 1
    while q < len(items) and items[q].k == "W":
        q += 1
    return (items[p] if p >= 0 else None), (items[q] if q < len(items) else None)


def resolve(items):
    # a dot between two operands is a dot product; a sentence full stop is a break
    for i, it in enumerate(items):
        if it.k == "P":
            left, right = neighbours(items, i)
            lok = left is not None and (left.k in ("M", "N") or (left.k == "O" and left.tex == ")"))
            rok = right is not None and (right.k in ("M", "N") or (right.k == "O" and right.tex == "("))
            # "v1 . v2" (spaces both sides) and "c1.c2" (none) are dot products;
            # "72). x2" (space after only) is a sentence full stop
            spaced_before = i > 0 and items[i - 1].k == "W"
            spaced_after = i + 1 < len(items) and items[i + 1].k == "W"
            if lok and rok and spaced_before == spaced_after:
                it.k, it.tex = "O", r"\cdot"
            else:
                it.k = "B"
    # "x" between two operands is a times sign, otherwise it is the variable x
    for i, it in enumerate(items):
        if it.k == "M" and it.raw == "x":
            left, right = neighbours(items, i)
            lok = left is not None and (left.k == "N" or (left.k == "O" and left.tex == ")") or left.fn)
            rok = right is not None and (right.k == "N" or (right.k == "O" and right.tex == "(") or right.fn)
            if lok and rok:
                it.k, it.tex = "O", r"\times"


def tex_of(s):
    items = build(s)
    resolve(items)
    return join_tex([it.raw if it.k in ("W", "E", "B") else it.tex for it in items])


def qualifies(run):
    if any(it.k == "M" for it in run):
        return True
    texs = {it.tex for it in run if it.k == "O"}
    has_num = any(it.k == "N" for it in run)
    if has_num and texs & {"=", r"\times", r"\cdot", r"\geq", r"\leq", "<", ">"}:
        return True
    if "[" in texs:
        return True
    if "(" in texs and "," in texs and has_num:
        return True
    return False


def emit_run(run):
    lo, hi = 0, len(run)
    changed = True
    while changed:
        changed = False
        while lo < hi and run[lo].k == "W":
            lo += 1
            changed = True
        while hi > lo and run[hi - 1].k == "W":
            hi -= 1
            changed = True
        if lo >= hi:
            break
        seg = run[lo:hi]
        opens = sum(1 for x in seg if x.k == "O" and x.tex == "(")
        closes = sum(1 for x in seg if x.k == "O" and x.tex == ")")
        f, b = seg[0], seg[-1]
        nxt = seg[1] if len(seg) > 1 else None
        if f.k == "O" and (f.tex in FRONT_TRIM or f.tex == ")"
                           or (f.tex == "-" and not (nxt is not None and (nxt.k == "N" or nxt.tex == "(")))
                           or (f.tex == "(" and opens > closes)):
            lo += 1
            changed = True
            continue
        if b.k == "O" and (b.tex in BACK_TRIM or b.tex == "(" or (b.tex == ")" and closes > opens)):
            hi -= 1
            changed = True
            continue
    seg = run[lo:hi]
    prefix = "".join(x.raw for x in run[:lo])
    suffix = "".join(x.raw for x in run[hi:])
    if not seg or not qualifies(seg):
        return "".join(x.raw for x in run)
    body = join_tex([x.raw if x.k == "W" else x.tex for x in seg])
    return prefix + "$" + body + "$" + suffix


def join_tex(parts):
    # a LaTeX command must not run into a following letter: "\cdot" + "c1" -> "\cdot c_1"
    out = ""
    for t in parts:
        if out and re.search(r"\\[A-Za-z]+$", out) and t[:1].isalpha():
            out += " "
        out += t
    return out


def emit(items):
    out = []
    i, n = 0, len(items)
    while i < n:
        if items[i].k in ("M", "N", "O", "W"):
            j = i
            while j < n and items[j].k in ("M", "N", "O", "W"):
                j += 1
            out.append(emit_run(items[i:j]))
            i = j
        else:
            out.append(items[i].raw)
            i += 1
    return "".join(out)


def tokenize_convert(p):
    p = p.replace("i.e.", PH_IE).replace("e.g.", PH_EG)
    items = build(p)
    resolve(items)
    res = emit(items)
    return res.replace(PH_IE, "i.e.").replace(PH_EG, "e.g.")


def convert_plain(t):
    for lit, rep in PRE:
        t = t.replace(lit, rep)
    for pat, fn in PRE_RE:
        t = pat.sub(fn, t)
    parts = SPLIT.split(t)
    return "".join(p if i % 2 else tokenize_convert(p) for i, p in enumerate(parts))


def convert_text(s):
    parts = SPLIT.split(s)
    return "".join(p if i % 2 else convert_plain(p) for i, p in enumerate(parts))


def convert_tree(o):
    if isinstance(o, str):
        return convert_text(o)
    if isinstance(o, list):
        return [convert_tree(v) for v in o]
    if isinstance(o, dict):
        return {k: (v if k in SKIP_KEYS else convert_tree(v)) for k, v in o.items()}
    return o


def leaves(old, new, path=""):
    if isinstance(old, str):
        yield path, old, new
    elif isinstance(old, list):
        for i, (a, b) in enumerate(zip(old, new)):
            yield from leaves(a, b, f"{path}[{i}]")
    elif isinstance(old, dict):
        for k in old:
            if k in SKIP_KEYS:
                if old[k] != new[k]:
                    raise SystemExit(f"SKIP key changed at {path}.{k}")
                continue
            yield from leaves(old[k], new[k], f"{path}.{k}")


def numbers(s):
    return re.findall(r"\d+(?:\.\d+)?", s)


def main():
    dry = "--dry" in sys.argv
    show = None
    if "--show" in sys.argv:
        show = sys.argv[sys.argv.index("--show") + 1]
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    new = copy.deepcopy(data)
    for key, item in new.items():
        if isinstance(item, dict) and "solution" in item:
            item["solution"] = convert_tree(data[key]["solution"])
    # outside "solution" nothing may change
    for key in data:
        a = {k: v for k, v in data[key].items() if k != "solution"}
        b = {k: v for k, v in new[key].items() if k != "solution"}
        if a != b:
            raise SystemExit(f"non-solution part changed in {key}")
    problems, n_changed, n_spans, lines = [], 0, 0, []
    for path, a, b in leaves(data["x"] if False else {k: v["solution"] for k, v in data.items()
                                                      if isinstance(v, dict) and "solution" in v},
                             {k: v["solution"] for k, v in new.items()
                              if isinstance(v, dict) and "solution" in v}):
        if a == b:
            continue
        n_changed += 1
        n_spans += b.count("$") // 2 - a.count("$") // 2
        if numbers(a) != numbers(b):
            problems.append(("NUMBERS", path, numbers(a), numbers(b)))
        if b.count("$") % 2:
            problems.append(("ODD$", path, b))
        lines.append(f"{path}\n  OLD: {a}\n  NEW: {b}\n")
    print(f"strings changed: {n_changed}; new $...$ spans: {n_spans}")
    for p in problems:
        print("PROBLEM", p)
    if show:
        with open(show, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print("wrote", show)
    if problems:
        raise SystemExit(2)
    if dry:
        print("dry run: nothing written")
        return
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(new, f, indent=1, ensure_ascii=False)
    print("written:", PATH)


if __name__ == "__main__":
    main()
