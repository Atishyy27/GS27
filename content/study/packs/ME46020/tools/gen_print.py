import glob, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = r"C:/tmp/me46020-fea9q"
SRC = {q["id"]: q for q in json.load(open(os.path.join(PACK, "pyq-source.json"), encoding="utf-8"))}
SOL = {}
for f in glob.glob(os.path.join(PACK, "units", "u*", "pyq-solutions.json")):
    SOL.update(json.load(open(f, encoding="utf-8")))
course = json.load(open(os.path.join(PACK, "course.json"), encoding="utf-8"))
HEADS = [q for _, ts in course["oneshot"]["plan"] for _, _, q, _ in ts]
UNITS = [(u["id"], u["title"]) for u in course["units"]]
e = lambda s: html.escape(str(s or ""), quote=False)


def name(k):
    return f"{SRC[k]['year']} {SRC[k]['label']}"


def unit_of(k):
    return SOL[k]["topic"].split("-")[0]


exam = [k for k, q in SRC.items() if not q["exam"].startswith("Assignment")]
folded = {k for k in exam if (SOL[k].get("repeat") or {}).get("type") == "exact" or "Same answer as" in ((SOL[k].get("repeat") or {}).get("note") or "")}
kids = {}
for k in exam:
    of = (SOL[k].get("repeat") or {}).get("of")
    if of:
        kids.setdefault(of, []).append(k)


def rank(k):
    return (0 if k in HEADS else 1, -len(kids.get(k, [])), SRC[k]["year"])


qs_html, key_html, counts = [], [], []
for uid, title in UNITS:
    items = sorted([k for k in exam if unit_of(k) == uid and k not in folded], key=rank)
    counts.append((uid, len(items)))
    qs_html.append(f'<section class="unit"><h2>{e(title)} <span>({len(items)} questions, 1 hour: do the starred ones first)</span></h2><ol>')
    key_html.append(f'<section class="unit"><h2>{e(title)}</h2><ol>')
    for k in items:
        same = [x for x in kids.get(k, []) if x in folded]
        star = "&#9733; " if k in HEADS else ""
        extra = f'<div class="also">Same answer also asked as: {e(", ".join(name(x) for x in same))}</div>' if same else ""
        qs_html.append(f'<li><b>{star}{e(name(k))}</b> [{SRC[k]["marks"] or 7} marks]<div class="q">{e(SRC[k]["text"])}</div>{extra}<div class="space"></div></li>')
        key_html.append(f'<li><b>{e(name(k))}</b>: {e(SOL[k]["solution"].get("answer"))}</li>')
    qs_html.append("</ol></section>")
    key_html.append("</ol></section>")

CSS = """body{font:12.5px/1.45 Georgia,serif;margin:0;color:#111}h1{font-size:18px;margin:0 0 4px}
h2{font-size:15px;border-bottom:2px solid #1f3a5f;margin:14px 0 6px;padding-bottom:2px;page-break-after:avoid}h2 span{font-size:11px;color:#555;font-weight:normal}
.unit{page-break-before:always}.unit:first-of-type{page-break-before:auto}li{margin:0 0 8px;page-break-inside:avoid}
.q{margin:2px 0}.also{font-size:11px;color:#7a4b00}.space{height:4px}.note{font-size:11px;color:#444}
@page{size:A4;margin:14mm 13mm}"""


def page(title, sub, body):
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{e(title)}</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css"><style>{CSS}</style></head><body>
<h1>{e(title)}</h1><p class="note">{e(sub)}</p>{''.join(body)}
<script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});</script>
</body></html>"""


open(os.path.join(OUT, "print-questions.html"), "w", encoding="utf-8").write(
    page("FEA ME46020: questions to hand-solve, unit by unit",
         "End-sems 2023, 2024, 2025 and MST-I, MST-II 2026. Exact repeats are merged (listed under 'Same answer also asked as'). Starred = the one-shot topic question. Solve on paper, then check the answer key.",
         qs_html))
open(os.path.join(OUT, "print-answers.html"), "w", encoding="utf-8").write(
    page("FEA ME46020: answer key (final answers only)", "Check after solving. Full working: site, Past Qs or One-shot.", key_html))
print(counts, "total", sum(c for _, c in counts))
