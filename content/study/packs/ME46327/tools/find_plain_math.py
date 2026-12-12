"""Find maths written as plain text (outside $...$) in pyq-solutions files.
  python tools/find_plain_math.py [uN ...]   -> prints count per unit and examples; exit 1 if any found."""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
PAT = re.compile(r"\^|_|\bsqrt\b|\b[a-zA-Z]-hat\b|\bhat\b|\bbar\b|\b(?:sum|Sum)\s+(?:of\s+)?[a-z(]|\b[bwxyzv][0-9]\b|\b[xXyYwW][a-z]?[0-9]\^?|\blambda\b|\balpha\b|\bsigma\b|\bmu\b|\bbeta\b|\bchi\b|\|\||<=|>=|!=|\bA\s*T\s*A\b|\btheta\b|\bpi\b")
units = sys.argv[1:] or ["u1", "u2", "u3", "u4", "u5"]
total = 0
for u in units:
    d = json.load(open(os.path.join(PACK, "units", u, "pyq-solutions.json"), encoding="utf-8"))
    hits = []

    def walk(o, path):
        if isinstance(o, str):
            if path.endswith(".py") or ".check" in path:
                return
            outside = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$]*\$", " ", o)
            outside = re.sub(r"`[^`]*`", " ", outside)  # code like df.fillna() is fine
            m = PAT.search(outside)
            if m:
                hits.append((path, outside[max(0, m.start() - 30): m.end() + 30]))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]")
        elif isinstance(o, dict):
            for k, v in o.items():
                if k in ("check", "topic", "kind", "repeat"):
                    continue
                walk(v, f"{path}.{k}")
    for k, v in d.items():
        walk(v, k)
    total += len(hits)
    print(f"{u}: {len(hits)} strings with plain-text maths")
    for p, s in hits[:4]:
        print("   ", p, "|", s.replace("\n", " "))
print("TOTAL", total)
sys.exit(1 if total else 0)
