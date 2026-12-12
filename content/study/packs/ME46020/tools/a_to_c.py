import json, re, sys

APPLY = "--apply" in sys.argv
P = r"C:/Users/Atishay Jain/Desktop/codes masti/masti/cnc/college/auto/packs/ME46020/units/u1/pyq-solutions.json"
IDS = ["23-1a", "23-1b", "24-1a", "25-1b", "25-1a", "a1-10", "a1-11", "a1-12", "a1-13", "a1-19", "23-2b", "23-3b", "24-1b"]
d = json.load(open(P, encoding="utf-8"))
MATH = re.compile(r"(\$\$.*?\$\$|\$[^$]*\$)", re.S)
IN_MATH = re.compile(r"(?<![A-Za-z])a(?![A-Za-wyz])")
PROSE = [(re.compile(r"(?<![A-Za-z])a(\d)\b"), r"c\1"), (re.compile(r"(?<![A-Za-z])a = "), "c = "),
         (re.compile(r"(?<![A-Za-z])a\*"), "c*"), (re.compile(r"\bax\b"), "cx"), (re.compile(r"\bax\("), "cx(")]
changes = []


def fix(s):
    out = []
    for i, part in enumerate(MATH.split(s)):
        if i % 2:
            part = IN_MATH.sub("c", part)
        else:
            for rx, rep in PROSE:
                part = rx.sub(rep, part)
        out.append(part)
    return "".join(out)


def walk(o, path):
    if isinstance(o, str):
        n = fix(o)
        if n != o:
            changes.append((path, o, n))
        return n
    if isinstance(o, list):
        return [walk(x, f"{path}[{i}]") for i, x in enumerate(o)]
    if isinstance(o, dict):
        return {k: (walk(v, f"{path}.{k}") if k != "check" else v) for k, v in o.items()}
    return o


for i in IDS:
    d[i]["solution"] = walk(d[i]["solution"], i)
for p, a, b in changes:
    print("==", p)
    print("  -", a[:220])
    print("  +", b[:220])
print("changed strings:", len(changes))
if APPLY:
    for i in IDS:
        d[i]["solution"]["assumptions"] = d[i]["solution"].get("assumptions", []) + ["Notation: unknown constants written c0, c1, c2 (as in most videos); some books write a0, a1, a2."]
    json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("applied")
