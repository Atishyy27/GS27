import glob, html, json, os, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = os.path.join(PACK, "built", "oneshot.html")
SRC = {q["id"]: q for q in json.load(open(os.path.join(PACK, "pyq-source.json"), encoding="utf-8"))}
SOL = {}
for f in glob.glob(os.path.join(PACK, "units", "u*", "pyq-solutions.json")):
    SOL.update(json.load(open(f, encoding="utf-8")))

# (unit, topic title, weight text, head question id), in study order
PLAN = [
    ("Unit 1: Approximate methods", [
        ("Galerkin method", "weighted residual: 5 of 9 Unit-1 parts", "25-1b"),
        ("Point collocation", "part of the 5 of 9", "25-1a"),
        ("Weighted residual + weak form (theory)", "part of the 5 of 9", "23-1b"),
        ("Weak form of the heat equation", "1 of 9 + assignment", "25-1c"),
        ("Spring assembly by minimum potential energy", "2 of 9 + MST", "m26-1"),
        ("Rayleigh-Ritz: bar under own weight", "3 papers across slots", "m26-1or"),
    ]),
    ("Unit 2: 1-D bar elements", [
        ("Stepped bar (one end fixed)", "bar numericals: 4 of 9", "25-2c"),
        ("Stepped bar (both ends fixed)", "part of the 4 of 9", "24-2a"),
        ("Bar element stiffness matrix derivation", "2 of 9", "25-2b"),
        ("Shape functions: linear and quadratic bar", "2 of 9", "23-2c"),
    ]),
    ("Unit 3: Beams and trusses", [
        ("Beam with UDL, two elements", "3 of 9", "25-3c"),
        ("Hermite beam shape functions", "2 of 9", "23-3c"),
        ("Truss element stiffness in global coordinates", "2 of 9 (with the numerical)", "25-3a"),
        ("Truss numerical", "part of the 2 of 9", "25-3b"),
    ]),
    ("Unit 4: 2-D elements", [
        ("CST triangle: u, v at a point", "3 of 9", "25-4b"),
        ("Quadrilateral: natural coordinates and shape functions", "3 of 9", "25-4c"),
        ("Gauss quadrature", "2 of 9, same integral twice", "23-4c"),
        ("Plane stress vs plane strain", "1 of 9", "24-4a"),
    ]),
    ("Unit 5: Dynamics", [
        ("Consistent mass matrix, 2-node bar", "3 of 9, word for word", "25-5a"),
        ("Natural frequency, 2 m bar fixed both ends", "3 of 9", "25-5b"),
        ("Hamilton's principle", "2 of 9", "24-5b"),
        ("Eigenvalues, eigenvectors, modal analysis", "1 of 9", "25-5c"),
    ]),
]

VQ = {
    "25-1b": "Galerkin method example solved", "25-1a": "point collocation method example", "23-1b": "weighted residual method weak form",
    "25-1c": "weak form 1D heat conduction", "m26-1": "spring assembly minimum potential energy", "m26-1or": "Rayleigh Ritz bar self weight",
    "25-2c": "stepped bar problem", "24-2a": "stepped bar both ends fixed", "25-2b": "bar element stiffness matrix derivation",
    "23-2c": "shape functions linear quadratic bar element", "25-3c": "beam element UDL problem", "23-3c": "Hermite shape functions beam element",
    "25-3a": "truss element stiffness matrix global coordinates", "25-3b": "plane truss problem", "25-4b": "CST element shape functions problem",
    "25-4c": "natural coordinates quadrilateral element shape functions", "23-4c": "Gauss quadrature one point two point", "24-4a": "plane stress plane strain",
    "25-5a": "consistent mass matrix bar element", "25-5b": "natural frequency bar fixed fixed two elements", "24-5b": "Hamilton principle", "25-5c": "eigenvalue eigenvector modal analysis",
}

e = lambda s: html.escape(str(s or ""), quote=False)


def name(i):
    q = SRC[i]
    return f"{q['label']} {q['year']}" + (" (assignment)" if q["exam"].startswith("Assignment") else "")


