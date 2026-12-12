"""Unit-wise PYQ practice site for ME46220 (the style of the other course sites): one page per unit, every question that came in the
MSTs, the April 2025 end-sem and the assignments grouped by topic, each with the question, a self-check, sir's solution pages and a worked solution.
Reuses data from build_site.py (problems, recipes, pack sections, images) and build_key_lodhi.py (MST solutions).
Run: python -I tools/build_units.py            (local copy: with scans of sir's solution and the papers)
     python -I tools/build_units.py public     (public copy: no scans)"""
import runpy, json, sys, re, html, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ns = runpy.run_path(str(HERE / "build_site.py"))          # builds the old site too (side effect), gives us P, recipes, images
kns = runpy.run_path(str(HERE / "build_key_lodhi.py"))
bank = runpy.run_path(str(HERE / "build_bank.py"))
P, PUBLIC, SITE = ns["P"], ns["PUBLIC"], ns["SITE"]
prob, inp, pages = ns["prob"], ns["inp"], ns["pages"]
R2 = json.load(open(HERE / "ref_lodhi.json", encoding="utf-8"))
PYQ = {q["id"]: q for q in json.load(open(HERE.parent / "pyq-source.json", encoding="utf-8"))}
KS = kns["S"]


def key_sec(prefix):
    for s in KS:
        m = re.search(r"<h2>(.*?)</h2>", s)
        if m and m.group(1).startswith(prefix): return s
    raise KeyError(prefix)


def mst(i):
    q = PYQ[i]
    return "<p>" + html.escape(q["text"]).replace("\n", "<br>") + "</p>"


# ---- extra practice problems from the MSTs (answers from the same validated numbers as the MST key)
q3 = R2["q3"]["six_nodes"]["T"]; q4 = R2["q4"]["hist"]; q2a = R2["q2a"]["T"]; q2b = R2["q2b"]["T"]
P["m1q2"] = prob("m1q2", "MST-1 Q2 (6 marks): velocity potential", mst("m26-2") + "<p class='note'>Find $D=B^2-4AC=4(2M^2-1)$ for the three Mach numbers and name the type. Note the paper calls $M=1/\\sqrt2$ sonic.</p>",
                 [inp("D at M=1/2", -2, 0.001), inp("D at M=1/√2", 0, 0.001), inp("D at M=√2", 12, 0.001)], pack="MST-1 Q1(b)")
P["m1q3"] = prob("m1q3", "MST-1 Q3 (10 marks): steady FDM, generation 1273 - T", mst("m26-3") + "<p class='note'>Sir's reading of '5 equally spaced node points' is 5 divisions, 6 nodes, dx = 0.1 m; heater flux enters at x = 50 cm. Enter $T_2\\ldots T_6$ (sir's own printed values carry about 0.4 K of hand rounding).</p>",
                 [inp("T2", q3[1], 0.6), inp("T3", q3[2], 0.6), inp("T4", q3[3], 0.6), inp("T5", q3[4], 0.6), inp("T6", q3[5], 0.6)], pack="MST-1 Q2(a)/Q3",
                 hint=r"$-T_{i-1}+2.01\,T_i-T_{i+1}=12.73$; node 6: $T_6-T_5=q\Delta x/k=100$.")
P["m1q4"] = prob("m1q4", "MST-1 Q4 (10 marks): transient FDM, fully implicit", mst("m26-4") + "<p class='note'>$\\alpha=k/\\rho c$, $Fo=1$ here. Enter $T_1\\ldots T_4$ after the first time step ($T_5=250$).</p>",
                 [inp("T1", q4[1][0], 0.05), inp("T2", q4[1][1], 0.05), inp("T3", q4[1][2], 0.05), inp("T4", q4[1][3], 0.05)], pack="MST-1 Q4 OR",
                 hint=r"$-T_{i-1}+3T_i-T_{i+1}=T_i^0$; node 1 insulated: $T_1-T_2=0$.")
