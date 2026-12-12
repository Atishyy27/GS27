"""Convert plain-text maths in units/u2/pyq-solutions.json to inline KaTeX ($...$).

Formatting only: numbers, meaning and step order are unchanged. Walks the same
fields as find_plain_math.py (skips check / repeat / topic / kind and .py paths),
leaves text already inside $...$, $$...$$ or `...` alone, wraps bare code calls
(df.fillna(...), SimpleImputer(...)) in backticks, and writes back by replacing
each changed JSON string token in the raw file so the rest of the file's
formatting is byte-identical.

  python packs/ME46327/tools/latexify_u2.py --dry    -> print old -> new for changed strings
  python packs/ME46327/tools/latexify_u2.py          -> apply, then self-check (numbers, $ parity, check unchanged)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
SRC = os.path.join(PACK, "units", "u2", "pyq-solutions.json")
SKIP_KEYS = {"check", "repeat", "topic", "kind"}

# ---- protected spans: already LaTeX or code ----
PROTECT = re.compile(r"\$\$[\s\S]*?\$\$|\$[^$]*\$|`[^`]*`")

# ---- code calls -> backticks ----
CODE = re.compile(
    r"(?<![\w`])(?:df|np|pd|sklearn)\.[A-Za-z_][\w.]*\((?:[^()]|\([^()]*\))*\)"
    r"|(?<![\w`])[A-Z][A-Za-z]*(?:Imputer|Scaler|Encoder|Regressor|Classifier)\((?:[^()]|\([^()]*\))*\)"
    r"|(?<![\w`])df\[[^\]]*\](?:\.\w+\((?:[^()]|\([^()]*\))*\))+"
    r"|(?<![\w`])(?:scaler|imputer|model)\.\w+\((?:[^()]|\([^()]*\))*\)"
    r"|(?<![\w`])enable_[a-z_]+(?![\w`])"
)

GREEK = r"(?:alpha|beta|mu|sigma|chi|lambda|theta|Phi|phi|gamma|delta|epsilon|rho|eta|tau|omega)"
# hyphen rule: a bare letter-word followed by -word (z-score, p-value, t-test, k-means) is English
NOT_HYPHEN_WORD = r"(?!-[A-Za-z]{2,}(?!\d))"

A_GREEK = (
    rf"(?<![A-Za-z]){GREEK}(?:_\d+(?:\.\d+)?|\d+)(?:\^-?\d+)?(?![A-Za-z])"
    rf"|(?<![A-Za-z]){GREEK}(?:\^-?\d+)?(?![A-Za-z]){NOT_HYPHEN_WORD}"
)
A_BAR = r"(?<!\w)(?:x-bar|xbar|ybar)(?!\w)"
A_SW = r"(?<!\w)Sw(?:\^-?\d+)?(?!\w)"
A_VAR = r"(?<!\w)[A-Za-z]{1,3}(?:_\d+(?:\.\d+)?|\d+)(?:\^-?\d+|\^\{[^}]*\})?(?![A-Za-z\d])"
A_SUBDEC = r"(?<!\w)[A-Za-z]{1,2}_\d+\.\d+"
A_SINGLE = (
    r"(?<!\w)(?<!\d\s)(?<![A-Za-z]/)[xXnszpmSZtFP](?:\^-?\d+)?(?!\w)" + NOT_HYPHEN_WORD
)
A_NUM = r"(?<![\w.])\d+(?:\.\d+)?(?:\^-?\d+)?(?!\w)"
A_PG = r"\((?=[^()]*[\d=<>+\-*/!])(?:\s|,|[-+*/=<>^]|!=|\d+(?:\.\d+)?|[A-Za-z]{1,3}\d+|[A-Za-z](?![A-Za-z]))+\)(?:\^-?\d+)?"
A_ABS = r"\|[A-Za-z0-9.+\- ]{1,12}\|"
A_SQRT = r"(?<!\w)sqrt(?:\((?:[^()]|\([^()]*\))*\)|\s[A-Za-z](?![A-Za-z\d])|\s\d+(?:\.\d+)?)"
A_FN = r"(?<!\w)(?:Phi|phi)\((?:[^()]|\([^()]*\))*\)"

ATOM = "(?:" + "|".join([A_FN, A_SQRT, A_BAR, A_SW, A_GREEK, A_VAR, A_SUBDEC,
                         A_SINGLE, A_NUM, A_ABS, A_PG]) + ")"
OP_X = r"(?<=[\dA-Za-z)])\s+x\s+(?=[\dA-Za-z(])"
OP_BIN = r"\s*(?:!=|<=|>=|=|<|>|\+-|±|\+|-|/|\*)\s*-?"
OP_JUX = r"(?<=\))\s?(?=[(\d]|[A-Za-z](?:\^-?\d+)?(?![A-Za-z]))"
OPSEP = "(?:" + OP_X + "|" + OP_BIN + "|" + OP_JUX + ")"
MEAN_OP = r"(?<=[a-z] )(?:!=|<=|>=|=|<|>)\s*-?\d+(?:\.\d+)?"
RUN = re.compile(rf"(?:(?<=[a-z] )(?:!=|<=|>=|=|<|>)\s*-?|(?<![\w.)])-(?=[\d(]))?{ATOM}(?:{OPSEP}{ATOM})*")

TOKEN = re.compile(
    r"(?P<sqrt>sqrt(?:\((?:[^()]|\([^()]*\))*\)|\s[A-Za-z](?![A-Za-z\d])|\s\d+(?:\.\d+)?))"
    r"|(?P<fn>(?:Phi|phi)\((?:[^()]|\([^()]*\))*\))"
    r"|(?P<pg>\((?=[^()]*[\d=<>+\-*/!])(?:\s|,|[-+*/=<>^]|!=|\d+(?:\.\d+)?|[A-Za-z]{1,3}\d+|[A-Za-z](?![A-Za-z]))+\)(?:\^-?\d+)?)"
    r"|(?P<opx>(?<=[\dA-Za-z)])\s+x\s+)"
    r"|(?P<op>!=|<=|>=|\+-|±|\*)"
    r"|(?P<bar>x-bar|xbar|ybar)"
    r"|(?P<sw>Sw(?:\^-?\d+)?)"
    r"|(?P<greek>" + GREEK + r"(?:_\d+(?:\.\d+)?|\d+)?(?:\^-?\d+)?)"
    r"|(?P<var>[A-Za-z]{1,3}(?:_\d+(?:\.\d+)?|\d+)(?:\^-?\d+|\^\{[^}]*\})?)"
    r"|(?P<subdec>[A-Za-z]{1,2}_\d+\.\d+)"
    r"|(?P<single>[xXnszpmSZtFP](?:\^-?\d+)?)"
    r"|(?P<num>\d+(?:\.\d+)?(?:\^-?\d+)?)"
)

OP_TEX = {"!=": r"\neq", "<=": r"\leq", ">=": r"\geq", "+-": r"\pm", "±": r"\pm", "*": r"\times"}
VAR_EXCLUDE = {"PC", "CO", "ES", "log"}


def sub_fmt(d):
    """2 -> _2, 0.05 -> _{0.05}: a decimal subscript needs braces."""
    return "_{" + d + "}" if "." in d else "_" + d


def fmt_sup(s):
    """^-1 -> ^{-1}; ^2 stays ^2."""
    return "^{" + s[1:] + "}" if s.startswith("^-") else s


def conv_token(m):
    k = m.lastgroup
    t = m.group(0)
    if k == "sqrt":
        if t.startswith("sqrt("):
            return r"\sqrt{" + conv(t[5:-1]) + "}"
        return r"\sqrt{" + t[5:].strip() + "}"
    if k == "fn":
        return r"\Phi(" + conv(t[4:-1]) + ")"
    if k == "pg":
        mm = re.match(r"^(\(.*\))(\^-?\d+)?$", t, re.S)
        return "(" + conv(mm.group(1)[1:-1]) + ")" + fmt_sup(mm.group(2) or "")
    if k == "opx":
        return " " + "\\times" + " "
    if k == "op":
        return OP_TEX[t]
    if k == "bar":
        return r"\bar " + ("y" if t.startswith("y") else "x")
    if k == "sw":
        return "S_W" + (fmt_sup(t[2:]) if len(t) > 2 else "")
    if k == "greek":
        mm = re.match(r"(" + GREEK + r")(?:_(\d+(?:\.\d+)?)|(\d+))?(\^-?\d+)?$", t)
        name = mm.group(1)
        dig = mm.group(2) or mm.group(3)
        sup = mm.group(4)
        if name == "chi" and dig and not sup:
            return r"\chi^" + dig
        s = "\\" + name
        if dig:
            s += sub_fmt(dig)
        if sup:
            s += fmt_sup(sup)
        return s
    if k == "var":
        mm = re.match(r"([A-Za-z]{1,3})(?:_(\d+(?:\.\d+)?)|(\d+))(\^-?\d+|\^\{[^}]*\})?$", t)
        letters = mm.group(1)
        dig = mm.group(2) or mm.group(3)
        sup = mm.group(4) or ""
        return letters + sub_fmt(dig) + (fmt_sup(sup) if sup.startswith("^-") else sup)
    if k == "subdec":
        base, num = t.split("_")
        return f"{base}_{{{num}}}"
    if k == "single":
        return t[0] + (fmt_sup(t[1:]) if len(t) > 1 else "")
    return t  # num


def conv(s):
    return TOKEN.sub(conv_token, s)


def valid_run(run):
    if re.search(r"[A-Za-z]", run):
        return True
    # numbers only: needs a real operator (8-12 is a range, not maths)
    if not re.search(r"\d", run):
        return False
    if re.search(r"[=<>/*+±]|!=|\+-|\s-\s|\s+x\s+", run):
        return True
    return run.startswith("(") and bool(re.search(r",|-\d|\d-", run))


def math_wrap(text):
    def repl(m):
        run = m.group(0)
        if not (run[0] in "=<>!" or valid_run(run)):
            return run
        return "$" + conv(run) + "$"
    return RUN.sub(repl, text)


def code_wrap(text):
    return CODE.sub(lambda m: "`" + m.group(0) + "`", text)


def map_plain(s, fn):
    """Apply fn to every unprotected span of s."""
    out, pos = [], 0
    for m in PROTECT.finditer(s):
        out.append(fn(s[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(fn(s[pos:]))
    return "".join(out)


EXTRA = [
    (re.compile(r"(?<![\w$])(?:\+-|±)\s*(\d+(?:\.\d+)?)"), lambda m: "$\\pm" + m.group(1) + "$"),
    (re.compile(r"\bounces\^2\b"), lambda m: "ounces$^2$"),
]
LIST_MERGE = re.compile(
    r"\$([A-Za-z](?:_\{?[0-9A-Za-z.]+\}?)?)\$, \$([A-Za-z](?:_\{?[0-9A-Za-z.]+\}?)?)\$"
)


POST = re.compile(r"\$([^$]*)\$ x \$([^$]*)\$")


PRE = [
    (re.compile(r"\blog10\(([^()]*)\)"), lambda m: "$\\log_{10}(" + m.group(1) + ")$"),
    (re.compile(r"\blog10\b"), lambda m: "$\\log_{10}$"),
    (re.compile(r"\b10\^(\d+\.\d+) = (\d+\.\d+)"), lambda m: "$10^{" + m.group(1) + "} = " + m.group(2) + "$"),
    (re.compile(r"\bS_w\^-1"), lambda m: "$S_W^{-1}$"),
    (re.compile(r"(?<![\w$\\])([A-Za-z])_(\w)(?!\w)(?!\.\d)"), lambda m: "$" + m.group(1) + "_" + m.group(2) + "$"),
    (re.compile(r"\bPC1\b"), lambda m: "$\\text{PC}_1$"),
    (re.compile(r"\b([A-Za-z])\^T\b"), lambda m: "$" + m.group(1) + "^T$"),
    (re.compile(r"\bIQR = (\d+(?:\.\d+)?(?: [-+/] \d+(?:\.\d+)?)*(?: = \d+(?:\.\d+)?)?)"),
     lambda m: "$\\text{IQR} = " + m.group(1) + "$"),
]


def _pre(t):
    for rx, f in PRE:
        t = rx.sub(f, t)
    return t


# whole-string fixes after conversion (exact phrases from the source text)
POST_FIX = [
    (re.compile(r"\(\$x\$ - \$m_k\$\)\(\$x\$ - \$m_k\$\)\^T"), lambda m: "$(x - m_k)(x - m_k)^T$"),
    (re.compile(r"y = w\^T \$x\$"), lambda m: "$y = w^T x$"),
    (re.compile(r"\.\.\., xn\."), lambda m: "..., $x_n$."),
]


# two math spans touching ($a$$b$) would form a display delimiter; merge them
TOUCH = re.compile(r"(?<!\$)\$([^$" + chr(92) + "n]+)\$\$([^$" + chr(92) + "n]+)\$(?!\$)")


def convert(s):
    s = map_plain(s, code_wrap)
    s = map_plain(s, _pre)
    s = map_plain(s, math_wrap)
    s = map_plain(s, lambda t: _apply_extra(t))
    s = POST.sub(lambda m: f"${m.group(1)} \times {m.group(2)}$", s)
    s = TOUCH.sub(lambda m: f"${m.group(1)}{m.group(2)}$", s)
    for rx, f in POST_FIX:
        s = rx.sub(f, s)
    s = LIST_MERGE.sub(lambda m: f"${m.group(1)}, {m.group(2)}$", s)
    return s


def _apply_extra(t):
    for rx, f in EXTRA:
        t = rx.sub(f, t)
    return t


def walk(o, path, out):
    if isinstance(o, str):
        out.append((path, o))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f"{path}[{i}]", out)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP_KEYS:
                continue
            walk(v, f"{path}.{k}", out)


def transform(o, path, changes):
    if isinstance(o, str):
        if path.endswith(".py") or ".check" in path:
            return o
        new = convert(o)
        if new != o:
            changes.append((path, o, new))
        return new
    if isinstance(o, list):
        return [transform(v, f"{path}[{i}]", changes) for i, v in enumerate(o)]
    if isinstance(o, dict):
        return {k: (v if k in SKIP_KEYS else transform(v, f"{path}.{k}", changes)) for k, v in o.items()}
    return o


def numbers(s):
    return re.findall(r"\d+(?:\.\d+)?", s)


def main():
    dry = "--dry" in sys.argv
    raw = open(SRC, encoding="utf-8").read()
    doc = json.loads(raw)
    changes = []
    new_doc = {k: transform(v, k, changes) for k, v in doc.items()}

    # self-checks
    problems = []
    for path, old, new in changes:
        if numbers(old) != numbers(new):
            problems.append(f"NUMBERS CHANGED at {path}: {numbers(old)} -> {numbers(new)}")
        if new.count("$") % 2:
            problems.append(f"ODD $ at {path}: {new!r}")
    for k in doc:
        if json.dumps(doc[k].get("check"), sort_keys=True) != json.dumps(new_doc[k].get("check"), sort_keys=True):
            problems.append(f"check changed in {k}")

    if dry:
        for path, old, new in changes:
            print(f"[{path}]\n  OLD {old}\n  NEW {new}")
        print(f"changed strings: {len(changes)}  problems: {len(problems)}")
        for p in problems:
            print("PROBLEM", p)
        return 1 if problems else 0

    if problems:
        for p in problems:
            print("PROBLEM", p)
        print("not written")
        return 1

    # write back by token replacement so the rest of the file is byte-identical
    ascii_mode = "\\u" in raw
    text = raw
    pairs = {}
    for path, old, new in changes:
        if pairs.get(old, new) != new:
            print("CONFLICT for identical source text at", path)
            return 1
        pairs[old] = new
    for old, new in pairs.items():
        enc_old = json.dumps(old, ensure_ascii=ascii_mode)
        enc_new = json.dumps(new, ensure_ascii=ascii_mode)
        if enc_old not in text:
            print("TOKEN NOT FOUND", old[:60])
            return 1
        text = text.replace(enc_old, enc_new)
    if json.loads(text) != new_doc:
        print("ROUNDTRIP MISMATCH: file not written")
        return 1
    with open(SRC, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"wrote {SRC}; changed strings: {len(changes)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