def also(h):
    kids = [k for k, v in SOL.items() if (v.get("repeat") or {}).get("of") == h]
    return ", ".join(name(k) for k in sorted(kids))


parts, toc, n = [], [], 0
for unit, topics in PLAN:
    parts.append(f'<h1 class="unit">{e(unit)}</h1>')
    for title, weight, qid in topics:
        n += 1
        s = SOL[qid]["solution"]
        anchor = f"t{n}"
        toc.append(f'<li><a href="#{anchor}">{e(title)}</a> <span class="w">{e(weight)}</span></li>')
        yq = urllib.parse.quote_plus(VQ.get(qid, title) + " FEM")
        out = [f'<section id="{anchor}"><h2>{n}. {e(title)}</h2><p class="w">Weight: {e(weight)}</p>'
               f'<p class="vid"><a target="_blank" rel="noopener" href="https://www.youtube.com/results?search_query={yq}&amp;sp=EgIYAw%253D%253D">Watch a 4-20 min video</a> <span class="small">(YouTube search, filtered to 4-20 min; watch one, then write the PYQ below)</span></p>']
        if s.get("formulas"):
            out.append('<div class="box f"><b>Formulas</b>')
            for f in s["formulas"]:
                out.append(f'<div class="fm"><span class="fn">{e(f.get("name"))}</span>{e(f.get("latex"))}<div class="wh">{e(f.get("where"))}</div></div>')
            out.append("</div>")
        if s.get("why"):
            out.append(f'<p class="why"><b>Idea:</b> {e(s["why"])}</p>')
        out.append(f'<div class="box q"><b>PYQ {e(name(qid))}</b><p>{e(SRC[qid]["text"])}</p>')
        a = also(qid)
        if a:
            out.append(f'<p class="also">Also came as: {e(a)}</p>')
        out.append("</div>")
        if s.get("given"):
            out.append("<p><b>Given:</b> " + " &middot; ".join(e(x) for x in s["given"]) + "</p>")
        if s.get("find"):
            out.append("<p><b>To find:</b> " + " &middot; ".join(e(x) for x in s["find"]) + "</p>")
        out.append('<ol class="steps">')
        for st in s.get("steps", []):
            out.append(f'<li>{e(st.get("say"))}' + (f'<div class="lx">{e(st.get("latex"))}</div>' if st.get("latex") else "") + "</li>")
        out.append("</ol>")
        out.append(f'<div class="box ans"><b>Answer:</b> {e(s.get("answer"))}</div>')
        if s.get("assumptions"):
            out.append("<p class='small'><b>Assumptions:</b> " + " ".join(e(x) for x in s["assumptions"]) + "</p>")
        if s.get("examTip"):
            out.append(f'<p class="tip"><b>Exam tip:</b> {e(s["examTip"])}</p>')
        out.append("</section>")
        parts.append("".join(out))

def pages(nums):
    return "".join(f'<img class="bk" loading="lazy" src="booklet/p{n}.png" alt="Booklet page {n - 1}">' for n in nums)


BOOK_TOP = ('<section id="sheet"><h1 class="unit">A. Formula sheet (booklet pp 41-43)</h1>'
            '<p class="small">Pages copied as they are from FEM_PYQ_Solutions_Booklet.pdf. Every formula our solutions use is also inside each topic below.</p>'
            + pages([42, 43, 44]) + '</section>'
            '<section id="diagrams"><h1 class="unit">B. Diagram atlas (booklet pp 44-48)</h1>'
            '<p class="small">Copy each figure once by hand: element types, bar, truss, beam DOFs, Hermite plots, CST, rectangle, parent quad, Gauss points, plane stress vs strain, the FEM flowchart, and the spring, stepped bar, truss and beam figures from the papers.</p>'
            + pages([45, 46, 47, 48, 49]) + '</section>')