P["m2q2a"] = prob("m2q2a", "MST-2 Q2(a) (10 marks): CDS with a heat source", mst("m26b-2a"),
                  [inp("T2", q2a[1], 0.05), inp("T3", q2a[2], 0.05), inp("T4", q2a[3], 0.05), inp("T5", q2a[4], 0.05), inp("T6", q2a[5], 0.05)], pack="MST-2 Q2(a)",
                  hint=r"5 CVs, 6 nodes, $\Delta x=0.1$: $F=0.4$, $D=0.8$. $C_{AW}=1.0$, $C_{AE}=0.6$, $S_u=4$. Sir's slide 64 prints $T_4=224.55$, a typo; the exact value is 224.36.")
P["m2q2b"] = prob("m2q2b", "MST-2 Q2(b) (10 marks): UDS with a heated inlet", mst("m26b-2b"),
                  [inp("T1", q2b[0], 1), inp("T2", q2b[1], 1), inp("T3", q2b[2], 1), inp("T4", q2b[3], 1), inp("T5", q2b[4], 1)], pack="MST-2 Q2(b)",
                  hint=r"6 nodes, $\Delta x=0.1$: $F=0.1$, $D=0.2$. Node 1: $D(T_1-T_2)=q$. Huge temperatures are the paper's data, sir prints the same.")
D_PACK = dict(ns["DATA"]["pack"])
for k_, pre in (("MST-1 Q1(b)", "MST-1 Q1(b)"), ("MST-1 Q2(a)/Q3", "MST-1 Q2(a)/Q3"), ("MST-1 Q4 OR", "MST-1 Q4 OR"), ("MST-2 Q2(a)", "MST-2 Q2(a)"), ("MST-2 Q2(b)", "MST-2 Q2(b)")):
    D_PACK[k_] = key_sec(pre)

TH = ns["theory_html"]
APR = lambda n: f"img/paper/apr25_q{n}.png"
ASG = lambda n: f"img/paper/{n}.png"


def card(cid, tags, prob_id=None, stmt=None, sol=None, sir=None, orig=None, title=None):
    return {"id": cid, "tags": tags, "prob": prob_id, "stmt": stmt, "sol": sol, "sir": sir or [], "orig": orig or [], "title": title}


