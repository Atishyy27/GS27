"""Turn plain-text 'In one line' answers (omega_1 = 20 rad/s) into LaTeX ($\omega_1$ = 20 rad/s) in the pack and the deployed site data."""
import re, sys, glob, json, pathlib, datetime
LOG = pathlib.Path.home()/"claude-logs"/f"latexify_answers-{datetime.datetime.now():%Y%m%d-%H%M%S}.log"
def log(m): open(LOG, "a", encoding="utf-8").write(m+"\n"); print(m)
G = "omega|zeta|phi|delta|alpha|beta|theta|lambda|mu|pi|xi|psi|tau|sigma|rho|Delta"
SYM = re.compile(r"(?<![\w$\\])(" + G + r"|[A-Za-z]{1,2})(?![A-Za-z])((?:_[A-Za-z0-9]+(?:,[a-z]+)?|\d)?)((?:\^\d+)?)(?!\w)")
UNIT = re.compile(r"\b(cm/s|m/s|rad/s)\^(\d)")
SCI = re.compile(r"\b(\d+(?:\.\d+)?)e\+?(-?)0*(\d+)\b")
def conv(s):
    if "$" in s: return s
    s = SCI.sub(lambda m: f"${m.group(1)}\\times10^{{{m.group(2)}{m.group(3)}}}$", s)
    s = UNIT.sub(lambda m: f"${m.group(1)}^{m.group(2)}$".replace("$" + m.group(1), "$\\mathrm{" + m.group(1) + "}"), s)
    def rep(m):
        b, sub, sup = m.groups()
        greek = re.fullmatch(G, b)
        if sub.isdigit() and not greek: return m.group(0)
        if not (sub or sup or greek): return m.group(0)
        b = "\\" + b if greek else b
        sub = "_{" + sub.lstrip("_") + "}" if sub else ""
        return f"${b}{sub}{sup}$"
    parts = re.split(r"(\$[^$]*\$)", s)
    return "".join(p if p.startswith("$") else SYM.sub(rep, p) for p in parts)
n = 0
def walk(o):
    global n
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "answer" and isinstance(v, dict) and isinstance(v.get("text"), str):
                new = conv(v["text"])
                if new != v["text"]: log(f"  {v['text']}  ->  {new}"); v["text"] = new; n += 1
            elif k == "answer" and isinstance(v, str):
                new = conv(v)
                if new != v: log(f"  {v}  ->  {new}"); o[k] = new; n += 1
            else: walk(v)
    elif isinstance(o, list):
        for x in o: walk(x)
files = glob.glob("units/u*/*.json")
for f in files:
    d = json.load(open(f, encoding="utf-8")); before = n; walk(d)
    if n > before: json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2); log(f"wrote {f}")
log(f"converted {n}"); log("PASS")