BOOK_END = ('<section id="quickrev"><h1 class="unit">C. Quick revision (booklet pp 49-50)</h1>'
            '<div class="tip"><b>Correction:</b> the booklet prints Gauss 2-point as 8.785; the correct value is 8.786 (exact 8.816).</div>'
            + pages([50, 51]) + '</section>')
toc.insert(0, '<li><a href="#sheet">Formula sheet</a> <span class="w">booklet pp 41-43</span></li><li><a href="#diagrams">Diagram atlas</a> <span class="w">booklet pp 44-48</span></li>')
toc.append('<li><a href="#quickrev">Quick revision</a> <span class="w">booklet pp 49-50, last-hour read</span></li>')

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>FEA one-shot: formula, then PYQ solved</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<style>
body{{font:16px/1.55 system-ui,Segoe UI,sans-serif;max-width:none;margin:0;padding:12px 16px;color:#1b1b1b;background:#fffdf7}}
h1.unit{{margin:2.2rem 0 .4rem;padding:.4rem .6rem;background:#1f3a5f;color:#fff;border-radius:8px;font-size:1.15rem}}
h2{{margin:1.6rem 0 .2rem;font-size:1.1rem}} .w{{color:#8a5a00;font-size:.85rem;margin:0}}
.box{{border-radius:8px;padding:.6rem .75rem;margin:.6rem 0}} .f{{background:#eef5ff;border:1px solid #c9dcf5}}
.q{{background:#fff4e0;border:1px solid #f0d49a}} .ans{{background:#e9f8ec;border:1px solid #b6e2c0}}
.fm{{margin:.4rem 0}} .fn{{font-weight:600;display:block;font-size:.9rem}} .wh{{font-size:.8rem;color:#555}}
.steps li{{margin:.45rem 0}} .lx{{overflow-x:auto}} .also{{font-size:.85rem;color:#7a4b00;margin:.3rem 0 0}}
.tip{{background:#fdeef0;border-left:4px solid #d9536a;padding:.4rem .6rem}} .small{{font-size:.85rem;color:#444}}
.why{{font-size:.95rem}} .vid{{margin:.2rem 0 .4rem}} .vid a{{font-weight:600;color:#c4302b}} .top{{position:sticky;top:0;background:#fffdf7;padding:.4rem 0;border-bottom:1px solid #eee;z-index:5}} img.bk{{width:100%;max-width:1000px;height:auto;display:block;margin:.6rem 0;border:1px solid #ddd;border-radius:6px;background:#fff}} ol.toc li{{margin:.2rem 0}} .katex-display{{overflow-x:auto;overflow-y:hidden}}
</style></head><body>
<div class="top"><a href="./#/">Site</a> &middot; <a href="./#/pyq">Past Qs</a> &middot; <a href="./#/quick">Quick</a> &middot; <a href="#sheet">Formulas</a> &middot; <a href="#diagrams">Diagrams</a> &middot; <a href="#quickrev">Quick rev</a></div><h1>FEA (ME46020): formula, then the PYQ solved</h1>
<p>{n} topics in order of weight. For each: read the formulas, read the idea, then cover the steps and write the PYQ yourself before looking. About 6 to 8 minutes per topic.</p>
<ol class="toc">{''.join(toc)}</ol>
{BOOK_TOP}{''.join(parts)}{BOOK_END}
<script src="assets/timer.js"></script><script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});</script>
</body></html>"""
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(page)
print("topics", n, "bytes", len(page))

# also store the plan in course.json so the app renders One-shot as an in-app page (#/oneshot)
cpath = os.path.join(PACK, "course.json")
course = json.load(open(cpath, encoding="utf-8"))
course["oneshot"] = {
    "plan": [[unit, [[t, w, q, VQ.get(q, t)] for t, w, q in topics]] for unit, topics in PLAN],
    "booklet": {"sheet": [42, 43, 44], "diagrams": [45, 46, 47, 48, 49], "quickrev": [50, 51]},
    "correction": "The booklet prints Gauss 2-point as 8.785; the correct value is 8.786 (exact 8.816).",
}
json.dump(course, open(cpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("course.json oneshot plan saved")