UN = bank["UNITS"]
U = [
    {"id": "u1", "title": UN[0][0], "speed": UN[0][1], "lesson": ns["PDE"], "families": [
        {"t": "CFD code structure (theory)", "cards": [
            card("m1q1", "MST-1 Q1 (4 marks)", stmt=mst("m26-1"), sol=TH["Theory 1"] + key_sec("MST-1 Q1 (4"), sir=pages(1, 1), orig=["img/paper/qp_p1.png"], title="Flow chart of a CFD code"),
            card("a1a", "April 2025 Q1(a) (7 marks)", stmt="<p>Draw the basic structure of computational fluid dynamics code using flow chart.</p>", sol=TH["Theory 1"], sir=pages(1, 1), orig=[APR(1)], title="Flow chart of a CFD code")]},
        {"t": "Type of a PDE", "cards": [
            card("eul", "April 2025 Q1(b) (7 marks)", prob_id="euler", sir=None, orig=[APR(1)]),
            card("m1q2", "MST-1 Q2 (6 marks)", prob_id="m1q2", orig=["img/paper/qp_p1.png"]),
            card("a1c", "April 2025 Q1(c) (7 marks), same as A1 Q1", prob_id="pde", orig=[APR(1), ASG("a1_p1")])]}]},
    {"id": "u2", "title": UN[1][0], "speed": UN[1][1], "lesson": ns["GAUSS"] + ns["RECIPE_FDM"] + ns["RECIPE_TRANS"], "families": [
        {"t": "Accuracy of a finite difference solution (theory)", "cards": [
            card("a2a", "April 2025 Q2(a) (7 marks)", stmt="<p>Explain the accuracy of finite difference solutions on the basis of (i) Consistency (ii) Stability and (iii) Convergence.</p>", sol=TH["Theory 3"], sir=pages(4, 4), orig=[APR(1)], title="Consistency, stability, convergence")]},
        {"t": "Steady FDM with a heat source", "cards": [
            card("a2b", "April 2025 Q2(b) (7 marks)", prob_id="q2b", orig=[APR(1)]),
            card("m1q3", "MST-1 Q3 (10 marks)", prob_id="m1q3", orig=["img/paper/qp_p1.png"]),
            card("a1q2", "A1 Q2 (case 1)", prob_id="a1q2", orig=[ASG("a1_p1")]),
            card("a1q2b", "A1 Q2 (case 2)", prob_id="a1q2b", orig=[ASG("a1_p1")])]},
        {"t": "Transient FDM, implicit and explicit (and Crank-Nicolson)", "cards": [
            card("a2c", "April 2025 Q2(c) (7 marks)", prob_id="q2c", orig=[APR(2)]),
            card("m1q4", "MST-1 Q4 (10 marks)", prob_id="m1q4", orig=["img/paper/qp_p1.png"]),
            card("a1q3e", "A1 Q3, explicit", prob_id="a1q3e", orig=[ASG("a1_p1"), ASG("a1_p2")]),
            card("a1q3i", "A1 Q3, implicit", prob_id="a1q3i", orig=[ASG("a1_p1"), ASG("a1_p2")]),
            card("cn", "Crank-Nicolson (in sir's deck, not yet asked)", prob_id="cn")]}]},
    {"id": "u3", "title": UN[2][0], "speed": UN[2][1], "lesson": ns["RECIPE_FVM"], "families": [
        {"t": "General procedure of FVM (theory)", "cards": [
            card("a3a", "April 2025 Q3(a) (7 marks)", stmt="<p>Explain the general solution procedure of finite volume method for diffusion problem.</p>", sol=TH["Theory 4"], sir=pages(12, 12), orig=[APR(2)], title="FVM procedure"),
            card("m2q1a", "MST-2 Q1(a) (4 marks)", stmt=mst("m26b-1a"), sol=TH["Theory 4"] + key_sec("MST-2 Q1(a)"), orig=["img/paper/qp_p2.png"], title="FVM procedure")]},
        {"t": "Steady FVM", "cards": [
            card("a3b", "April 2025 Q3(b) (7 marks)", prob_id="q3b", orig=[APR(2)]),
            card("a2q1", "A2 Q1", prob_id="a2q1", orig=[ASG("a2_p1")])]},
        {"t": "Fin", "cards": [
            card("a2q2", "MST-2 Q1(b) (6 marks) = A2 Q2, word for word", prob_id="a2q2", orig=["img/paper/qp_p2.png", ASG("a2_p1")])]},
        {"t": "Unsteady FVM", "cards": [
            card("a3c", "April 2025 Q3(c) (7 marks)", prob_id="q3c", orig=[APR(2)]),
            card("a2q3e", "MST-2 Q1(c) (6 marks) = A2 Q3(i), explicit", prob_id="a2q3e", orig=["img/paper/qp_p2.png", ASG("a2_p2")]),
            card("a2q3i", "A2 Q3(ii), implicit", prob_id="a2q3i", orig=[ASG("a2_p2")])]}]},
    {"id": "u4", "title": UN[3][0], "speed": UN[3][1], "lesson": ns["RECIPE_CD"], "families": [
        {"t": "Assessment of CDS (theory)", "cards": [
            card("a4a", "April 2025 Q4(a) (7 marks)", stmt="<p>Explain the assessment of the central differencing scheme for convection-diffusion problem on the basis of the different properties of discretization scheme: (i) Conservativeness (ii) Boundedness and (iii) Transportiveness.</p>", sol=TH["Theory 5"], sir=pages(21, 22), orig=[APR(2)], title="CDS properties")]},
        {"t": "CDS numerical", "cards": [
            card("a4b", "April 2025 Q4(b) (7 marks)", prob_id="q4b", orig=[APR(3)]),
            card("m2q2a", "MST-2 Q2(a) (10 marks)", prob_id="m2q2a", orig=["img/paper/qp_p2.png"]),
            card("a3q1", "A3 Q1", prob_id="a3q1", orig=[ASG("a3_p1")])]},
        {"t": "UDS numerical", "cards": [
            card("a4c", "April 2025 Q4(c) (7 marks)", prob_id="q4c", orig=[APR(3)]),
            card("m2q2b", "MST-2 Q2(b) (10 marks)", prob_id="m2q2b", orig=["img/paper/qp_p2.png"]),
            card("a3q2", "A3 Q2", prob_id="a3q2", orig=[ASG("a3_p1"), ASG("a3_p2")])]},
        {"t": "QUICK (optional)", "cards": [card("a3q3", "A3 Q3", prob_id="quick", orig=[ASG("a3_p2")])]}]},
    {"id": "u5", "title": UN[4][0], "speed": UN[4][1], "lesson": ns["RECIPE_SIMPLE"], "families": [
        {"t": "SIMPLE algorithm (theory)", "cards": [
            card("a5a", "April 2025 Q5(a) (7 marks)", stmt="<p>Draw the general solution methodology of SIMPLE algorithm for pressure-velocity coupling in steady flow using flow chart.</p>", sol=TH["Theory 6"], sir=pages(31, 31), orig=[APR(3)], title="SIMPLE flow chart")]},
        {"t": "SIMPLE, 3 nodes", "cards": [card("a5b", "April 2025 Q5(b) (7 marks) = A3 Q4 = sir's Unit V example", prob_id="q5b", orig=[APR(3), ASG("a3_p3")])]},
        {"t": "SIMPLE, 4 nodes", "cards": [card("a5c", "April 2025 Q5(c) (7 marks) = A3 Q5", prob_id="q5c", orig=[APR(4), ASG("a3_p3")])]},
        {"t": "SIMPLE, tapering duct", "cards": [card("a3q6", "A3 Q6", prob_id="a3q6", orig=[ASG("a3_p3")])]}]},
]
if PUBLIC:
    for u in U:
        for f in u["families"]:
            for c in f["cards"]: c["sir"] = []; c["orig"] = []
    for p in P.values(): p["sir"] = []
