"""Every DS/ML PYQ with its full solution, in paper order: end-sems 2022-2025, then MSTs. Writes full-solutions.html
into the assembled site; the PDF is printed with chrome-headless-shell (never Edge)."""
import glob, html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = r"C:/tmp/me46327-dsml4k-new/full-solutions.html"
SRC = json.load(open(os.path.join(PACK, "pyq-source.json"), encoding="utf-8"))
SOL = {}
for f in glob.glob(os.path.join(PACK, "units", "u*", "pyq-solutions.json")):
    SOL.update(json.load(open(f, encoding="utf-8")))
e = lambda s: html.escape(str(s or ""), quote=False)


def t(s):  # escape HTML but keep $...$ for KaTeX; **bold**
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s))


def order(q):
    i = q["id"]
    if i.startswith("m"):
        return (1, {"m25b": 0, "m26": 1, "m26b": 2}[i.split("-")[0]], i)
    return (0, int(i[:2]), i)


groups = {}
for q in sorted(SRC, key=order):
    groups.setdefault(q["exam"], []).append(q)

body = []
for exam, qs in groups.items():
    body.append(f'<h1 class="paper">{e(exam)}</h1>')
    for q in qs:
        s = SOL[q["id"]]["solution"]
        rp = SOL[q["id"]].get("repeat") or {}
        b = [f'<section class="q"><h2>{e(q["label"])} <span>[{q["marks"]} marks]</span></h2>',
             f'<div class="qt">{e(q["text"])}</div>']
        if rp.get("type") in ("exact", "concept"):
            b.append(f'<p class="rep">{"Same question as" if rp["type"] == "exact" else "Same method as"} {e(rp.get("of"))}</p>')
        if s.get("asks"):
            b.append(f'<p><b>What it asks:</b> {t(s["asks"])}</p>')
        if s.get("given"):
            b.append('<p><b>Given:</b> ' + " &middot; ".join(t(x) for x in s["given"]) + "</p>")
        if s.get("find"):
            b.append('<p><b>To find:</b> ' + " &middot; ".join(t(x) for x in s["find"]) + "</p>")
        if s.get("formulas"):
            b.append('<div class="box"><b>Formulas</b>' + "".join(
                f'<div><i>{t(f.get("name"))}</i> {f.get("latex") or ""}<div class="small">{t(f.get("where"))}</div></div>' for f in s["formulas"]) + "</div>")
        b.append('<ol class="steps">' + "".join(
            f'<li>{t(st.get("say"))}{(" " + st["latex"]) if st.get("latex") else ""}</li>' for st in s.get("steps", [])) + "</ol>")
        ans = s.get("answer")
        if isinstance(ans, dict):
            ans = ans.get("text")
        b.append(f'<div class="ans"><b>Answer:</b> {t(ans)}</div>')
        if s.get("assumptions"):
            b.append('<p class="small"><b>Assumptions:</b> ' + " ".join(t(x) for x in s["assumptions"]) + "</p>")
        if s.get("examTip"):
            b.append(f'<p class="small"><b>Exam tip:</b> {t(s["examTip"])}</p>')
        b.append("</section>")
        body.append("".join(b))

CSS = """body{font:12px/1.5 Georgia,serif;margin:0;color:#111}
h1.paper{font-size:18px;background:#1f3a5f;color:#fff;padding:6px 10px;page-break-before:always;margin:0 0 8px}
h1.paper:first-of-type{page-break-before:auto}
h2{font-size:14px;margin:10px 0 4px;border-bottom:1px solid #1f3a5f}h2 span{font-size:11px;color:#555;font-weight:normal}
.q{margin:0 0 14px}.qt{background:#fff6e0;border:1px solid #e3c88b;padding:5px 8px;margin:4px 0}
.rep{font-size:11px;color:#7a4b00;margin:2px 0}.box{background:#eef4fb;border:1px solid #bcd;padding:4px 8px;margin:4px 0}
.steps li{margin:0 0 4px;page-break-inside:avoid}.ans{background:#e9f7ee;border:1px solid #9c9;padding:5px 8px;margin:6px 0}
.small{font-size:11px;color:#333}.katex-display{margin:4px 0;overflow:hidden}
.cover h1{font-size:20px}.cover li{margin:2px 0}
@page{size:A4;margin:12mm}"""
cover = ('<div class="cover"><h1>DS/ML ME46327: every past question with full solution</h1>'
         '<p>End-sems Nov-Dec 2022, 2023, 2024, 2025, then MST-2 Oct 2025, MST-1 Sep 2026, MST-2 Oct 2026. '
         'Each question: the question as printed, what it asks, given, formulas, every step, the answer. Full working also at me46327-dsml4k.vercel.app.</p>'
         '<ol>' + "".join(f"<li>{e(x)} ({len(v)} questions)</li>" for x, v in groups.items()) + "</ol></div>")
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>DS-ML all PYQs with solutions</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css"><style>{CSS}</style></head><body>{cover}{''.join(body)}
<script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});</script>
</body></html>"""
open(OUT, "w", encoding="utf-8").write(page)
print({k: len(v) for k, v in groups.items()}, "total", sum(len(v) for v in groups.values()))