ALLP = {k: v for k, v in P.items()}
DATA = {"units": U, "problems": ALLP, "pack": D_PACK, "cheat": ns["CHEAT"], "exam": ns["EXAM"], "public": PUBLIC, "exam_at": "2026-12-09T14:00:00+05:30",
        "papers": ([] if PUBLIC else [("April 2025 question paper", [APR(i) for i in (1, 2, 3, 4)]), ("MST-1 and MST-2 2026", ["img/paper/qp_p1.png", "img/paper/qp_p2.png"]),
                                      ("Assignments 1 to 3", [ASG(n) for n in ("a1_p1", "a1_p2", "a2_p1", "a2_p2", "a3_p1", "a3_p2", "a3_p3")]),
                                      ("Sir's April 2025 solution (40 pages)", [f"img/apr25/s{i:02d}.png" for i in range(1, 41)])])}

CSS = ns["CSS"]
JS = r"""
const D = DATA; const $ = s => document.querySelector(s);
const store = {get(k, d){ try { return JSON.parse(localStorage.getItem('cfd2:' + k)) ?? d } catch(e){ return d } }, set(k, v){ localStorage.setItem('cfd2:' + k, JSON.stringify(v)) }};
function math(el){ if (window.renderMathInElement) renderMathInElement(el, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}], throwOnError:false}) }
const key = c => c.prob || c.id;
function counts(u){ let a = 0, b = 0; u.families.forEach(f => f.cards.forEach(c => { b++; if (store.get('w:' + key(c), false)) a++ })); return [a, b] }
function side(cur){
  let A = 0, B = 0; D.units.forEach(u => { const [a, b] = counts(u); A += a; B += b });
  let h = '<h1>ME46220 CFD</h1><div id="cd"></div><div class="bar"><i style="width:' + Math.round(100 * A / B) + '%"></i></div><div class="note" style="color:#aab">' + A + ' of ' + B + ' written by hand</div>';
  const link = (id, t, extra) => '<a href="#' + id + '" class="' + (cur === id ? 'on' : '') + '">' + t + (extra ? '<span class="ck">' + extra + '</span>' : '') + '</a>';
  h += link('home', 'Start here');
  D.units.forEach(u => { const [a, b] = counts(u); h += link(u.id, u.title.replace(/^(Unit \d): .*/, '$1') + ': ' + u.title.replace(/^Unit \d: /, '').slice(0, 26), a + '/' + b) });
  h += link('cheat', 'Cheat sheet') + link('exam', 'Exam-day plan') + (D.public ? '' : link('papers', 'Papers and solution scans'));
  $('#side').innerHTML = h;
}
function tick(){ const t = new Date(D.exam_at) - new Date(); const el = $('#cd'); if (!el) return; if (t < 0) { el.textContent = 'exam time'; return } el.textContent = 'exam in ' + Math.floor(t / 36e5) + 'h ' + Math.floor(t % 36e5 / 6e4) + 'm' }
function tog(id){ document.getElementById(id).classList.toggle('hid') }
function check(id){
  const p = D.problems[id]; let ok = 0;
  p.inputs.forEach((x, i) => { const el = document.getElementById(id + '_' + i); const v = parseFloat(el.value); el.className = isNaN(v) ? '' : (Math.abs(v - x.ans) <= x.tol ? 'ok' : 'no'); if (el.className === 'ok') ok++ });
  document.getElementById(id + '_res').textContent = ok + ' of ' + p.inputs.length + ' right';
}
function reveal(id){ const p = D.problems[id]; p.inputs.forEach((x, i) => { const el = document.getElementById(id + '_' + i); el.value = Math.round(x.ans * 1000) / 1000; el.className = 'ok' }); document.getElementById(id + '_res').textContent = 'answers shown' }
function wtick(k, v){ store.set('w:' + k, v); side(location.hash.slice(1)) }
function imgs(list){ return list.map(s => '<img class="pg" loading="lazy" src="' + s + '">').join('') }
function origBtn(c, id){ return c.orig.length ? '<button onclick="tog(\'' + id + '_orig\')">Original question (scan)</button>' : '' }
function origBox(c, id){ return c.orig.length ? '<div class="hid" id="' + id + '_orig">' + imgs(c.orig) + '</div>' : '' }
function card(c){
  const k = key(c); const tagline = '<div class="note" style="margin:0 0 4px"><b>' + c.tags + '</b></div>';
  if (c.prob) {
    const p = D.problems[c.prob]; let h = '<div class="card">' + tagline + '<h4>' + p.title + '</h4><div class="stmt">' + p.stmt + '</div><div class="row">';
    p.inputs.forEach((x, i) => h += '<label>' + x.label + '<br><input id="' + c.prob + '_' + i + '" inputmode="decimal"></label>');
    h += '</div><button class="pri" onclick="check(\'' + c.prob + '\')">Check</button><span class="note" id="' + c.prob + '_res"></span>';
    if (p.hint) h += '<button onclick="tog(\'' + c.prob + '_hint\')">Hint</button>';
    h += '<button onclick="reveal(\'' + c.prob + '\')">Show answers</button>';
    const sir = p.sir.length ? p.sir : c.sir;
    if (sir.length) h += '<button onclick="tog(\'' + c.prob + '_sir\')">Sir\'s own solution (handwritten)</button>';
    if (p.pack) h += '<button onclick="tog(\'' + c.prob + '_pack\')">Worked solution</button>';
    h += origBtn(c, c.prob);
    h += '<label style="margin-left:8px"><input type="checkbox" ' + (store.get('w:' + k, false) ? 'checked' : '') + ' onchange="wtick(\'' + k + '\', this.checked)"> I wrote it by hand</label>';
    if (p.hint) h += '<div class="hid note" id="' + c.prob + '_hint">Hint: ' + p.hint + '</div>';
    if (sir.length) h += '<div class="hid" id="' + c.prob + '_sir">' + imgs(sir) + '</div>';
    if (p.pack) h += '<div class="hid" id="' + c.prob + '_pack">' + D.pack[p.pack] + '</div>';
    return h + origBox(c, c.prob) + '</div>';
  }
  let h = '<div class="card">' + tagline + '<h4>' + (c.title || '') + '</h4><div class="stmt">' + c.stmt + '</div>';
  h += '<button class="pri" onclick="tog(\'' + c.id + '_sol\')">Answer (sir\'s wording)</button><button onclick="document.getElementById(\'' + c.id + '_sol\').classList.toggle(\'blur\')">Cover / uncover</button>';
  if (c.sir.length) h += '<button onclick="tog(\'' + c.id + '_sir\')">Sir\'s own solution (handwritten)</button>';
  h += origBtn(c, c.id);
  h += '<label style="margin-left:8px"><input type="checkbox" ' + (store.get('w:' + k, false) ? 'checked' : '') + ' onchange="wtick(\'' + k + '\', this.checked)"> I wrote it by hand</label>';
  h += '<div class="hid" id="' + c.id + '_sol">' + c.sol + '</div>';
  if (c.sir.length) h += '<div class="hid" id="' + c.id + '_sir">' + imgs(c.sir) + '</div>';
  return h + origBox(c, c.id) + '</div>';
}
function route(){
  const id = location.hash.slice(1) || 'home'; side(id); let h = '';
  if (id === 'home') {
    h = '<h2>ME46220 CFD: every question, unit by unit</h2><div class="top"><b>How to use:</b> pick a unit, speed-read the listed slides of sir\'s deck, then go down the page. Same-domain questions are grouped (April 2025 PYQ, MSTs, assignments). For each: attempt on paper, type your final numbers to check, then open sir\'s solution or the worked solution, and tick <i>I wrote it by hand</i>.<br><br><b>Order:</b> Unit 1, 2, 3, 4, 5. Theory first in each unit, then numericals. The April 2025 paper is the closest thing to tomorrow\'s paper (it is the only past end-sem I have).</div>' +
      '<h3>Units</h3><ol>' + D.units.map(u => { const [a, b] = counts(u); return '<li><a href="#' + u.id + '">' + u.title + '</a> (' + a + '/' + b + ')</li>' }).join('') + '</ol>' +
      '<p class="note">Numbers on this site were re-derived by an independent check and reproduce the answers printed in sir\'s own April 2025 solution (8 of 8).</p>';
  } else if (id === 'cheat') h = D.cheat;
  else if (id === 'exam') h = D.exam;
  else if (id === 'papers' && !D.public) h = '<h2>Papers and solution scans</h2>' + D.papers.map(g => '<h3>' + g[0] + '</h3>' + imgs(g[1])).join('');
  else {
    const u = D.units.find(x => x.id === id);
    if (!u) { h = '<p>Not found.</p>' } else {
      h = '<h2>' + u.title + '</h2><div class="top"><b>Speed-read first:</b> ' + u.speed + '</div><p><button onclick="tog(\'lesson\')">Show / hide the recipe and lesson for this unit</button></p><div id="lesson">' + u.lesson + '</div>';
      u.families.forEach(f => { h += '<h3>' + f.t + '</h3>' + f.cards.map(card).join('') });
    }
  }
  $('#main').innerHTML = h; math($('#main')); window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route); window.addEventListener('load', () => { route(); tick(); setInterval(tick, 30000) });
"""
page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>ME46220 CFD: unit-wise PYQ practice</title>"
        "<link rel='stylesheet' href='vendor/katex/katex.min.css'><style>" + CSS + "</style></head><body><div id='side'></div><div id='main'></div>"
        "<script src='vendor/katex/katex.min.js'></script><script src='vendor/katex/contrib/auto-render.min.js'></script>"
        "<script>const DATA=" + json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/") + ";</script><script>" + JS + "</script></body></html>")
(SITE / "index.html").write_text(page, encoding="utf-8")
n_cards = sum(len(f["cards"]) for u in U for f in u["families"])
print("wrote", SITE / "index.html", len(page), "bytes;", len(U), "units,", n_cards, "question cards")
