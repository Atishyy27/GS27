"""Two exam-style mock papers as one site page (mock.html, KaTeX), with Show-solution toggles and WHY lines.
Numbers come from the compute parts of gen_mock.py (Mock 2) and gen_mock1.py (Mock 1); both were re-derived by
two independent checkers on 9 Dec 2026 (14/14 and 89/89 match).
Run: python -I tools/gen_mock_site.py <site-dir> [<site-dir> ...]   (writes mock.html, adds a 'Mock papers' button to index.html)
"""
import sys, re, time, pathlib, html as H
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
LOGF = pathlib.Path.home() / "claude-logs" / f"gen_mock_site-{time.strftime('%Y%m%d-%H%M%S')}.log"
def log(m):
    print(m); LOGF.open("a", encoding="utf-8").write(m + "\n")

def compute(name, marker):
    ns = {"__file__": str(HERE / name)}
    exec((HERE / name).read_text(encoding="utf-8").split(marker)[0], ns)
    return ns
M2 = compute("gen_mock.py", "# ---------------- render")
M1 = compute("gen_mock1.py", "# --------------------------------------------------------------------------- HTML")
gauss = M1["gauss"]

def f(x, n=3):
    if abs(x - round(x)) < 1e-9: return str(int(round(x)))
    return f"{x:.{n}f}".rstrip("0").rstrip(".")

def T(_tpl, **kw):
    s = _tpl
    for k, v in kw.items(): s = s.replace("«" + k + "»", str(v))
    assert "«" not in s, s[:200]
    return s

def lhs(row, names):
    out = ""
    for a, n in zip(row, names):
        if abs(a) < 1e-12: continue
        mag = "" if abs(abs(a) - 1) < 1e-12 else f(abs(a), 4)
        out += (" - " if a < 0 else (" + " if out else "")) + mag + n
    return out.strip().lstrip("+ ").replace("- ", "-", 1) if out.strip().startswith("-") else out.strip()

def system(A, b, names):
    rows = [lhs(A[i], names) + " &= " + f(b[i], 4) for i in range(len(b))]
    return "$$\\begin{aligned}" + " \\\\ ".join(rows) + "\\end{aligned}$$"

def gsteps(A, b, names):
    st, x = gauss(A, b, names)
    lines = []
    for s in st:
        m = re.match(r"R(\d+) - \((.+?)\) R(\d+): (.*) = (.*)", s)
        lhs_ = m.group(4)
        for nm in names: lhs_ = lhs_.replace(nm, nm.replace("T", "T_").replace("P'", "P'_"))
        lines.append(f"$R_{m.group(1)} \\leftarrow R_{m.group(1)} - ({m.group(2)})R_{m.group(3)}:\\;\\; {lhs_} = {m.group(5)}$")
    return "<br>".join(lines), x

def tbl(head, rows):
    return '<table class="t"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"

def why(s): return f'<div class="why"><b>Why:</b> {s}</div>'
def chk(s): return f'<div class="chk"><b>Check (write this line):</b> {s}</div>'
def step(t, body): return f'<div class="st"><b>{t}</b> {body}</div>'

def part(label, marks, q, sol, co=""):
    return (f'<div class="part"><div class="pq"><span class="pl">{label}</span><div class="ptxt">{q}</div><span class="pm">{marks}</span></div>'
            f'<details class="sol"><summary>Show solution</summary><div class="sbody">{sol}</div></details></div>')

def question(no, unit, parts): return f'<section class="qn"><h3>Q.{no} <span class="un">(Unit {unit})</span></h3>{"".join(parts)}</section>'

FLOW_CFD = ('<div class="flow"><div class="fb"><b>PRE-PROCESSOR</b><ul><li>Geometry and computational domain</li><li>Grid / mesh generation</li><li>Physical models (laminar, turbulent, heat transfer)</li><li>Fluid and solid properties</li><li>Initial and boundary conditions</li></ul></div><div class="fa">&#8594;</div>'
            '<div class="fb"><b>SOLVER</b><ul><li>Integrate governing equations over each CV</li><li>Discretise into algebraic equations (CDS, UDS, QUICK; explicit / implicit)</li><li>Pressure-velocity coupling (SIMPLE, SIMPLEC, PISO)</li><li>Solve iteratively to the convergence criterion</li></ul></div><div class="fa">&#8594;</div>'
            '<div class="fb"><b>POST-PROCESSOR</b><ul><li>Grid display, contour and vector plots</li><li>Line, 2-D and 3-D surface plots</li><li>Particle tracking, animation</li><li>Export data</li></ul></div></div>')
FLOW_SIMPLE = '<div class="vflow">' + "".join(f'<div class="vb">{s}</div><div class="va">&#8595;</div>' for s in [
    "START: guess pressure field $P^*$ (and $u^*$, $\\phi^*$)",
    "Solve discretised momentum equations for $u^*$: $\\;a_e u^*_e = \\sum a_{nb}u^*_{nb} + (P^*_P - P^*_E)A_e + b$",
    "Solve pressure-correction equation for $P'$: $\\;a_P P'_P = a_E P'_E + a_W P'_W + b'$, with $b'$ = mass imbalance of $u^*$",
    "Correct: $P = P^* + \\alpha_P P'$, $\\;u_e = u^*_e + d_e(P'_P - P'_E)$, $\\;d_e = A_e/a_e$",
    "Solve other transport equations ($T$, $k$, $\\varepsilon$) if needed"]) + '<div class="vb">Converged? ($b\' \\to 0$, residuals small) &nbsp; NO: set $P^* = P$, $u^* = u$ and go back to step 2 &nbsp;|&nbsp; YES: STOP</div></div>'


# ---------------- Given / To find / figures for every numerical
SV = 'xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;color:inherit" font-family="Georgia,serif" font-size="13" fill="currentColor"'
def fig_line(n, xl, left, right, flow=None, cap=""):
    W, m = 640, 90; xs = [m + i * (W - 2 * m) / (n - 1) for i in range(n)]; y = 70
    g = [f'<svg viewBox="0 0 {W} 150" {SV}>']
    g.append(f'<rect x="{xs[0]}" y="{y-22}" width="{(xs[1]-xs[0])/2}" height="44" fill="#7aa7e0" opacity=".25"/><rect x="{(xs[-2]+xs[-1])/2}" y="{y-22}" width="{(xs[-1]-xs[-2])/2}" height="44" fill="#7aa7e0" opacity=".25"/>')
    g.append(f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="currentColor" stroke-width="2"/>')
    for i in range(n - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        g.append(f'<line x1="{xm}" y1="{y-22}" x2="{xm}" y2="{y+22}" stroke="currentColor" stroke-dasharray="4 3"/>')
    for i, x in enumerate(xs):
        g.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#1f5fbf"/><text x="{x}" y="{y-28}" text-anchor="middle" font-weight="bold">{i+1}</text><text x="{x}" y="{y+40}" text-anchor="middle">{xl[i]}</text>')
    g.append(f'<text x="{(xs[0]+xs[1])/2}" y="{y+58}" text-anchor="middle" font-size="11">&#8592; &#916;x &#8594;</text>')
    for j, t in enumerate(left): g.append(f'<text x="{xs[0]-10}" y="{y-6+16*j}" text-anchor="end" font-size="12">{t}</text>')
    for j, t in enumerate(right): g.append(f'<text x="{xs[-1]+10}" y="{y-6+16*j}" font-size="12">{t}</text>')
    if flow: g.append(f'<line x1="{xs[1]}" y1="18" x2="{xs[-2]}" y2="18" stroke="#c0392b" stroke-width="2"/><polygon points="{xs[-2]},12 {xs[-2]+12},18 {xs[-2]},24" fill="#c0392b"/><text x="{(xs[1]+xs[-2])/2}" y="12" text-anchor="middle" fill="#c0392b">{flow}</text>')
    g.append(f'<text x="{W/2}" y="146" text-anchor="middle" font-size="11" opacity=".8">{cap or "nodes on the boundaries; dashed = control-volume faces; shaded = half CVs at the boundary nodes"}</text></svg>')
    return '<div class="fig">' + "".join(g) + "</div>"
def fig_fin(n, xl):
    W = 640; x0, x1 = 120, 540; xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    g = [f'<svg viewBox="0 0 {W} 170" {SV}>', '<rect x="70" y="20" width="50" height="120" fill="#999" opacity=".5"/>',
         *[f'<line x1="70" y1="{24+12*k}" x2="82" y2="{12+12*k}" stroke="currentColor"/>' for k in range(10)],
         f'<rect x="{x0}" y="62" width="{x1-x0}" height="36" fill="#e2b36b" opacity=".55" stroke="currentColor"/>',
         '<text x="95" y="158" text-anchor="middle" font-size="12">wall 150 &#176;C</text>']
    for i, x in enumerate(xs):
        g.append(f'<circle cx="{x}" cy="80" r="5" fill="#1f5fbf"/><text x="{x}" y="56" text-anchor="middle" font-weight="bold">{i+1}</text><text x="{x}" y="116" text-anchor="middle" font-size="12">{xl[i]}</text>')
    g.append(f'<text x="{(x0+x1)/2}" y="22" text-anchor="middle" font-size="12">air: h = 20 W/m&#178;K, T&#8734; = 30 &#176;C (all around)</text>')
    g.append(f'<text x="{x1+8}" y="84" font-size="12">tip insulated</text></svg>')
    return '<div class="fig">' + "".join(g) + "</div>"
def fig_duct(nodes, areas, uin, pout, taper=False):
    W = 640; n = len(nodes); step_ = 420 / (n - 1); fx = [150 + i * step_ for i in range(n)]
    faces = [x - step_ / 2 for x in fx[:-1]] + [fx[-1] - step_ / 2]
    faces = [fx[i] - step_ / 2 for i in range(n)]
    hs = [30 * (areas[min(i, len(areas)-1)] / areas[0]) if taper else 30 for i in range(n)]
    g = [f'<svg viewBox="0 0 {W} 175" {SV}>']
    top = " ".join(f"{faces[i]},{85-hs[i]}" for i in range(n)) + f" {fx[-1]+40},{85-hs[-1]}"
    bot = " ".join(f"{faces[i]},{85+hs[i]}" for i in range(n)) + f" {fx[-1]+40},{85+hs[-1]}"
    g.append(f'<polyline points="{top}" fill="none" stroke="currentColor" stroke-width="2"/><polyline points="{bot}" fill="none" stroke="currentColor" stroke-width="2"/>')
    nf = len(areas) if taper else n
    for i in range(nf):
        f_ = faces[i]
        g.append(f'<line x1="{f_}" y1="51" x2="{f_}" y2="119" stroke="#c0392b" stroke-dasharray="3 3"/><polygon points="{f_+7},85 {f_-5},79 {f_-5},91" fill="#c0392b"/><text x="{f_}" y="138" text-anchor="middle" fill="#c0392b" font-size="12">u{i+1}</text>')
        if taper: g.append(f'<text x="{f_}" y="155" text-anchor="middle" font-size="11">A{i+1} = {areas[i]}</text>')
    for i, x in enumerate(fx):
        g.append(f'<circle cx="{x}" cy="85" r="6" fill="#1f5fbf"/><text x="{x}" y="42" text-anchor="middle" font-weight="bold">{nodes[i]}</text>')
    g.append(f'<text x="8" y="80" font-size="12">inlet u1</text><text x="8" y="96" font-size="12">= {uin} m/s</text><text x="{fx[-1]+12}" y="36" font-size="12">P{nodes[-1]} = {pout} Pa</text>')
    g.append(f'<text x="{W/2}" y="170" text-anchor="middle" font-size="11" opacity=".8">staggered grid: pressure at nodes (blue), velocity at faces (red)</text></svg>')
    return '<div class="fig">' + "".join(g) + "</div>"
def fig_regions(var, lo, hi, cuts, labels):
    W, m = 640, 60; X = lambda v: m + (v - lo) / (hi - lo) * (W - 2 * m)
    cols = {"Elliptic": "#3a7bd5", "Parabolic": "#e67e22", "Hyperbolic": "#27ae60"}
    g = [f'<svg viewBox="0 0 {W} 90" {SV}>']
    pts = [lo] + cuts + [hi]
    for i in range(len(pts) - 1):
        a, b = X(pts[i]), X(pts[i + 1]); lab = labels[i]
        g.append(f'<rect x="{a}" y="30" width="{b-a}" height="18" fill="{cols[lab]}" opacity=".55"/><text x="{(a+b)/2}" y="24" text-anchor="middle" font-size="12">{lab}</text>')
    for c in cuts: g.append(f'<line x1="{X(c)}" y1="26" x2="{X(c)}" y2="52" stroke="{cols["Parabolic"]}" stroke-width="3"/><text x="{X(c)}" y="68" text-anchor="middle" font-size="12">{var} = {c} (parabolic)</text>')
    g.append(f'<text x="{X(lo)}" y="84" text-anchor="middle">{var} = {lo}</text><text x="{X(hi)}" y="84" text-anchor="middle">{var} = {hi}</text></svg>')
    return '<div class="fig">' + "".join(g) + "</div>"
def given(items, tofind, fig=""):
    return ('<div class="given"><div><b>Given:</b><ul>' + "".join(f"<li>{x}</li>" for x in items) + '</ul></div><div><b>To find:</b> ' + tofind + "</div></div>" + fig +
            '<div class="soln"><b>Solution:</b></div>')
PRE = [
 given(["$x\\phi_{xx} + 4\\phi_{xy} + x\\phi_{yy} = 0$", "region $-3 < x < 3$"], "the type of the PDE (elliptic / parabolic / hyperbolic) in each part of the region.", fig_regions("x", -3, 3, [-2, 2], ["Elliptic", "Hyperbolic", "Elliptic"])),
 given(["$L = 4$ mm, $\\Delta x = 1$ mm, $\\Delta t = 2.5$ s", "$k = 0.5$ W/mK, $\\rho = 1000$ kg/m³, $c = 2500$ J/kgK", "IC: $T(x,0) = 20$°C", "BC: $dT/dx = 0$ at $x = 0$; $T = 200$°C at $x = 4$ mm", "scheme: FTCS, fully implicit ($\\theta = 1$)"], "$T_1 \\dots T_5$ after the first time step ($t = 2.5$ s).",
       fig_line(5, ["0", "1", "2", "3", "4 mm"], ["dT/dx = 0", "(insulated)"], ["T = 200 &#176;C"])),
 given(["fin: $L = 4$ cm, thickness $t = 2$ mm, breadth $b = 10$ cm", "$k = 40$ W/mK, $h = 20$ W/m²K", "$T_b = 150$°C, $T_\\infty = 30$°C, tip insulated", "4 equal CVs, $P = 2b$"], "$T_1 \\dots T_5$ and the heat loss $Q$ from the fin.", fig_fin(5, ["0", "1", "2", "3", "4 cm"])),
 given(["$L = 0.4$ m, $u = 0.2$ m/s, $\\rho = 1.0$ kg/m³, $\\Gamma = 0.05$ kg/m.s", "$x = 0$: heat flux $q = 20$ W/m² in; $x = L$: $T = 40$°C", "4 equal CVs, upwind (UDS)"], "$T_1 \\dots T_5$.",
       fig_line(5, ["0", "0.1", "0.2", "0.3", "0.4 m"], ["q = 20 W/m&#178;", "(in)"], ["T = 40 &#176;C"], flow="flow u = 0.2 m/s")),
 given(["face areas $A_1 = 0.2$, $A_2 = 0.15$, $A_3 = 0.1$ m²", "$u_1 = 3$ m/s, $P_C = 20$ Pa", "$d_2 = 1.0$, $d_3 = 1.5$", "guessed $u_2^* = 5$, $u_3^* = 8$ m/s; $P^*_A = P^*_B = 0$"], "corrected $P_A$, $P_B$, $u_2$, $u_3$ (one SIMPLE pass).",
       fig_duct(["A", "B", "C"], [0.2, 0.15, 0.1], 3, 20, taper=True)),
 given(["$\\phi_{xx} + 2\\phi_{xy} + y\\phi_{yy} = 0$", "region $-2 \\le y \\le 2$"], "the type of the PDE in each part of the region and the characteristic slopes $dy/dx$.", fig_regions("y", -2, 2, [1], ["Hyperbolic", "Elliptic"])),
 given(["$L = 0.4$ m, 4 divisions ($\\Delta x = 0.1$ m), $k = 2$ W/m°C", "generation $q_G = 800 - 4T$ W/m³", "$T(0) = 100$°C; heater flux $q = 500$ W/m² into the slab at $x = L$"], "$T_1 \\dots T_5$ and the heat flux at $x = 0$.",
       fig_line(5, ["0", "0.1", "0.2", "0.3", "0.4 m"], ["T = 100 &#176;C"], ["q = 500 W/m&#178;", "(in)"])),
 given(["half slab $0 \\le x \\le a$, $a = 0.08$ m, 4 equal CVs", "$k = 2.5$ W/mK, $\\rho = 1200$ kg/m³, $c = 25$ J/kgK", "$T_i = 150$°C; surface: $h = 25$ W/m²°C, $T_\\infty = 30$°C", "FTCS fully explicit, $\\Delta t = 1.5$ s"], "(i) $\\Delta t_{max}$ for stability; (ii) $T_1 \\dots T_5$ after 2 time steps.",
       fig_line(5, ["0", "0.02", "0.04", "0.06", "0.08 m"], ["mid-plane", "dT/dx = 0"], ["h = 25, T&#8734; = 30 &#176;C", "(convection)"])),
 given(["$L = 0.4$ m, $u = 0.5$ m/s, $\\rho = 1.2$ kg/m³, $\\Gamma = 0.1$ kg/m.s", "source $S = 50$ W/m³", "$T(0) = 150$°C; insulated at $x = L$", "4 equal CVs, central differencing (CDS)"], "admissibility of CDS ($Pe$) and $T_1 \\dots T_5$.",
       fig_line(5, ["0", "0.1", "0.2", "0.3", "0.4 m"], ["T = 150 &#176;C"], ["dT/dx = 0", "(insulated)"], flow="flow u = 0.5 m/s")),
 given(["constant area, $u_1 = 10$ m/s, $P_D = 5$ Pa", "$d_2 = 1.5$, $d_3 = 2.0$, $d_4 = 2.5$", "guessed $u_2^* = 9$, $u_3^* = 13$, $u_4^* = 8$ m/s; $P^* = 0$ at A, B, C"], "corrected $P_A$, $P_B$, $P_C$ and $u_2$, $u_3$, $u_4$ (one SIMPLE pass).",
       fig_duct(["A", "B", "C", "D"], [1, 1, 1, 1], 10, 5)),
]
_PI = iter(range(10))
def partb(q, sol): return part("(b)",7, q, PRE[next(_PI)] + formbox() + sol)

# ---------------- relevance line (all 30 parts, in call order: Mock 1, Mock 2, Mock 3) and formula boxes (15 numericals)
REP, TWIN, TYPE, BACK = "Repeat (same question, word for word)", "Twin (same type, values changed)", "Same type (new equation)", "Backup theory (in the syllabus, not asked yet)"
REL = [
 (REP, "April 2025 Q1(a), MST-1 Q1"), (TYPE, "April 2025 Q1(b)/(c), MST-1 Q2, A1 Q1"),
 (REP, "April 2025 Q2(a)"), (TWIN, "MST-1 Q4, April 2025 Q2(c), A1 Q3(ii)"),
 (REP, "April 2025 Q3(a), MST-2 Q1(a)"), (TWIN, "MST-2 Q1(b) = A2 Q2"),
 (REP, "April 2025 Q4(a)"), (TWIN, "MST-2 Q2(b) = A3 Q2"),
 (REP, "April 2025 Q5(a)"), (TWIN, "A3 Q6"),
 (BACK, "Unit 1 slides 23-26"), (TYPE, "April 2025 Q1(b)/(c), MST-1 Q2, A1 Q1"),
 (BACK, "Unit 2 slides 39-40"), (TWIN, "A1 Q2, MST-1 Q3"),
 (BACK, "Unit 3 slides 30-36"), (TWIN, "MST-2 Q1(c) = A2 Q3(i)"),
 (BACK, "Unit 4 slides 68-70"), (TWIN, "MST-2 Q2(a) = A3 Q1"),
 (BACK, "Unit 5 notes p1-p7"), (TWIN, "April 2025 Q5(c) = A3 Q5"),
 (BACK, "Unit 1 slides 9-22"), (TYPE, "MST-1 Q2, April 2025 Q1(c), A1 Q1 (textbook form of the velocity potential)"),
 (BACK, "Unit 2 slides 70-76"), (TWIN, "April 2025 Q2(b)"),
 (BACK, "Unit 3 slides 5-7"), (TWIN, "April 2025 Q3(c), A2 Q3(ii)"),
 (BACK, "Unit 4 slides 65-67"), (TWIN, "April 2025 Q4(b)"),
 (BACK, "Unit 5 notes p3-p4, p9"), (TWIN, "April 2025 Q5(b) = A3 Q4"),
]
_REL = iter(REL)
def part(label, marks, q, sol, co=""):
    kind, where = next(_REL)
    tag = f'<div class="rel"><b>{kind}:</b> {where}</div>'
    h = (f'<div class="part"><div class="pq"><span class="pl">{label}</span><div class="ptxt">{q}{tag}</div><span class="pm">{marks}</span></div>'
            f'<details class="sol"><summary>Show solution</summary><div class="sbody">{sol}</div></details></div>')
    ALLPARTS.append(h); return h
ALLPARTS = []
F_CLS = ["$A\\phi_{xx} + B\\phi_{xy} + C\\phi_{yy} = 0$", "$D = B^2 - 4AC$", "$\\dfrac{dy}{dx} = \\dfrac{B \\pm \\sqrt{B^2 - 4AC}}{2A}$", "$D > 0$ hyperbolic, $D = 0$ parabolic, $D < 0$ elliptic"]
F_SIMPLE = ["$u_i^* = u_i(\\text{given}) + d_i(P^*_{I-1} - P^*_I)$", "$a_W = A_wd_w$, $a_E = A_ed_e$, $a_P = a_W + a_E$ (constant area: $A = 1$)", "$b = (Au^*)_w - (Au^*)_e$; inlet $d_1 = 0$; $P'_{outlet} = 0$", "$P = P^* + P'$", "$u_i = u_i^* + d_i(P'_{I-1} - P'_I)$"]
F_CDS = ["$F = \\rho u$, $D = \\Gamma/\\Delta x$, $Pe = F/D \\le 2$", "$a_W = D + F/2$, $a_E = D - F/2$, $a_P = a_W + a_E$, $S_u = S\\Delta x$", "insulated end (half CV): $-(D + F/2)T_{N-1} + (D + F/2)T_N = S\\Delta x/2$"]
FORM = [
 F_CLS,
 ["$\\alpha = k/\\rho c$", "$Fo = \\alpha\\Delta t/\\Delta x^2$", "$-Fo\\,T_{i-1}^{n+1} + (1 + 2Fo)T_i^{n+1} - Fo\\,T_{i+1}^{n+1} = T_i^n$", "insulated end: $T_1 = T_2$; fixed end: $T_N = T_b$"],
 ["$A_c = b\\,t$, $P = 2b$", "interior: $a_W = a_E = kA_c/\\Delta x$, $a_P = 2kA_c/\\Delta x + hP\\Delta x$, $S_u = hP\\Delta x\\,T_\\infty$", "tip (half CV): $a_W = kA_c/\\Delta x$, $a_E = 0$, $a_P = kA_c/\\Delta x + hP\\Delta x/2$, $S_u = hP\\dfrac{\\Delta x}{2}T_\\infty$", "$Q = \\sum hP\\,\\Delta x_{cv}(T - T_\\infty)$", "check: $\\sqrt{hPkA_c}\\,\\theta_b\\tanh(mL)$, $m = \\sqrt{hP/kA_c}$"],
 ["$F = \\rho u$, $D = \\Gamma/\\Delta x$, $Pe = F/D$", "UDS ($F > 0$): $a_W = D + F$, $a_E = D$, $a_P = a_W + a_E$", "flux inlet: $D(T_1 - T_2) = q$; fixed outlet $T_N$ given"],
 F_SIMPLE,
 F_CLS + ["$\\dfrac{dy}{dx} = 1 \\pm \\sqrt{1 - y}$ here"],
 ["$k\\dfrac{T_{i-1} - 2T_i + T_{i+1}}{\\Delta x^2} + q_G = 0$", "$q_G = q_0 + \\beta T$: $-T_{i-1} + \\left(2 - \\dfrac{\\beta\\Delta x^2}{k}\\right)T_i - T_{i+1} = \\dfrac{q_0\\Delta x^2}{k}$", "flux end: $k\\dfrac{T_N - T_{N-1}}{\\Delta x} = q$", "$q_{x=0} = -k\\dfrac{T_2 - T_1}{\\Delta x}$"],
 ["$\\alpha = k/\\rho c$, $Fo = \\alpha\\Delta t/\\Delta x^2$, $Bi = h\\Delta x/k$", "mid-plane: $T_1^{new} = T_1 + 2Fo(T_2 - T_1)$", "interior: $T_i^{new} = Fo\\,T_{i-1} + (1 - 2Fo)T_i + Fo\\,T_{i+1}$", "surface: $T_N^{new} = T_N + 2Fo[(T_{N-1} - T_N) + Bi(T_\\infty - T_N)]$", "$\\Delta t_{max} = \\dfrac{\\Delta x^2}{2\\alpha(1 + Bi)}$"],
 F_CDS,
 F_SIMPLE,
 ["$A = 1 - M_\\infty^2$, $B = 0$, $C = 1$", "$D = B^2 - 4AC = 4(M_\\infty^2 - 1)$", "Mach lines: $\\dfrac{dy}{dx} = \\pm\\dfrac{1}{\\sqrt{M_\\infty^2 - 1}}$"],
 ["$S_u = \\dfrac{q_G\\Delta x^2}{k}$", "$2T_i = T_{i+1} + T_{i-1} + S_u$", "$T_1$, $T_N$ given (Dirichlet)"],
 ["$a_P^0 = \\dfrac{\\rho c\\Delta x}{\\Delta t}$", "interior: $(a_P^0 + 2k/\\Delta x)T_P - \\dfrac{k}{\\Delta x}(T_W + T_E) = a_P^0T_P^0$", "mid-plane (half CV): $(a_P^0/2 + k/\\Delta x)T_1 - \\dfrac{k}{\\Delta x}T_2 = \\dfrac{a_P^0}{2}T_1^0$", "surface (half CV): $(a_P^0/2 + k/\\Delta x + h)T_N - \\dfrac{k}{\\Delta x}T_{N-1} = \\dfrac{a_P^0}{2}T_N^0 + hT_\\infty$"],
 F_CDS[:2] + ["both ends fixed: $\\phi_1$, $\\phi_N$ given"],
 F_SIMPLE,
]
_FORM = iter(FORM)
def formbox():
    return '<div class="fbox"><b>Formulas used:</b><ul>' + "".join(f"<li>{x}</li>" for x in next(_FORM)) + "</ul></div>"

# =========================================================== MOCK 1
K = M1["K"]; u2, u3, u4, u5 = K["u2"], K["u3"], K["u4"], K["u5"]
g2, _ = gsteps(M1["Ar"], M1["br"], ["T1", "T2", "T3", "T4"])
A3, b3 = M1["A3"], M1["b3"]; R3A = A3[1:, 1:]; R3b = b3[1:] - A3[1:, 0] * M1["Tb3"]
g3, _ = gsteps(R3A, R3b, ["T2", "T3", "T4", "T5"])
A4, b4 = M1["A4"], M1["b4"]; R4A = A4[:4, :4]; R4b = b4[:4] - A4[:4, 4] * M1["To4"]
g4, _ = gsteps(R4A, R4b, ["T1", "T2", "T3", "T4"])
Fo2 = u2["Fo"]

m1 = [
question(1, 1, [
 part("(a)", 7, "Draw the basic structure of a computational fluid dynamics code using a flow chart and explain each block.",
  FLOW_CFD + why("a CFD code mirrors how any physics problem is solved: set the problem up (pre-processor), turn the equations into numbers and solve them (solver), then look at the result (post-processor).") +
  '<p class="tip">Marks: three boxes with arrows (2), bullets under each block (5).</p>'),
 partb("The equation $x\\,\\dfrac{\\partial^2\\phi}{\\partial x^2} + 4\\dfrac{\\partial^2\\phi}{\\partial x\\partial y} + x\\,\\dfrac{\\partial^2\\phi}{\\partial y^2} = 0$ holds in $-3 < x < 3$. Predict its mathematical behaviour in the region.",
  step("Compare", "with $A\\phi_{xx} + B\\phi_{xy} + C\\phi_{yy} + \\dots = 0$: $\\;A = x,\\; B = 4,\\; C = x$.") +
  step("Characteristics:", "$A\\left(\\dfrac{dy}{dx}\\right)^2 - B\\dfrac{dy}{dx} + C = 0 \\Rightarrow \\dfrac{dy}{dx} = \\dfrac{B \\pm \\sqrt{B^2-4AC}}{2A}$") +
  step("Discriminant:", "$B^2 - 4AC = 16 - 4x^2 = 4(4 - x^2)$") +
  tbl(["Region", "$B^2-4AC$", "Type", "Characteristics"], [["$-2 < x < 2$", "$> 0$", "<b>Hyperbolic</b>", "two real"], ["$x = \\pm 2$", "$= 0$", "<b>Parabolic</b>", "one: $dy/dx = B/2A = \\pm 1$"], ["$2 < |x| < 3$", "$< 0$", "<b>Elliptic</b>", "none real"]]) +
  step("At $x = 0$:", "$A = C = 0$, the equation is $4\\phi_{xy} = 0$, $B^2-4AC = 16 > 0$: hyperbolic, characteristics are the lines $x$ = const and $y$ = const.") +
  why("the type decides how information travels. Elliptic: every point feels every other (steady diffusion, needs BCs on all sides). Parabolic: marches one way (transient conduction). Hyperbolic: travels along characteristics (waves, supersonic flow). It decides the solution method."))]),
question(2, 2, [
 part("(a)", 7, "Explain the accuracy of finite difference solutions on the basis of (i) consistency (ii) stability (iii) convergence.",
  "<p>Accuracy = how close the numerical solution is to the exact solution of the PDE. Errors: <b>truncation error</b> (higher-order Taylor terms dropped) and <b>round-off error</b>.</p>" +
  step("(i) Consistency:", "the finite difference equation tends to the original PDE as $\\Delta x, \\Delta t \\to 0$, i.e. the truncation error $\\to 0$. Example: $\\dfrac{\\phi_{i+1} - 2\\phi_i + \\phi_{i-1}}{\\Delta x^2} = \\phi_{xx} + O(\\Delta x^2)$.") +
  step("(ii) Stability:", "errors (round-off, initial) do not grow as the solution marches in time or iterates. Explicit FTCS for $\\partial T/\\partial t = \\alpha T_{xx}$ is stable only if $Fo = \\alpha\\Delta t/\\Delta x^2 \\le \\tfrac12$ (conditionally stable); fully implicit is unconditionally stable. Test: all coefficients must stay positive.") +
  step("(iii) Convergence:", "the numerical solution approaches the exact solution as the grid is refined; checked by a grid-independence study.") +
  step("Lax equivalence theorem:", "for a well-posed linear initial-value problem, a consistent scheme converges if and only if it is stable: $\\;$ <b>consistency + stability $\\Leftrightarrow$ convergence</b>.") +
  why("consistency asks 'am I solving the right equation?', stability asks 'do errors stay small?', convergence asks 'do I get the right answer?'. Lax says the first two give the third.")),
 partb("One-dimensional transient conduction in a plane slab, $\\dfrac{\\partial T}{\\partial t} = \\alpha\\dfrac{\\partial^2 T}{\\partial x^2}$, $0 \\le x \\le 4$ mm. Initially $T = 20$°C. For $t > 0$: $dT/dx = 0$ at $x = 0$ and $T = 200$°C at $x = 4$ mm. $k = 0.5$ W/mK, $\\rho = 1000$ kg/m³, $c = 2500$ J/kgK. Find the temperature distribution after the first time step using FDM with the FTCS fully implicit scheme. Take $\\Delta x = 1$ mm, $\\Delta t = 2.5$ s.",
  step("GDE:", "$\\dfrac{\\partial T}{\\partial t} = \\alpha\\dfrac{\\partial^2 T}{\\partial x^2}$; BC: $dT/dx = 0$ at $x = 0$, $T = 200$ at $x = 4$ mm; IC: $T = 20$.") + why("the GDE is an energy balance on a thin slice: rate of heat stored = net heat conducted in.") +
  step("Step I:", T("$\\alpha = k/\\rho c = 0.5/(1000 \\times 2500) = 2\\times10^{-7}$ m²/s; $N = 4$ divisions, 5 nodes ($x$ = 0, 1, 2, 3, 4 mm); $Fo = \\alpha\\Delta t/\\Delta x^2 = 2\\times10^{-7}\\times 2.5/(10^{-3})^2 = «fo»$", fo=f(Fo2))) +
  step("Step II (fully implicit, $\\theta = 1$):", T("$\\dfrac{T_i^{n+1} - T_i^n}{\\Delta t} = \\alpha\\dfrac{T_{i-1}^{n+1} - 2T_i^{n+1} + T_{i+1}^{n+1}}{\\Delta x^2} \\Rightarrow -Fo\\,T_{i-1}^{n+1} + (1+2Fo)T_i^{n+1} - Fo\\,T_{i+1}^{n+1} = T_i^n$, i.e. $-«a»T_{i-1} + «b»T_i - «a»T_{i+1} = T_i^n$", a=f(Fo2), b=f(1 + 2 * Fo2))) +
  why("FTCS = Forward difference in Time, Central difference in Space (both from Taylor series). Implicit = the space derivative is taken at the NEW time level, so neighbours are unknown together: one matrix per time step, but stable for any $\\Delta t$. Explicit would be direct but needs $Fo \\le \\tfrac12$.") +
  step("Step III (boundary rows):", "node 1 insulated: $(T_2 - T_1)/\\Delta x = 0 \\Rightarrow T_1 - T_2 = 0$; node 5: $T_5 = 200$.") + why("insulated means no heat crosses, so the slope $dT/dx = 0$; a first-order one-sided difference gives $T_1 = T_2$.") +
  step("Step IV (system, $T^n = 20$ inside; known $Fo\\,T_5$ moved to the right of row 4):", system(M1["Ar"], M1["br"], ["T_1", "T_2", "T_3", "T_4"])) +
  step("Step V (Gauss elimination):", "<br>" + g2 + "<br>then back substitution.") + why("Gauss elimination is a direct method: forward elimination makes the matrix upper triangular, back substitution solves it from the bottom.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (mm)", "0", "1", "2", "3", "4"], ["$T$ after 1 step (°C)"] + [f(t, 2) for t in u2["T"]]]) +
  chk("after one step heat has entered only near the hot face; far nodes barely moved, and $T_1 = T_2$ because the left face is insulated."))]),
question(3, 3, [
 part("(a)", 7, "Explain the general solution procedure of the finite volume method for a diffusion problem.",
  step("GDE:", "$\\dfrac{d}{dx}\\left(k\\dfrac{d\\phi}{dx}\\right) + S = 0$ (1-D steady diffusion with source).") +
  step("Step I, grid:", "divide the domain into $N$ control volumes, nodes on the boundaries, $\\Delta x = L/N$, faces $w$ and $e$ midway between nodes; boundary nodes own a half CV. Sketch: $W \\;—w—\\; P \\;—e—\\; E$.") +
  step("Step II, integrate over the CV of $P$:", "$\\left(kA\\dfrac{d\\phi}{dx}\\right)_e - \\left(kA\\dfrac{d\\phi}{dx}\\right)_w + \\bar S\\,\\Delta V = 0$") +
  step("Step III, face gradients (piecewise-linear profile):", "$\\left(\\dfrac{d\\phi}{dx}\\right)_e = \\dfrac{\\phi_E - \\phi_P}{\\delta x_{PE}}$, $\\left(\\dfrac{d\\phi}{dx}\\right)_w = \\dfrac{\\phi_P - \\phi_W}{\\delta x_{WP}}$; linearise the source $\\bar S\\Delta V = S_u + S_p\\phi_P$.") +
  step("Step IV, discretised equation:", "$a_P\\phi_P = a_W\\phi_W + a_E\\phi_E + S_u$, with $a_W = \\dfrac{k_wA_w}{\\delta x_{WP}}$, $a_E = \\dfrac{k_eA_e}{\\delta x_{PE}}$, $a_P = a_W + a_E - S_p$. Boundary conditions enter through $S_u$ and $S_p$.") +
  step("Step V, solve:", "assemble $[A][\\phi] = [S_u]$ (tridiagonal) and solve by Gauss elimination (or TDMA / Gauss-Seidel).") +
  why("FVM is conservation written for every small box: what flows in through the faces minus what flows out, plus what is generated inside, is zero. That is why it is conservative by construction.")),
 partb("A rectangular aluminium fin, length 4 cm, thickness 2 mm, breadth 10 cm, is attached to a wall at $150$°C. Ambient $30$°C, $h = 20$ W/m²K, $k = 40$ W/mK, tip insulated. Find the steady temperature distribution by FVM with 4 equal control volumes (take perimeter $P = 2\\times$ breadth) and the heat loss from the fin.",
  step("GDE:", "$\\dfrac{d}{dx}\\left(kA_c\\dfrac{dT}{dx}\\right) - hP(T - T_\\infty) = 0$; BC: $T(0) = 150$, $dT/dx = 0$ at the tip.") + why("energy balance on a fin slice: conduction in - conduction out = heat lost by convection from its surface.") +
  step("Step I:", T("$\\Delta x = 0.04/4 = 0.01$ m, 5 nodes; $A_c = 0.1\\times0.002 = 2\\times10^{-4}$ m², $P = 0.2$ m; $kA_c/\\Delta x = «a»$, $hP\\Delta x = «b»$.", a=f(40 * 2e-4 / 0.01), b=f(20 * 0.2 * 0.01))) +
  step("Step II/III (coefficients):", "interior $a_W = a_E = kA_c/\\Delta x$, $S_p = -hP\\Delta x$, $S_u = hP\\Delta x\\,T_\\infty$; tip node (half CV): $a_E = 0$, $S_p = -hP\\Delta x/2$, $S_u = hP\\Delta x/2\\,T_\\infty$.") +
  tbl(["Node", "$a_W$", "$a_E$", "$a_P$", "$S_u$"], [["1", "-", "-", "$T_1 = 150$", "-"]] + [[str(i + 1), f(-A3[i, i - 1], 4), f(-A3[i, i + 1], 4) if i < 4 else "0", f(A3[i, i], 4), f(b3[i], 4)] for i in range(1, 5)]) +
  why("convection acts like a source $-hP(T - T_\\infty)\\Delta x$; its $T$ part goes into $a_P$. The tip node owns only half a CV, and an insulated tip has no conduction out, so $a_E = 0$.") +
  step("Step IV (system, $T_1 = 150$ put into row 2):", system(R3A, R3b, ["T_2", "T_3", "T_4", "T_5"])) +
  step("Step V (Gauss elimination):", "<br>" + g3 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (cm)", "0", "1", "2", "3", "4"], ["$T$ (°C)"] + [f(t, 3) for t in u3["T"]]]) +
  step("Heat loss:", T("$Q = \\sum hP\\,\\Delta x_{cv}(T - T_\\infty)$ (half CVs at both ends) $= «q»$ W.", q=f(u3["Q"], 3))) +
  chk("$T$ falls along the fin and flattens at the tip (zero slope). $Q$ = conduction into node 2 (12.99 W) + loss from the base half CV (2.40 W) = 15.39 W; textbook check $\\sqrt{hPkA_c}\\,\\theta_b\\tanh(mL) \\approx 15.3$ W."))]),
question(4, 4, [
 part("(a)", 7, "Explain the assessment of the central differencing scheme for convection-diffusion problems on the basis of the properties of discretisation schemes.",
  step("CDS:", "$\\phi_e = \\tfrac12(\\phi_P + \\phi_E)$, $\\phi_w = \\tfrac12(\\phi_W + \\phi_P)$; $\\;a_W = D_w + \\tfrac{F_w}{2}$, $a_E = D_e - \\tfrac{F_e}{2}$, $a_P = a_W + a_E + (F_e - F_w)$.") +
  step("1. Conservativeness:", "the flux through a common face is written with the same expression for both neighbouring CVs, so what leaves one CV enters the next. CDS is <b>conservative</b>.") +
  step("2. Boundedness:", "needs all coefficients positive and $a_P \\ge \\sum a_{nb}$ (Scarborough). $a_E = D - F/2 < 0$ when $Pe = F/D > 2$, so CDS is <b>bounded only for $Pe \\le 2$</b>; beyond that the solution wiggles.") +
  step("3. Transportiveness:", "a scheme should weight the upstream node more as $Pe$ grows. CDS always weights both neighbours $\\tfrac12, \\tfrac12$, so it does <b>not</b> recognise flow direction: not transportive at high $Pe$.") +
  step("4. Accuracy:", "Taylor-series error $O(\\Delta x^2)$: <b>second-order</b> accurate.") +
  step("Conclusion:", "CDS is conservative and accurate but usable only for $Pe \\le 2$ (low velocity or fine grid). For $Pe > 2$ use upwind, hybrid or QUICK.") +
  why("convection carries information downstream only; diffusion spreads it both ways. CDS treats both the same way, which is right when diffusion dominates ($Pe$ small) and wrong when convection dominates.")),
 partb("Air flows over a flat plate of length 0.4 m at a uniform velocity 0.2 m/s. The leading edge ($x = 0$) receives a constant heat flux of 20 W/m² and the trailing edge ($x = 0.4$ m) is held at $40$°C. $\\rho = 1.0$ kg/m³, $\\Gamma = 0.05$ kg/m.s. Find the steady temperature distribution by FVM with UDS and 4 equal control volumes.",
  step("GDE:", "$\\dfrac{d}{dx}(\\rho uT) = \\dfrac{d}{dx}\\left(\\Gamma\\dfrac{dT}{dx}\\right)$; BC: flux 20 W/m² at $x = 0$, $T = 40$ at $x = 0.4$ m.") + why("convection (flow carries $T$) is balanced by diffusion (conduction spreads $T$).") +
  step("Step I:", T("$\\Delta x = 0.1$ m, 5 nodes; $F = \\rho u = «F»$, $D = \\Gamma/\\Delta x = «D»$, $Pe = F/D = «Pe»$.", F=f(u4["F"]), D=f(u4["D"]), Pe=f(u4["F"] / u4["D"]))) + why("$F$ = strength of carrying, $D$ = strength of spreading, $Pe$ compares them.") +
  step("Step II (UDS, $F > 0$):", T("$\\phi_e = \\phi_P$, $\\phi_w = \\phi_W$; interior $a_W = D + F = «aw»$, $a_E = D = «ae»$, $a_P = a_W + a_E = «ap»$.", aw=f(u4["D"] + u4["F"]), ae=f(u4["D"]), ap=f(2 * u4["D"] + u4["F"]))) +
  why("flow brings information from upstream, so the face takes the upstream node value; all coefficients stay positive, so UDS is bounded at any $Pe$ (but only first-order accurate).") +
  step("Step III (boundary rows):", T("node 1, conducted flux $q$ enters: $D(T_1 - T_2) = q \\Rightarrow «D»T_1 - «D»T_2 = 20$; node 5: $T_5 = 40$.", D=f(u4["D"]))) +
  step("Step IV (system):", system(R4A, R4b, ["T_1", "T_2", "T_3", "T_4"])) +
  step("Step V (Gauss elimination):", "<br>" + g4 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (m)", "0", "0.1", "0.2", "0.3", "0.4"], ["$T$ (°C)"] + [f(t, 2) for t in u4["T"]]]) +
  chk("every interior row has $a_P = a_W + a_E$; $T$ falls toward the cooled outlet, and the heated inlet is hottest."))]),
question(5, 5, [
 part("(a)", 7, "Draw the general solution methodology of the SIMPLE algorithm for pressure-velocity coupling in steady flow using a flow chart.",
  "<p><b>SIMPLE</b> = Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972).</p>" + FLOW_SIMPLE +
  "<p>Notes: staggered grid ($u$ at faces, $P$ at nodes) avoids a checkerboard pressure field; $\\sum a_{nb}u'_{nb}$ is dropped (the 'semi-implicit' approximation), which over-predicts $P'$, so pressure is under-relaxed with $0 < \\alpha_P < 1$.</p>" +
  why("there is no separate equation for pressure. Pressure is whatever makes the velocity field satisfy continuity, so SIMPLE guesses it and keeps correcting it until mass balances.")),
 partb("Steady flow of a constant-density fluid through a linearly tapering duct: face areas $A_1 = 0.2$, $A_2 = 0.15$, $A_3 = 0.1$ m²; $u_1 = 3$ m/s at the inlet face; $P_C = 20$ Pa at the outlet node. Layout: face 1 | node A | face 2 | node B | face 3 | node C. Find the corrected pressure at A and B and the velocity at faces 2 and 3 by SIMPLE. $d_2 = 1.0$, $d_3 = 1.5$; guessed $u_2^* = 5$ m/s, $u_3^* = 8$ m/s (values before the pressure term); $P^* = 0$ at A, B.",
  step("GDE:", "$\\dfrac{d}{dx}(\\rho uA) = 0$; momentum gives $u_i = u_i^* + d_i(P'_{I-1} - P'_I)$.") +
  why("no equation exists for pressure; guess $P^*$, get $u^*$, measure the mass imbalance $b$, solve $P'$ that removes it, then correct $u$ and $P$. Staggered grid: $u$ at faces, $P$ at nodes, so the pressure difference sits right across each velocity.") +
  step("Step I (starred velocities):", T("$u_2^* = 5 + 1.0(0 - 0) = «a»$ m/s, $\\;u_3^* = 8 + 1.5(0 - 20) = «b»$ m/s.", a=f(u5["ustar"][1]), b=f(u5["ustar"][2]))) +
  step("Step II (pressure correction from continuity):", "$a_P P'_P = a_W P'_W + a_E P'_E + b$, $\\;a_W = A_w d_w$, $a_E = A_e d_e$, $b = (Au^*)_w - (Au^*)_e$; inlet velocity fixed so $d_1 = 0$; $P'_C = 0$.") +
  tbl(["Node", "$a_W$", "$a_E$", "$a_P$", "$b$"], [[chr(64 + r["node"]), f(r["CAW"], 4), f(r["CAE"], 4), f(r["CAP"], 4), f(r["Su"], 4)] for r in u5["rows"]]) +
  step("Step III (solve):", system(np.array(u5["A"]), np.array(u5["b"]), ["P'_A", "P'_B"]) + T("$P'_A = «a»$, $P'_B = «b»$", a=f(u5["Pprime"][0], 4), b=f(u5["Pprime"][1], 4))) +
  step("Step IV (correct):", T("$P_A = «pa»$ Pa, $P_B = «pb»$ Pa, $P_C = 20$ Pa; $\\;u_2 = u_2^* + d_2(P'_A - P'_B) = «u2»$ m/s, $u_3 = u_3^* + d_3(P'_B - P'_C) = «u3»$ m/s.", pa=f(u5["P"][0], 4), pb=f(u5["P"][1], 4), u2=f(u5["u"][1], 4), u3=f(u5["u"][2], 4))) +
  chk(T("$Au$ = «m» at every face: mass is conserved.", m=", ".join(f(x, 4) for x in u5["mass"]))))]),
]

# =========================================================== MOCK 2
KY = M2["KEY"]; q2, q3, q4, q5 = KY["q2"], KY["q3"], KY["q4"], KY["q5"]
A2m, b2m = M2["A2"], M2["b2"]; R2A = A2m[1:, 1:]; R2b = b2m[1:] - A2m[1:, 0] * 100.0
h2, _ = gsteps(R2A, R2b, ["T2", "T3", "T4", "T5"])
A4m, b4m = M2["A4"], M2["b4"]; R4Am = A4m[1:, 1:]; R4bm = b4m[1:] - A4m[1:, 0] * 150.0
h4, _ = gsteps(R4Am, R4bm, ["T2", "T3", "T4", "T5"])
h5, _ = gsteps(np.array(q5["A"]), np.array(q5["b"]), ["P'1", "P'2", "P'3"])
h5 = h5.replace("P'_1", "P'_A").replace("P'_2", "P'_B").replace("P'_3", "P'_C")

m2 = [
question(1, 1, [
 part("(a)", 7, "Explain Dirichlet, Neumann and Robin (mixed) boundary conditions with an example of each for one-dimensional heat conduction.",
  step("Dirichlet (first kind):", "the value is given on the boundary. Example: $T|_{x=0} = T_0$ (wall held at a fixed temperature).") +
  step("Neumann (second kind):", "the gradient (flux) is given. Example: heater at $x = L$ supplying $q_0$ into the slab: $k\\,\\dfrac{dT}{dx}\\big|_{x=L} = q_0$ (fixed flux); insulated wall: $\\dfrac{dT}{dx} = 0$.") +
  step("Robin (third kind, convection):", "a relation between value and gradient. Example: $-k\\,\\dfrac{dT}{dx}\\big|_{x=L} = h(T_L - T_\\infty)$.") +
  step("Interface:", "temperature and heat flux are continuous; effective conductivity $k_{eff} = \\dfrac{2k_Ak_B}{k_A + k_B}$ (equal thicknesses, same area; otherwise add the thermal resistances).") +
  why("a PDE alone has infinitely many solutions; boundary conditions pick the one that matches the physical situation. In a numerical solution they become the first and last rows of the matrix.")),
 partb("A two-dimensional second-order PDE: $\\dfrac{\\partial^2\\phi}{\\partial x^2} + 2\\dfrac{\\partial^2\\phi}{\\partial x\\partial y} + y\\,\\dfrac{\\partial^2\\phi}{\\partial y^2} = 0$ in $-2 \\le y \\le 2$. Predict its mathematical behaviour and find the slopes $dy/dx$ of the characteristic lines.",
  step("Compare:", "$A = 1$, $B = 2$, $C = y$; $\\;B^2 - 4AC = 4 - 4y = 4(1 - y)$.") +
  tbl(["Region", "$B^2-4AC$", "Type"], [["$-2 \\le y < 1$", "$> 0$", "<b>Hyperbolic</b>"], ["$y = 1$", "$= 0$", "<b>Parabolic</b>"], ["$1 < y \\le 2$", "$< 0$", "<b>Elliptic</b>"]]) +
  step("Characteristics:", "$\\dfrac{dy}{dx} = \\dfrac{B \\pm\\sqrt{B^2 - 4AC}}{2A} = 1 \\pm \\sqrt{1 - y}$: two real slopes for $y < 1$, one ($dy/dx = 1$) at $y = 1$, none real for $y > 1$.") +
  why("the sign of $B^2 - 4AC$ says whether information travels along real lines (hyperbolic), marches one way (parabolic) or spreads everywhere (elliptic)."))]),
question(2, 2, [
 part("(a)", 7, "Derive the forward, backward and central difference approximations of the first derivative, and the central approximation of the second derivative, from Taylor series. State the order of the truncation error of each.",
  step("Taylor series:", "$\\phi_{i+1} = \\phi_i + \\Delta x\\,\\phi'_i + \\dfrac{\\Delta x^2}{2}\\phi''_i + \\dfrac{\\Delta x^3}{6}\\phi'''_i + \\dots$ $\\;$ (1) <br> $\\phi_{i-1} = \\phi_i - \\Delta x\\,\\phi'_i + \\dfrac{\\Delta x^2}{2}\\phi''_i - \\dfrac{\\Delta x^3}{6}\\phi'''_i + \\dots$ $\\;$ (2)") +
  step("Forward, from (1):", "$\\phi'_i = \\dfrac{\\phi_{i+1} - \\phi_i}{\\Delta x} + O(\\Delta x)$, first order.") +
  step("Backward, from (2):", "$\\phi'_i = \\dfrac{\\phi_i - \\phi_{i-1}}{\\Delta x} + O(\\Delta x)$, first order.") +
  step("Central, (1) - (2):", "$\\phi'_i = \\dfrac{\\phi_{i+1} - \\phi_{i-1}}{2\\Delta x} + O(\\Delta x^2)$, second order.") +
  step("Second derivative, (1) + (2):", "$\\phi''_i = \\dfrac{\\phi_{i+1} - 2\\phi_i + \\phi_{i-1}}{\\Delta x^2} + O(\\Delta x^2)$, second order.") +
  why("a computer cannot handle a derivative, only numbers at nodes. Taylor series writes neighbour values in terms of derivatives; turning it around gives derivatives in terms of neighbour values. The dropped terms are the truncation error.")),
 partb("Steady 1-D conduction in a plane slab of length 40 cm with heat generation $(800 - 4T)$ W/m³, governed by $k\\dfrac{d^2T}{dx^2} + q_G = 0$. Left end ($x = 0$) at $100$°C; right end ($x = 40$ cm) receives a heater flux of 500 W/m² into the slab. $k = 2$ W/m°C. Find the temperature distribution by FDM with 4 equal divisions (5 nodes) and the heat flux at $x = 0$ ($q = -k\\,dT/dx$, first-order differences at both ends).",
  step("GDE:", "$k\\dfrac{d^2T}{dx^2} + 800 - 4T = 0$.") + why("energy balance on a thin slice: conduction in - out + generation = 0.") +
  step("Step I:", T("$\\Delta x = 0.4/4 = «dx»$ m, nodes at $x$ = 0, 0.1, 0.2, 0.3, 0.4 m.", dx=f(q2["dx"]))) +
  step("Step II (central difference):", T("$k\\dfrac{T_{i-1} - 2T_i + T_{i+1}}{\\Delta x^2} + 800 - 4T_i = 0 \\Rightarrow -T_{i-1} + \\left(2 + \\dfrac{4\\Delta x^2}{k}\\right)T_i - T_{i+1} = \\dfrac{800\\Delta x^2}{k}$, i.e. $-T_{i-1} + «c»T_i - T_{i+1} = «s»$.", c=f(2 + q2["eps"], 3), s=f(q2["Su"]))) +
  why("the $-4T$ part of the source depends on the unknown, so it moves to the left side and adds to the diagonal.") +
  step("Step III (boundaries):", T("$T_1 = 100$; flux end: $k\\dfrac{T_5 - T_4}{\\Delta x} = 500 \\Rightarrow T_5 - T_4 = «r»$.", r=f(q2["last_rhs"]))) +
  why("there is no node beyond the end, so a one-sided difference is used at the flux boundary.") +
  step("Step IV (system, $T_1 = 100$ moved right):", system(R2A, R2b, ["T_2", "T_3", "T_4", "T_5"])) +
  step("Step V (Gauss elimination):", "<br>" + h2 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (m)", "0", "0.1", "0.2", "0.3", "0.4"], ["$T$ (°C)"] + [f(t, 2) for t in q2["T"]]]) +
  step("Heat flux at $x = 0$:", T("$q = -k\\dfrac{T_2 - T_1}{\\Delta x} = «q»$ W/m² (negative: heat leaves through the left face).", q=f(q2["q_left"], 1))) +
  chk("$T$ rises toward the heated end, and the last step $T_5 - T_4$ equals the imposed $q\\Delta x/k$."))]),
question(3, 3, [
 part("(a)", 7, "Using the weighting factor $\\theta$, compare the explicit, Crank-Nicolson and fully implicit schemes for unsteady diffusion and state their stability.",
  step("General form:", "$\\rho c\\dfrac{T_P - T_P^0}{\\Delta t}\\Delta x = \\theta\\left[\\dfrac{k(T_E - T_P)}{\\delta x} - \\dfrac{k(T_P - T_W)}{\\delta x}\\right] + (1 - \\theta)\\left[\\dfrac{k(T_E^0 - T_P^0)}{\\delta x} - \\dfrac{k(T_P^0 - T_W^0)}{\\delta x}\\right]$, $\\;0 \\le \\theta \\le 1$.") +
  tbl(["$\\theta$", "Scheme", "How", "Stability"], [["0", "Explicit", "new $T$ from old values directly", "conditional: $a_P^0 \\ge 0 \\Rightarrow \\Delta t \\le \\dfrac{\\rho c\\,\\Delta x^2}{2k}$ (interior node; a convective boundary CV is stricter, see (b))"], ["0.5", "Crank-Nicolson", "average of old and new levels, second order in time", "unconditionally stable (may oscillate for large $\\Delta t$)"], ["1", "Fully implicit", "flux at the new level; matrix solve each step", "unconditionally stable"]]) +
  why("$\\theta$ says where in the time step the heat flux is evaluated. Using old values is cheap but lets errors grow if $\\Delta t$ is large; using new values couples the nodes and keeps every coefficient positive.")),
 partb("A plane slab of width $2a$ is initially at $150$°C. At $t > 0$ both sides are exposed to air at $30$°C with $h = 25$ W/m²°C. $a = 0.08$ m, $k = 2.5$ W/mK, $\\rho = 1200$ kg/m³, $c = 25$ J/kgK. Using FVM, FTCS fully explicit, 4 equal control volumes on the half slab ($x = 0$ is the zero-flux mid-plane): (i) find the maximum stable time step for all nodes; (ii) with $\\Delta t = 1.5$ s find the temperatures after two time steps.",
  step("Step I:", T("$\\Delta x = «dx»$ m, $\\alpha = k/\\rho c = «al»$ m²/s, $Bi = h\\Delta x/k = «bi»$.", dx=f(q3["dx"]), al=f"{q3['alpha']:.3e}", bi=f(q3["Bi"], 3))) +
  why("by symmetry only half the slab is solved; the mid-plane is like an insulated wall.") +
  step("Step II (explicit node equations):", "node 1 (half CV, symmetry): $T_1^{new} = T_1 + 2Fo(T_2 - T_1)$; interior: $T_i^{new} = Fo\\,T_{i-1} + (1 - 2Fo)T_i + Fo\\,T_{i+1}$; node 5 (half CV, convection): $T_5^{new} = T_5 + 2Fo[(T_4 - T_5) + Bi(T_\\infty - T_5)]$.") +
  step("(i) Stability:", T("all coefficients $\\ge 0$; the convective node is strictest: $1 - 2Fo(1 + Bi) \\ge 0 \\Rightarrow \\Delta t \\le \\dfrac{\\Delta x^2}{2\\alpha(1 + Bi)} = «dt»$ s.", dt=f(q3["dt_max"], 3))) +
  why("in an explicit scheme a negative coefficient on $T_P^{old}$ would mean a hotter node now gives a colder node later, which is unphysical and makes errors grow.") +
  step("(ii) $\\Delta t = 1.5$ s:", T("$Fo = \\alpha\\Delta t/\\Delta x^2 = «fo»$.", fo=f(q3["Fo"], 4))) +
  step("Step 1 by hand:", T("interior nodes stay 150 (all neighbours equal); $T_5 = 150 + 2(«fo»)[(150 - 150) + «bi»(30 - 150)] = «t5»$.", fo=f(q3["Fo"], 4), bi=f(q3["Bi"], 3), t5=f(q3["hist"][1][4], 2))) +
  step("Step 2 by hand:", T("$T_4 = «fo»(150) + (1 - 2\\times«fo»)(150) + «fo»(«t5») = «t4»$; $\\;T_5 = «t5» + 2(«fo»)[(150 - «t5») + «bi»(30 - «t5»)] = «t52»$.", fo=f(q3["Fo"], 4), bi=f(q3["Bi"], 3), t5=f(q3["hist"][1][4], 2), t4=f(q3["hist"][2][3], 2), t52=f(q3["hist"][2][4], 2))) +
  tbl(["Time", "$T_1$", "$T_2$", "$T_3$", "$T_4$", "$T_5$"], [[f"{i * 1.5:g} s"] + [f(t, 2) for t in row] for i, row in enumerate(q3["hist"])]) +
  chk("only the surface node cools in step 1; the cooling moves inward one node per step."))]),
question(4, 4, [
 part("(a)", 7, "Derive the upwind differencing scheme coefficients for 1-D convection-diffusion for flow in the $+x$ and $-x$ directions, and assess the scheme.",
  step("Integrated equation:", "$F_e\\phi_e - F_w\\phi_w = D_e(\\phi_E - \\phi_P) - D_w(\\phi_P - \\phi_W)$, with $F = \\rho u$, $D = \\Gamma/\\delta x$.") +
  step("Flow in $+x$ ($F > 0$):", "$\\phi_e = \\phi_P$, $\\phi_w = \\phi_W$ $\\Rightarrow a_W = D_w + F_w$, $a_E = D_e$, $a_P = a_W + a_E + (F_e - F_w)$.") +
  step("Flow in $-x$ ($F < 0$):", "$\\phi_e = \\phi_E$, $\\phi_w = \\phi_P$ $\\Rightarrow a_W = D_w$, $a_E = D_e - F_e$.") +
  step("Assessment:", "conservative (consistent face fluxes); bounded (all coefficients positive for any $Pe$); transportive (takes the upstream value); but only <b>first-order</b> accurate, and it smears steep gradients (false diffusion) when flow is oblique to the grid.") +
  why("information in convection travels with the flow, so taking the face value from upstream is physically right; the price is accuracy.")),
 partb("Air flows over a heated plate of length 0.4 m at 0.5 m/s, governed by $\\dfrac{d}{dx}(\\rho uT) = \\dfrac{d}{dx}\\left(\\Gamma\\dfrac{dT}{dx}\\right) + S$ with $S = 50$ W/m³. Leading edge at $150$°C, trailing edge insulated. $\\rho = 1.2$ kg/m³, $\\Gamma = 0.1$ kg/m.s. Check whether CDS is admissible and find the temperatures by FVM with CDS and 4 equal control volumes.",
  step("Step I:", T("$\\Delta x = «dx»$ m; $F = \\rho u = «F»$, $D = \\Gamma/\\Delta x = «D»$, $Pe = F/D = «Pe» \\le 2$: CDS admissible.", dx=f(q4["dx"]), F=f(q4["F"]), D=f(q4["D"]), Pe=f(q4["Pe"]))) +
  why("CDS stays bounded only while $a_E = D - F/2 \\ge 0$, i.e. $Pe \\le 2$; always check this first.") +
  step("Step II (CDS coefficients):", T("$a_W = D + F/2 = «aw»$, $a_E = D - F/2 = «ae»$, $a_P = «ap»$, $S_u = S\\Delta x = «su»$.", aw=f(q4["CAW"]), ae=f(q4["CAE"]), ap=f(q4["CAP"]), su=f(q4["Su"]))) +
  tbl(["Node", "$a_W$", "$a_E$", "$a_P$", "$S_u$"], [["1", "-", "-", "$T_1 = 150$", "-"], ["2", f(q4["CAW"]), f(q4["CAE"]), f(q4["CAP"]), f(q4["Su"])], ["3", f(q4["CAW"]), f(q4["CAE"]), f(q4["CAP"]), f(q4["Su"])], ["4", f(q4["CAW"]), f(q4["CAE"]), f(q4["CAP"]), f(q4["Su"])], ["5 (half CV)", f(q4["last"]["CAW"]), "0", f(q4["last"]["CAP"]), f(q4["last"]["Su"])]]) +
  step("Step III (boundaries):", T("$T_1 = 150$; insulated end, half CV: $-(D + F/2)T_4 + (D + F/2)T_5 = S\\Delta x/2 = «s»$.", s=f(q4["last"]["Su"]))) +
  why("the end node owns only half a CV, so it gets half the source; insulated means no conduction out, so $a_E = 0$.") +
  step("Step IV (system, $T_1 = 150$ moved right):", system(R4Am, R4bm, ["T_2", "T_3", "T_4", "T_5"])) +
  step("Step V (Gauss elimination):", "<br>" + h4 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (m)", "0", "0.1", "0.2", "0.3", "0.4"], ["$T$ (°C)"] + [f(t, 3) for t in q4["T"]]]) +
  chk("$T$ rises along the plate (heat is generated and carried downstream) and flattens at the insulated end."))]),
question(5, 5, [
 part("(a)", 7, "Why is a staggered grid used for pressure-velocity coupling? Explain the role of under-relaxation in the SIMPLE algorithm.",
  step("Problem on a collocated grid:", "with $u$ and $P$ at the same nodes, the central difference of pressure at $P$ uses $P_E$ and $P_W$ only, $\\dfrac{\\partial P}{\\partial x} \\approx \\dfrac{P_E - P_W}{2\\delta x}$, so a zig-zag (checkerboard) pressure field like 100, 50, 100, 50 looks uniform to the momentum equation and is not removed.") +
  step("Staggered grid:", "scalars ($P$, $T$) at the main nodes, velocities at the CV faces. The pressure difference across a velocity CV is then $P_P - P_E$ between adjacent nodes, so a checkerboard field produces a real force and is eliminated.") +
  step("Under-relaxation:", "$P^{new} = P^* + \\alpha_P P'$, $\\;u^{new} = \\alpha_u u^{calc} + (1 - \\alpha_u)u^{old}$ ($u^{calc}$ = value just computed, $u^{old}$ = previous iteration), $\\;0 < \\alpha < 1$. Because SIMPLE drops $\\sum a_{nb}u'_{nb}$, it over-predicts $P'$; taking only part of the correction prevents divergence. Too small an $\\alpha$ converges slowly, too large diverges.") +
  why("the momentum equation only feels the pressure difference across each velocity; the staggered grid makes that difference come from neighbouring nodes. Under-relaxation is a brake for an iteration that overshoots.")),
 partb("1-D steady flow of a constant-density fluid in a duct of constant cross-section, $u_1 = 10$ m/s at the inlet face, $P_D = 5$ Pa at the outlet node. Layout: face 1 | A | face 2 | B | face 3 | C | face 4 | D. Using $u_i = u_i^* + d_i[P'_I - P'_{I+1}]$ and $a_P P'_P = a_E P'_E + a_W P'_W + S_u$, find the corrected pressure at A, B, C and the velocity at faces 2, 3, 4 by SIMPLE. $d_2 = 1.5$, $d_3 = 2.0$, $d_4 = 2.5$; guessed $u_2^* = 9$, $u_3^* = 13$, $u_4^* = 8$ m/s (values before the pressure term), $P^* = 0$ at A, B, C.",
  step("Step I (starred velocities):", T("$u_2^* = 9$, $u_3^* = 13$, $u_4^* = 8 + 2.5(0 - 5) = «u4»$ m/s.", u4=f(q5["ustar"][3]))) +
  why("the guessed pressure enters the momentum equation; only face 4 sees a pressure difference ($P^*_C = 0$ against $P_D = 5$).") +
  step("Step II (pressure correction):", "$a_W = d_w$, $a_E = d_e$, $S_u = u_w^* - u_e^*$ (constant area); inlet $d_1 = 0$; $P'_D = 0$.") +
  tbl(["Node", "$a_W$", "$a_E$", "$a_P$", "$S_u$"], [[chr(64 + r["node"]), f(r["CAW"]), f(r["CAE"]), f(r["CAP"]), f(r["Su"])] for r in q5["rows"]]) +
  step("Step III (solve):", system(np.array(q5["A"]), np.array(q5["b"]), ["P'_A", "P'_B", "P'_C"]) + "Gauss elimination:<br>" + h5) +
  step("Step IV (correct):", T("$P'_A, P'_B, P'_C = «pp»$; $P = P^* + P'$: $\\;P_A, P_B, P_C = «p»$ Pa; $\\;u_2 = u_3 = u_4 = «u»$ m/s.", pp=", ".join(f(p, 3) for p in q5["Pprime"]), p=", ".join(f(p, 3) for p in q5["P"]), u=f(q5["u"][1]))) +
  chk("every face carries the inlet velocity 10 m/s, so continuity holds (constant area). One SIMPLE pass only, so the pressures need not fall smoothly yet."))]),
]

# =========================================================== MOCK 3 (new numbers; solvers validated against sir's printed answers)
NA, NL = M1["na"], M1["ns"]
_, A31, b31, T31 = NA["fdm_steady"](0.03, 4, 0.8, 2000.0, 0.0, 50.0, T_right=120.0)
R31A = A31[1:4, 1:4]; R31b = b31[1:4] - A31[1:4, 0] * 50.0 - A31[1:4, 4] * 120.0
g31, x31 = gsteps(R31A, R31b, ["T2", "T3", "T4"]); assert np.allclose(x31, T31[1:4])
a3_, N3_, k3_, r3_, c3_, h3_, Ti_, Tf_, dt3_ = 0.05, 4, 1.2, 800.0, 500.0, 40.0, 100.0, 20.0, 10.0
dx3_, Fo3_, Bi3_, H3_ = NA["fvm_unsteady"](a3_, N3_, k3_, r3_, c3_, h3_, Tf_, Ti_, dt3_, 1, "implicit")
cap = r3_ * c3_ * dx3_ / dt3_; kd = k3_ / dx3_
A32 = np.zeros((5, 5)); A32[0, 0] = cap / 2 + kd; A32[0, 1] = -kd
for i in range(1, 4): A32[i, i - 1] = -kd; A32[i, i] = cap + 2 * kd; A32[i, i + 1] = -kd
A32[4, 3] = -kd; A32[4, 4] = cap / 2 + kd + h3_
b32 = np.array([cap / 2 * Ti_, cap * Ti_, cap * Ti_, cap * Ti_, cap / 2 * Ti_ + h3_ * Tf_])
g32, x32 = gsteps(A32, b32, ["T1", "T2", "T3", "T4", "T5"]); assert np.allclose(x32, H3_[1])
dx34, D34, F34, A34, b34, T34 = NL["fvm_convdiff"](1.0, 5, 1.0, 1.5, 0.5, "CDS", ("T", 1.0), ("T", 0.0))
R34A = A34[1:5, 1:5]; R34b = b34[1:5] - A34[1:5, 0] * 1.0
g34, x34 = gsteps(R34A, R34b, ["T2", "T3", "T4", "T5"]); assert np.allclose(x34, T34[1:5])
g34 = g34.replace("T_", "\\phi_")
s35 = NA["simple_duct"]([1, 1, 1], [0, 2.0, 4.0], [0, 6.0, 10.0], 12.0, 8.0)
PRE3 = [
 given(["$(1 - M_\\infty^2)\\phi_{xx} + \\phi_{yy} = 0$ (linearised velocity potential)", "$M_\\infty$ = 0.5, 1 and 2"], "the type of the equation for subsonic, sonic and supersonic flow.", ""),
 given(["$L = 3$ cm, $\\Delta x = 0.75$ cm (4 divisions, 5 nodes)", "$q_G = 2000$ W/m³ (uniform), $k = 0.8$ W/m°C", "$T(0) = 50$°C, $T(L) = 120$°C"], "$T_1 \\dots T_5$ by FDM (central difference, Gauss elimination).",
       fig_line(5, ["0", "0.75", "1.5", "2.25", "3 cm"], ["T = 50 &#176;C"], ["T = 120 &#176;C"])),
 given(["slab of width $2a$, $a = 0.05$ m (solve the half, 4 CVs)", "$k = 1.2$ W/mK, $\\rho = 800$ kg/m³, $c = 500$ J/kgK", "$T_i = 100$°C; both faces: $h = 40$ W/m²K, $T_\\infty = 20$°C", "fully implicit, $\\Delta t = 10$ s"], "$T_1 \\dots T_5$ after the first time step.",
       fig_line(5, ["0", "0.0125", "0.025", "0.0375", "0.05 m"], ["mid-plane", "dT/dx = 0"], ["h = 40, T&#8734; = 20 &#176;C"])),
 given(["$L = 1.0$ m, 5 equal CVs ($\\Delta x = 0.2$ m)", "$\\rho = 1$ kg/m³, $u = 1.5$ m/s, $\\Gamma = 0.5$ kg/m.s", "$\\phi(0) = 1$, $\\phi(L) = 0$, no source"], "$\\phi$ at all nodes with CDS (check $Pe$ first).",
       fig_line(6, ["0", "0.2", "0.4", "0.6", "0.8", "1.0 m"], ["&#966; = 1"], ["&#966; = 0"], flow="flow u = 1.5 m/s")),
 given(["constant area; $u_1 = 12$ m/s, $P_C = 8$ Pa", "$d_2 = 2.0$, $d_3 = 4.0$", "guessed $u_2^* = 6$, $u_3^* = 10$ m/s (before the pressure term); $P^*_A = P^*_B = 0$"], "corrected $P_A$, $P_B$, $u_2$, $u_3$ (one SIMPLE pass).",
       fig_duct(["A", "B", "C"], [1, 1, 1], 12, 8)),
]
_P3 = iter(range(5))
def partc(q, sol): return part("(b)",7, q, PRE3[next(_P3)] + formbox() + sol)
QG = "\\dot q_G"
m3 = [
question(1, 1, [
 part("(a)", 7, "Write the general transport equation and obtain the continuity, momentum and energy equations from it.",
  step("General transport equation:", "$\\dfrac{\\partial(\\rho\\phi)}{\\partial t} + \\nabla\\cdot(\\rho\\vec V\\phi) = \\nabla\\cdot(\\Gamma\\nabla\\phi) + S_\\phi$ <br> (rate of change + convection = diffusion + source).") +
  tbl(["Equation", "$\\phi$", "$\\Gamma$", "$S_\\phi$"], [["Continuity", "1", "0", "0"], ["Momentum", "$\\vec V$ ($u$, $v$, $w$)", "$\\mu$", "$\\rho\\vec g - \\nabla P$"], ["Energy", "$c_pT$ (or $T$)", "$k/c_p$", "$" + QG + "$"], ["Species", "$Y_i$", "$\\rho D$", "$R_i$"]]) +
  step("Continuity:", "$\\dfrac{\\partial\\rho}{\\partial t} + \\nabla\\cdot(\\rho\\vec V) = 0$.") +
  step("Momentum:", "$\\dfrac{\\partial(\\rho\\vec V)}{\\partial t} + \\nabla\\cdot(\\rho\\vec V\\vec V) = -\\nabla P + \\nabla\\cdot(\\mu\\nabla\\vec V) + \\rho\\vec g$.") +
  step("Energy:", "$\\dfrac{\\partial(\\rho c_pT)}{\\partial t} + \\nabla\\cdot(\\rho\\vec Vc_pT) = \\nabla\\cdot(k\\nabla T) + " + QG + "$.") +
  why("every conservation law has the same four terms; CFD codes solve one general equation and only change $\\phi$, $\\Gamma$ and $S$.")),
 partc("$(1 - M_\\infty^2)\\dfrac{\\partial^2\\phi}{\\partial x^2} + \\dfrac{\\partial^2\\phi}{\\partial y^2} = 0$ is the linearised velocity-potential equation. Predict its mathematical behaviour for $M_\\infty$ = 0.5, 1 and 2.",
  step("Compare:", "$A = 1 - M_\\infty^2$, $B = 0$, $C = 1$; $\\;B^2 - 4AC = -4(1 - M_\\infty^2) = 4(M_\\infty^2 - 1)$.") +
  tbl(["$M_\\infty$", "$B^2 - 4AC$", "Type", "Flow"], [["0.5", "$4(0.25 - 1) = -3 < 0$", "<b>Elliptic</b>", "subsonic"], ["1", "$0$", "<b>Parabolic</b>", "sonic"], ["2", "$4(4 - 1) = 12 > 0$", "<b>Hyperbolic</b>", "supersonic"]]) +
  step("Characteristics (supersonic):", "$\\dfrac{dy}{dx} = \\pm\\dfrac{1}{\\sqrt{M_\\infty^2 - 1}}$ (Mach lines); at $M_\\infty = 2$: $\\pm 0.577$, i.e. at 30°.") +
  why("subsonic flow feels a disturbance everywhere (elliptic); supersonic flow only inside the Mach cone (hyperbolic).") +
  chk("the sign of $B^2 - 4AC$ flips exactly at $M_\\infty = 1$."))]),
question(2, 2, [
 part("(a)", 7, "Derive the fully explicit and fully implicit finite difference equations for $\\dfrac{\\partial T}{\\partial t} = \\alpha\\dfrac{\\partial^2 T}{\\partial x^2}$ and compare their stability.",
  step("Time derivative (forward):", "$\\dfrac{\\partial T}{\\partial t} \\approx \\dfrac{T_i^{n+1} - T_i^n}{\\Delta t}$; space (central): $\\dfrac{\\partial^2 T}{\\partial x^2} \\approx \\dfrac{T_{i+1} - 2T_i + T_{i-1}}{\\Delta x^2}$; $Fo = \\dfrac{\\alpha\\Delta t}{\\Delta x^2}$.") +
  step("Explicit (space at level $n$):", "$T_i^{n+1} = Fo\\,T_{i-1}^n + (1 - 2Fo)T_i^n + Fo\\,T_{i+1}^n$: one unknown per equation; stable only if $1 - 2Fo \\ge 0 \\Rightarrow Fo \\le \\tfrac12$.") +
  step("Implicit (space at level $n+1$):", "$-Fo\\,T_{i-1}^{n+1} + (1 + 2Fo)T_i^{n+1} - Fo\\,T_{i+1}^{n+1} = T_i^n$: tridiagonal system each step; unconditionally stable.") +
  tbl(["", "Explicit", "Implicit"], [["Unknowns per equation", "1", "3 (matrix)"], ["Stability", "$Fo \\le 1/2$", "any $\\Delta t$"], ["Cost per step", "low", "higher (Gauss / TDMA)"], ["Accuracy", "$O(\\Delta t, \\Delta x^2)$", "$O(\\Delta t, \\Delta x^2)$"]]) +
  why("a negative coefficient on $T_i^n$ in the explicit form would make a hotter node now give a colder node later, which is unphysical.")),
 partc("Steady 1-D conduction with uniform heat generation 2000 W/m³, $k\\dfrac{d^2T}{dx^2} + q_G = 0$, $0 \\le x \\le 3$ cm, $T(0) = 50$°C, $T(3\\text{ cm}) = 120$°C, $k = 0.8$ W/m°C. With $2T_i = T_{i+1} + T_{i-1} + S_u$, find the temperatures by Gauss elimination. Take $\\Delta x = 0.75$ cm.",
  step("GDE:", "$k\\dfrac{d^2T}{dx^2} + q_G = 0$.") + why("energy balance on a thin slice: conduction in - out + generation = 0.") +
  step("Step I:", "$N = 3/0.75 = 4$ divisions, 5 nodes at $x$ = 0, 0.75, 1.5, 2.25, 3 cm.") +
  step("Step II:", T("$k\\dfrac{T_{i+1} - 2T_i + T_{i-1}}{\\Delta x^2} + q_G = 0 \\Rightarrow 2T_i = T_{i+1} + T_{i-1} + S_u$, $\\;S_u = \\dfrac{q_G\\Delta x^2}{k} = \\dfrac{2000 \\times 0.0075^2}{0.8} = «su»$.", su=f(2000 * 0.0075**2 / 0.8, 6))) +
  step("Step III:", "$T_1 = 50$, $T_5 = 120$.") +
  step("Step IV:", system(R31A, R31b, ["T_2", "T_3", "T_4"])) +
  step("Step V (Gauss):", "<br>" + g31 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (cm)", "0", "0.75", "1.5", "2.25", "3"], ["$T$ (°C)"] + [f(t, 4) for t in T31]]) +
  chk("without generation the profile would be 50, 67.5, 85, 102.5, 120; generation lifts the interior nodes by 0.21-0.28 °C, symmetric about the centre."))]),
question(3, 3, [
 part("(a)", 7, "Derive the discretised equation for 1-D steady diffusion with a linearised source $S = S_c + S_p\\phi_P$ by FVM and give the coefficients.",
  step("GDE:", "$\\dfrac{d}{dx}\\left(k\\dfrac{d\\phi}{dx}\\right) + S = 0$.") +
  step("Integrate over the CV of $P$ (faces $w$, $e$):", "$\\left(kA\\dfrac{d\\phi}{dx}\\right)_e - \\left(kA\\dfrac{d\\phi}{dx}\\right)_w + \\bar S\\Delta V = 0$.") +
  step("Linear profile:", "$\\left(kA\\dfrac{d\\phi}{dx}\\right)_e = k_eA_e\\dfrac{\\phi_E - \\phi_P}{\\delta x_{PE}}$, $\\left(kA\\dfrac{d\\phi}{dx}\\right)_w = k_wA_w\\dfrac{\\phi_P - \\phi_W}{\\delta x_{WP}}$; $\\bar S\\Delta V = S_c\\Delta V + S_p\\Delta V\\phi_P$.") +
  step("Collect terms:", "$a_P\\phi_P = a_W\\phi_W + a_E\\phi_E + S_u$ with $a_W = \\dfrac{k_wA_w}{\\delta x_{WP}}$, $a_E = \\dfrac{k_eA_e}{\\delta x_{PE}}$, $a_P = a_W + a_E - S_p\\Delta V$, $S_u = S_c\\Delta V$.") +
  step("Rule:", "$S_p \\le 0$ keeps $a_P$ positive (stable); a boundary node uses a half CV.") +
  why("the equation says: heat conducted in through the two faces plus heat generated inside the box is zero.")),
 partc("A plane slab of width $2a$ ($a = 0.05$ m), initially at 100°C, is suddenly exposed on both faces to air at 20°C with $h = 40$ W/m²K. $k = 1.2$ W/mK, $\\rho = 800$ kg/m³, $c = 500$ J/kgK. Using FVM, FTCS fully implicit, 4 equal CVs on the half slab and $\\Delta t = 10$ s, find the temperatures after the first time step.",
  step("Step I:", T("$\\Delta x = 0.05/4 = «dx»$ m; $a_P^0 = \\dfrac{\\rho c\\Delta x}{\\Delta t} = «cap»$, $\\;k/\\Delta x = «kd»$.", dx=f(dx3_, 4), cap=f(cap, 2), kd=f(kd, 2))) +
  why("by symmetry only the half slab is solved; the mid-plane behaves as insulated.") +
  step("Step II (implicit node equations):", "interior: $(a_P^0 + 2k/\\Delta x)T_P - \\dfrac{k}{\\Delta x}(T_W + T_E) = a_P^0T_P^0$; mid-plane (half CV): $(a_P^0/2 + k/\\Delta x)T_1 - \\dfrac{k}{\\Delta x}T_2 = \\dfrac{a_P^0}{2}T_1^0$; surface (half CV): $(a_P^0/2 + k/\\Delta x + h)T_5 - \\dfrac{k}{\\Delta x}T_4 = \\dfrac{a_P^0}{2}T_5^0 + hT_\\infty$.") +
  why("implicit = conduction evaluated at the new time, so all nodes are solved together and any $\\Delta t$ is stable.") +
  step("Step III (system for step 1, $T^0 = 100$):", system(A32, b32, ["T_1", "T_2", "T_3", "T_4", "T_5"])) +
  step("Step IV (Gauss):", "<br>" + g32 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5"], [["$x$ (m)", "0", "0.0125", "0.025", "0.0375", "0.05"], ["$T$ at 10 s (°C)"] + [f(t, 3) for t in H3_[1]]]) +
  chk("only the surface region has cooled after 10 s; the centre is still about 100 °C."))]),
question(4, 4, [
 part("(a)", 7, "Develop the FVM discretised equation for 1-D steady convection-diffusion, define $F$, $D$ and $Pe$, and derive the CDS coefficients and the limit on $Pe$.",
  step("GDE:", "$\\dfrac{d}{dx}(\\rho u\\phi) = \\dfrac{d}{dx}\\left(\\Gamma\\dfrac{d\\phi}{dx}\\right)$, with continuity $\\dfrac{d}{dx}(\\rho u) = 0$.") +
  step("Integrate over the CV:", "$(\\rho u\\phi)_e - (\\rho u\\phi)_w = \\left(\\Gamma\\dfrac{d\\phi}{dx}\\right)_e - \\left(\\Gamma\\dfrac{d\\phi}{dx}\\right)_w$ $\\Rightarrow F_e\\phi_e - F_w\\phi_w = D_e(\\phi_E - \\phi_P) - D_w(\\phi_P - \\phi_W)$.") +
  step("Definitions:", "$F = \\rho u$ (convective mass flux), $D = \\Gamma/\\delta x$ (diffusion conductance), $Pe = F/D = \\rho u\\delta x/\\Gamma$.") +
  step("CDS:", "$\\phi_e = \\tfrac12(\\phi_P + \\phi_E)$, $\\phi_w = \\tfrac12(\\phi_W + \\phi_P)$ $\\Rightarrow a_P\\phi_P = a_W\\phi_W + a_E\\phi_E$, $a_W = D_w + \\dfrac{F_w}{2}$, $a_E = D_e - \\dfrac{F_e}{2}$, $a_P = a_W + a_E + (F_e - F_w)$.") +
  step("Limit:", "all coefficients must be positive: $a_E = D - F/2 \\ge 0 \\Rightarrow Pe = F/D \\le 2$; otherwise the solution oscillates (wiggles).") +
  why("$F$ carries $\\phi$ downstream, $D$ spreads it both ways; CDS ignores flow direction, so it works only while diffusion is strong enough.")),
 partc("1-D steady convection-diffusion of $\\phi$, $\\dfrac{d}{dx}(\\rho u\\phi) = \\dfrac{d}{dx}\\left(\\Gamma\\dfrac{d\\phi}{dx}\\right)$, $0 \\le x \\le 1$ m, $\\phi(0) = 1$, $\\phi(1) = 0$; $\\rho = 1$ kg/m³, $u = 1.5$ m/s, $\\Gamma = 0.5$ kg/m.s. Using CDS with 5 equal CVs ($\\Delta x = 0.2$ m), find $\\phi$ by Gauss elimination.",
  step("Step I:", T("$F = \\rho u = «F»$, $D = \\Gamma/\\Delta x = «D»$, $Pe = F/D = «Pe» \\le 2$: CDS admissible. 6 nodes at $x$ = 0, 0.2, …, 1.0 m.", F=f(F34), D=f(D34), Pe=f(F34 / D34))) +
  step("Step II:", T("$a_W = D + F/2 = «aw»$, $a_E = D - F/2 = «ae»$, $a_P = a_W + a_E = «ap»$ (no source).", aw=f(D34 + F34 / 2), ae=f(D34 - F34 / 2), ap=f(2 * D34))) +
  tbl(["Node", "$a_W$", "$a_E$", "$a_P$", "$S_u$"], [["1", "-", "-", "$\\phi_1 = 1$", "-"]] + [[str(i), f(D34 + F34 / 2), f(D34 - F34 / 2), f(2 * D34), "0"] for i in range(2, 6)] + [["6", "-", "-", "$\\phi_6 = 0$", "-"]]) +
  step("Step III (system, $\\phi_1 = 1$ moved right):", system(R34A, R34b, ["\\phi_2", "\\phi_3", "\\phi_4", "\\phi_5"])) +
  step("Step IV (Gauss):", "<br>" + g34 + "<br>then back substitution.") +
  tbl(["Node", "1", "2", "3", "4", "5", "6"], [["$x$ (m)", "0", "0.2", "0.4", "0.6", "0.8", "1.0"], ["$\\phi$"] + [f(t, 4) for t in T34]]) +
  chk("$\\phi$ stays between 0 and 1 (bounded, since $Pe < 2$) and drops steeply near the outlet, because the flow carries $\\phi = 1$ downstream."))]),
question(5, 5, [
 part("(a)", 7, "Derive the pressure-correction equation used in the SIMPLE algorithm for 1-D steady flow on a staggered grid.",
  step("Momentum at face $e$:", "$a_eu_e = \\sum a_{nb}u_{nb} + (P_P - P_E)A_e + b$; with the guessed $P^*$: $a_eu_e^* = \\sum a_{nb}u_{nb}^* + (P_P^* - P_E^*)A_e + b$.") +
  step("Subtract", "($u = u^* + u'$, $P = P^* + P'$): $a_eu_e' = \\sum a_{nb}u_{nb}' + (P_P' - P_E')A_e$.") +
  step("SIMPLE approximation:", "drop $\\sum a_{nb}u_{nb}'$ $\\Rightarrow u_e = u_e^* + d_e(P_P' - P_E')$, $d_e = A_e/a_e$; similarly $u_w = u_w^* + d_w(P_W' - P_P')$.") +
  step("Continuity for the CV of $P$:", "$(\\rho uA)_e - (\\rho uA)_w = 0$; substitute and collect:") +
  step("Result:", "$a_PP_P' = a_EP_E' + a_WP_W' + b'$, $\\;a_E = (\\rho dA)_e$, $a_W = (\\rho dA)_w$, $a_P = a_E + a_W$, $b' = (\\rho u^*A)_w - (\\rho u^*A)_e$ (mass imbalance).") +
  why("$b'$ is the mass the guessed velocities fail to conserve; $P'$ is the pressure change that removes it. Dropping $\\sum a_{nb}u'_{nb}$ over-corrects, hence under-relaxation.")),
 partc("1-D steady flow of a constant-density fluid in a duct of constant area: $u_1 = 12$ m/s at the inlet face, $P_C = 8$ Pa at the outlet node; layout face 1 | A | face 2 | B | face 3 | C. With $d_2 = 2.0$, $d_3 = 4.0$ and guessed $u_2^* = 6$, $u_3^* = 10$ m/s, find the corrected $P_A$, $P_B$, $u_2$, $u_3$ by SIMPLE.",
  step("Step I:", T("$u_2^* = 6 + 2(0 - 0) = «a»$, $\\;u_3^* = 10 + 4(0 - 8) = «b»$ m/s.", a=f(s35["ustar"][1]), b=f(s35["ustar"][2]))) +
  step("Step II (P' rows):", "$a_W = d_w$, $a_E = d_e$, $b = u_w^* - u_e^*$, inlet $d_1 = 0$, $P'_C = 0$.") +
  tbl(["Node", "$a_W$", "$a_E$", "$a_P$", "$b$"], [[chr(64 + r["node"]), f(r["CAW"]), f(r["CAE"]), f(r["CAP"]), f(r["Su"])] for r in s35["rows"]]) +
  step("Step III:", system(np.array(s35["A"]), np.array(s35["b"]), ["P'_A", "P'_B"]) + T("$P'_A = «a»$, $P'_B = «b»$.", a=f(s35["Pprime"][0], 4), b=f(s35["Pprime"][1], 4))) +
  step("Step IV:", T("$P_A = «pa»$ Pa, $P_B = «pb»$ Pa; $u_2 = 6 + 2(«a» - «b») = «u2»$ m/s, $u_3 = -22 + 4(«b» - 0) = «u3»$ m/s.", pa=f(s35["P"][0], 4), pb=f(s35["P"][1], 4), a=f(s35["Pprime"][0], 4), b=f(s35["Pprime"][1], 4), u2=f(s35["u"][1], 4), u3=f(s35["u"][2], 4))) +
  chk("$u_2 = u_3 = u_1 = 12$ m/s: continuity is satisfied, and pressure falls from A to B to C (11.5 > 8.5 > 8)."))]),
]

CSS = """
:root{--ink:#111;--bg:#fff;--line:#999;--soft:#f3f3f3;--why:#eef5ff;--chk:#eefaf0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 Georgia,'Times New Roman',serif}
.top{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.top a,.top button{font:13px system-ui,sans-serif;padding:6px 12px;border:1px solid var(--line);border-radius:6px;background:var(--soft);color:var(--ink);cursor:pointer;text-decoration:none}
.top button.on{background:#1f3a5f;color:#fff;border-color:#1f3a5f}.sp{flex:1}
.paper{max-width:860px;margin:18px auto;padding:22px 26px;border:1px solid var(--line);background:var(--bg)}
.hd{text-align:center;border-bottom:2px solid var(--ink);padding-bottom:8px;margin-bottom:10px}
.hd .u{font-weight:bold;letter-spacing:.5px}.hd .c{font-size:18px;font-weight:bold;margin:4px 0}
.meta{display:flex;justify-content:space-between;font-weight:bold;margin:6px 0}
.ins{font-size:13.5px;margin:6px 0 14px}.ins li{margin:2px 0}
.qn{margin:16px 0;padding-top:4px;border-top:1px dashed var(--line)}.qn h3{margin:6px 0;font-size:16px}.un{font-weight:normal;font-size:13px;opacity:.75}
.part{margin:8px 0}.pq{display:flex;gap:8px;align-items:flex-start}.pl{font-weight:bold;min-width:28px}.ptxt{flex:1}.pm{font-weight:bold;white-space:nowrap}.pm:before{content:'['}.pm:after{content:']'}
details.sol{margin:6px 0 6px 36px}details.sol>summary{cursor:pointer;font:13px system-ui,sans-serif;color:#1f5fbf;user-select:none}
.sbody{border-left:3px solid #1f5fbf;padding:6px 10px;margin-top:6px;background:var(--soft)}
.st{margin:6px 0}.why{background:var(--why);padding:4px 8px;margin:4px 0;font-size:14px}.chk{background:var(--chk);padding:4px 8px;margin:6px 0;font-size:14px}
.tip{font-size:13px;font-style:italic;opacity:.8}
table.t{border-collapse:collapse;margin:6px 0;font-size:14px}table.t td,table.t th{border:1px solid var(--line);padding:3px 8px;text-align:center}
.flow{display:flex;gap:6px;align-items:stretch;flex-wrap:wrap}.fb{flex:1;min-width:180px;border:2px solid var(--ink);padding:6px 8px;font-size:13.5px}.fb ul{margin:4px 0;padding-left:18px}.fa{align-self:center;font-size:22px}
.vflow{display:flex;flex-direction:column;align-items:center}.vb{border:2px solid var(--ink);padding:5px 10px;max-width:600px;text-align:center;font-size:14px}.va{font-size:18px}
.given{display:grid;grid-template-columns:1fr 1fr;gap:10px;border:1px solid var(--line);padding:6px 10px;margin:4px 0}.given ul{margin:2px 0;padding-left:18px}.fig{margin:6px 0;padding:4px;border:1px dashed var(--line);text-align:center}.soln{margin-top:6px;text-decoration:underline}@media(max-width:640px){.given{grid-template-columns:1fr}}
.rel{font:12.5px system-ui,sans-serif;color:#7a4b00;background:#fff4dc;border-radius:4px;padding:1px 6px;margin-top:4px;display:inline-block}.fbox{border:2px solid #1f3a5f;background:#f4f8ff;padding:4px 10px;margin:6px 0}.fbox ul{margin:2px 0;padding-left:18px}
.end{text-align:center;font-weight:bold;margin-top:18px}
.katex{font-size:1.04em}
@media print{.top,details.sol{display:none}.paper{border:none;margin:0}}
"""

def paper(no, qs, note):
    return (f'<div class="paper" id="mock{no}" style="display:{"block" if no == 1 else "none"}"><div class="hd"><div class="u">SHRI G. S. INSTITUTE OF TECHNOLOGY AND SCIENCE, INDORE</div>'
            f'<div>B.Tech. VII Semester (Mechanical Engineering) End Semester Examination: MOCK {no}</div><div class="c">ME46220 COMPUTATIONAL FLUID DYNAMICS</div></div>'
            '<div class="meta"><span>Time: 3 Hours</span><span>Max. Marks: 70</span></div>'
            '<ol class="ins"><li>Attempt all five questions. Each question carries 14 marks: (a) 7 and (b) 7.</li><li>Assume suitable data if missing and state it clearly.</li>'
            '<li>Use the finite difference / finite volume method as specified; show the coefficient table and the Gauss elimination steps.</li>'
            f'<li>{note}</li></ol>' + "".join(qs) + '<div class="end">*** END OF PAPER ***</div></div>')

page = f"""<!DOCTYPE html><html lang="en" style="color-scheme:light"><head><meta charset="utf-8"><meta name="color-scheme" content="light"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>CFD mock papers</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css"><style>{CSS}</style></head><body>
<div class="top"><a id="back" href="index.html#/">&#8592; Back to study site</a><button id="b1" class="on" onclick="pick(1)">Mock 1</button><button id="b2" onclick="pick(2)">Mock 2</button>
<span class="sp"></span><button onclick="all_(true)">Show all solutions</button><button onclick="all_(false)">Hide all</button><button onclick="window.print()">Print paper</button></div>
{paper(1, m1, "Mock 1 is the write-along paper: try each part yourself, then open its solution and copy it out by hand.")}
{paper(2, m2, "Mock 2 is the blind paper: 3 hours (or 90 minutes for speed), closed book, then mark yourself with the solutions.")}
<script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>
function pick(n){{for(const i of [1,2]){{document.getElementById('mock'+i).style.display=i===n?'block':'none';document.getElementById('b'+i).className=i===n?'on':'';}}location.hash='m'+n;window.scrollTo(0,0);}}
function all_(o){{document.querySelectorAll('.paper:not([style*="none"]) details.sol').forEach(d=>d.open=o);}}
renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}],throwOnError:false}});
if(location.hash==='#m2')pick(2);
if(/embed=1/.test(location.search)){{const b=document.getElementById('back');if(b)b.remove();}}
</script></body></html>"""


import json
def scope(css, pre=".mockpage"):
    out = []
    for rule in css.replace("\n", "").split("}"):
        if "{" not in rule: continue
        sel, body = rule.split("{", 1)
        sel = sel.strip()
        if sel.startswith("@media"):
            m = sel.split("{")
            out.append(sel + "{"); sel, body = body.split("{", 1); sel = sel.strip()
            out.append(",".join(pre + " " + x.strip() for x in sel.split(",")) + "{" + body + "}}")
            continue
        if sel.startswith(":root") or sel.startswith("*") or sel.startswith("body"):
            sel = pre
        out.append(",".join(pre + " " + x.strip() if not x.strip().startswith(pre) else x.strip() for x in sel.split(",")) + "{" + body + "}")
    return "".join(out).replace(".mockpage .mockpage", ".mockpage")
APP_CSS = scope(CSS) + ".mockpage .katex-display,.sheet .katex-display,.mockpage .sbody,.sheet{max-width:100%}.mockpage .katex-display,.sheet .katex-display{overflow-x:auto;overflow-y:hidden;padding:2px 0}.mockpage table,.sheet table{display:block;max-width:100%;overflow-x:auto;position:relative}.mockpage .fig svg{width:100%;height:auto}@media(max-width:700px){.mockpage .paper{padding:10px 8px;margin:6px 0;border:none}.mockpage details.sol{margin-left:0}.mockpage .pq{flex-wrap:wrap}.mockpage .pl{min-width:22px}.mockpage .sbody{padding:4px 6px}.mockpage .given{grid-template-columns:1fr}.mockpage .hd .c{font-size:16px}.mockpage{font-size:14.5px}.sheet{padding:8px 8px;font-size:14px}.sheet td,.sheet th{padding:3px 4px}.mockpage .mbar .btn{flex:1 1 auto;text-align:center}}" + ".mockpage{--ink:#111;--bg:#fff;--line:#999;--soft:#f3f3f3;--why:#eef5ff;--chk:#eefaf0;color:var(--ink);background:#fff;font:15px/1.55 Georgia,serif;color-scheme:light}.mockpage .paper{display:block!important}.mockpage .mbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 6px}"
def pbody(no, qs, note):
    h = paper(no, qs, note)
    return h.replace(f'style="display:{"block" if no == 1 else "none"}"', "")
T = lambda **k: k
TYPES = [
 T(u="U1", kind="Numerical", name="Classify a second-order PDE", spot="'Predict the mathematical behaviour' of an equation with $\\phi_{xx}$, $\\phi_{xy}$, $\\phi_{yy}$ over a region (Euler-Tricomi, velocity-potential).",
   steps=["Compare with $A\\phi_{xx}+B\\phi_{xy}+C\\phi_{yy}+\\dots=0$ and write $A$, $B$, $C$ (they may depend on $x$, $y$ or $M$).", "Characteristic equation $A(dy/dx)^2-B(dy/dx)+C=0$, so $dy/dx=\\dfrac{B\\pm\\sqrt{B^2-4AC}}{2A}$.", "Discriminant $D=B^2-4AC$; solve $D=0$ to split the region.", "Per sub-region: $D>0$ hyperbolic (2 real characteristics), $D=0$ parabolic (1), $D<0$ elliptic (none).", "One line on meaning: elliptic = steady/diffusion (all boundaries), parabolic = marching (time), hyperbolic = waves/supersonic."],
   key="Euler-Tricomi $\\phi_{xx}+x\\phi_{yy}=0$: $D=-4x$, so $x<0$ hyperbolic, $x=0$ parabolic, $x>0$ elliptic.", asked=["25-1b", "25-1c", "m26-2", "a1-01"]),
 T(u="U1", kind="Theory", name="Flow chart of a CFD code", spot="'Draw the basic structure of CFD code using flow chart'.",
   steps=["Three boxes with arrows: Pre-processor, Solver, Post-processor.", "Pre: geometry and domain, grid, physical models, properties, initial and boundary conditions.", "Solver: integrate over CVs, discretise (CDS/UDS/QUICK, explicit/implicit), pressure-velocity coupling (SIMPLE, SIMPLEC, PISO), iterate to convergence.", "Post: grid display, contour and vector plots, line/2-D/3-D plots, animation, export."], key="Marks: boxes 2, bullets 5.", asked=["25-1a", "m26-1"]),
 T(u="U2", kind="Numerical", name="Steady 1-D FDM with heat source (fixed / flux / insulated end)", spot="'steady-state heat conduction ... $k\\,d^2T/dx^2+q_G=0$ ... finite difference ... node points'.",
   steps=["Step I: $\\Delta x=L/N$, nodes on the boundaries. Sir reads '5 node points' as 5 divisions = 6 nodes (MST-1); state your reading.", "Step II: central difference, $k\\dfrac{T_{i-1}-2T_i+T_{i+1}}{\\Delta x^2}+q_G=0$. For $q_G=q_0+\\beta T$: $-T_{i-1}+\\left(2-\\dfrac{\\beta\\Delta x^2}{k}\\right)T_i-T_{i+1}=\\dfrac{q_0\\Delta x^2}{k}$.", "Step III ends: fixed $T_1=T_0$; flux $q$ into the slab at the right end: $k\\dfrac{T_N-T_{N-1}}{\\Delta x}=q$; insulated: $T_N=T_{N-1}$.", "Step IV: write $[A][T]=[B]$; Step V: Gauss elimination (forward elimination, back substitution).", "If asked, heat flux at $x=0$: $q=-k\\dfrac{T_2-T_1}{\\Delta x}$."],
   key="Check: with no source the profile is a straight line; a source bulges it upward.", asked=["25-2b", "m26-3", "a1-02"]),
 T(u="U2", kind="Numerical", name="Transient 1-D FDM, fully implicit", spot="'transient ... FTCS ... fully implicit scheme', $\\Delta x$ and $\\Delta t$ given.",
   steps=["$\\alpha=k/\\rho c$, $Fo=\\alpha\\Delta t/\\Delta x^2$.", "Interior: $-Fo\\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\\,T_{i+1}^{n+1}=T_i^n$.", "Insulated end: $T_1=T_2$ (first order); fixed end: $T_N=T_b$. Move the known $Fo\\,T_b$ to the right side.", "Gauss elimination for each time step; the answer of one step is $T^n$ for the next."],
   key="Unconditionally stable; FTCS = Forward Time, Central Space.", asked=["25-2c", "m26-4", "a1-03"]),
 T(u="U2", kind="Numerical", name="Transient 1-D FDM, fully explicit", spot="'fully explicit scheme ($\\theta=0$)'.",
   steps=["$T_i^{n+1}=Fo\\,T_{i-1}^n+(1-2Fo)T_i^n+Fo\\,T_{i+1}^n$.", "Check stability first: $Fo\\le\\tfrac12$.", "March step by step in a table (time rows, node columns)."], key="Conditionally stable.", asked=["a1-03"]),
 T(u="U2", kind="Theory", name="Accuracy of FD solutions", spot="'consistency, stability and convergence'.",
   steps=["Errors: truncation and round-off.", "Consistency: FDE $\\to$ PDE as $\\Delta x,\\Delta t\\to0$ (truncation error $\\to0$).", "Stability: errors do not grow; explicit needs $Fo\\le\\tfrac12$, implicit always stable.", "Convergence: numerical $\\to$ exact solution on refining the grid.", "Lax: consistency + stability $\\Leftrightarrow$ convergence."], key="", asked=["25-2a"]),
 T(u="U3", kind="Numerical", name="Steady 1-D FVM with source", spot="'finite volume method ... control volumes ... heat generation'.",
   steps=["Interior: $a_W=a_E=k/\\Delta x$, $a_P=a_W+a_E-S_p\\Delta x$, $S_u=S_c\\Delta x$.", "Fixed end: $T_1=T_0$. Convective end (half CV): $a_W=k/\\Delta x$, $a_P=k/\\Delta x+h$, $S_u=hT_\\infty+S\\Delta x/2$.", "Symmetric slab of width $2a$: solve the half, mid-plane is insulated.", "Coefficient table, system, Gauss."], key="", asked=["25-3b", "a2-01"]),
 T(u="U3", kind="Numerical", name="Fin by FVM", spot="'rectangular fin ... length, thickness, breadth ... attached to a wall'.",
   steps=["$A_c=b\\,t$, perimeter $P=2b$ (sir ignores thickness).", "Interior: $a_W=a_E=kA_c/\\Delta x$, $a_P=2kA_c/\\Delta x+hP\\Delta x$, $S_u=hP\\Delta x\\,T_\\infty$.", "Base node: $T_1=T_b$. Insulated tip (half CV): $a_W=kA_c/\\Delta x$, $a_E=0$, $a_P=kA_c/\\Delta x+hP\\Delta x/2$, $S_u=hP\\dfrac{\\Delta x}{2}T_\\infty$.", "Gauss; heat loss $Q=\\sum hP\\,\\Delta x_{cv}(T-T_\\infty)$ with half widths at both end nodes."], key="Check: $T$ falls along the fin and flattens at the tip.", asked=["m26b-1b", "a2-02"]),
 T(u="U3", kind="Numerical", name="Transient FVM, fully implicit", spot="'unsteady ... FTCS ... fully implicit ... control volumes'.",
   steps=["$a_P^0=\\rho c\\Delta x/\\Delta t$.", "Interior: $(a_P^0+2k/\\Delta x)T_P-\\dfrac{k}{\\Delta x}T_W-\\dfrac{k}{\\Delta x}T_E=a_P^0T_P^0$.", "Mid-plane (half CV): $(a_P^0/2+k/\\Delta x)T_1-\\dfrac{k}{\\Delta x}T_2=\\dfrac{a_P^0}{2}T_1^0$.", "Convective surface (half CV): $(a_P^0/2+k/\\Delta x+h)T_N-\\dfrac{k}{\\Delta x}T_{N-1}=\\dfrac{a_P^0}{2}T_N^0+hT_\\infty$.", "Gauss per time step."], key="", asked=["25-3c", "a2-03"]),
 T(u="U3", kind="Numerical", name="Transient FVM, fully explicit", spot="'fully explicit' with convection, sometimes no $\\Delta t$ given.",
   steps=["$Fo=\\alpha\\Delta t/\\Delta x^2$, $Bi=h\\Delta x/k$.", "Mid-plane: $T_1^{new}=T_1+2Fo(T_2-T_1)$.", "Interior: $T_i^{new}=Fo\\,T_{i-1}+(1-2Fo)T_i+Fo\\,T_{i+1}$.", "Surface: $T_N^{new}=T_N+2Fo[(T_{N-1}-T_N)+Bi(T_\\infty-T_N)]$.", "If $\\Delta t$ is not given: $\\Delta t\\le\\dfrac{\\Delta x^2}{2\\alpha(1+Bi)}$ (surface node is strictest)."], key="Check: cooling moves inward one node per step.", asked=["m26b-1c", "a2-03"]),
 T(u="U3", kind="Theory", name="General FVM procedure", spot="'general solution procedure of finite volume method for diffusion'.",
   steps=["Step I grid (CVs, faces $w$, $e$, half CVs at boundaries).", "Step II integrate the GDE over the CV.", "Step III linear profile for face gradients; linearise $S=S_u+S_p\\phi_P$.", "Step IV $a_P\\phi_P=a_W\\phi_W+a_E\\phi_E+S_u$ with the coefficient formulas.", "Step V assemble and solve (Gauss / TDMA)."], key="Draw $W$ — $w$ — $P$ — $e$ — $E$.", asked=["25-3a", "m26b-1a"]),
 T(u="U4", kind="Numerical", name="Convection-diffusion with CDS", spot="'central differencing scheme' with $\\rho$, $u$, $\\Gamma$, source or insulated end.",
   steps=["$F=\\rho u$, $D=\\Gamma/\\Delta x$, $Pe=F/D$; state $Pe\\le2$ so CDS is admissible.", "Interior: $a_W=D+F/2$, $a_E=D-F/2$, $a_P=a_W+a_E$, $S_u=S\\Delta x$.", "Fixed end: $T$ given. Insulated end (half CV): $-(D+F/2)T_{N-1}+(D+F/2)T_N=S\\Delta x/2$.", "Gauss."], key="Uniform grid: $a_P=2D$.", asked=["25-4b", "m26b-2a", "a3-01"]),
 T(u="U4", kind="Numerical", name="Convection-diffusion with UDS", spot="'upwind differencing scheme', often a heat flux at the inlet.",
   steps=["$F=\\rho u$, $D=\\Gamma/\\Delta x$.", "Flow in $+x$: $a_W=D+F$, $a_E=D$, $a_P=a_W+a_E$.", "Heat-flux inlet node: $D(T_1-T_2)=q$. Fixed outlet: $T_N$ given.", "Gauss."], key="UDS is bounded at any $Pe$ but first order.", asked=["25-4c", "m26b-2b", "a3-02"]),
 T(u="U4", kind="Theory", name="Assessment of CDS", spot="'assessment of central differencing ... properties of discretisation schemes'.",
   steps=["Conservativeness: consistent face fluxes, so yes.", "Boundedness: needs positive coefficients and Scarborough; $a_E=D-F/2<0$ if $Pe>2$, so bounded only for $Pe\\le2$.", "Transportiveness: weights both neighbours $\\tfrac12$, does not see flow direction, so no at high $Pe$.", "Accuracy: second order ($O(\\Delta x^2)$).", "Verdict: use only for $Pe\\le2$."], key="", asked=["25-4a"]),
 T(u="U5", kind="Numerical", name="SIMPLE on a constant-area duct", spot="'determine the corrected pressure field ... and velocity field ... SIMPLE', $d_i$ and guessed $u^*$ given.",
   steps=["$u_i^*=u_i(\\text{given})+d_i(P^*_{I-1}-P^*_I)$ with $P^*=0$ at the unknown nodes and the outlet $P$ given (only the last face changes).", "P' rows from continuity: $a_W=d_w$, $a_E=d_e$, $b=u_w^*-u_e^*$; inlet face $d=0$; $P'=0$ at the outlet node.", "Solve the P' system (Gauss).", "$P=P^*+P'$; $u_i=u_i^*+d_i(P'_{I-1}-P'_I)$.", "Check: every face velocity equals the inlet velocity."], key="Sir's April 2025: $u_3^*=5+7.5(0-10)=-70$.", asked=["25-5b", "25-5c", "a3-04", "a3-05"]),
 T(u="U5", kind="Numerical", name="SIMPLE on a tapering duct", spot="Face areas $A_1, A_2, \\dots$ given.",
   steps=["Same as constant area, but $a_W=A_wd_w$, $a_E=A_ed_e$, $b=(Au^*)_w-(Au^*)_e$.", "Check: $A\\,u$ equal at every face."], key="", asked=["a3-06"]),
 T(u="U5", kind="Theory", name="SIMPLE flow chart / pressure-correction derivation", spot="'Draw the general solution methodology of SIMPLE' or 'derive the pressure-correction equation'.",
   steps=["Flow chart: guess $P^*$ → momentum for $u^*$ → P' equation → correct $P$, $u$ → other equations → converged? else repeat.", "Derivation: $u_e=u_e^*+d_e(P'_P-P'_E)$, $d_e=A_e/a_e$ (drop $\\sum a_{nb}u'_{nb}$); put into continuity; collect: $a_PP'_P=a_EP'_E+a_WP'_W+b'$.", "Notes: staggered grid avoids checkerboard; under-relax $P=P^*+\\alpha_PP'$."], key="SIMPLE = Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972).", asked=["25-5a"]),
]
TYPES += [
 T(u="U1", kind="Theory", name="General transport equation → continuity, momentum, energy (backup)", spot="'Write the general transport equation and obtain mass, momentum and energy equations'.",
   steps=["$\\dfrac{\\partial(\\rho\\phi)}{\\partial t} + \\nabla\\cdot(\\rho\\vec V\\phi) = \\nabla\\cdot(\\Gamma\\nabla\\phi) + S_\\phi$: transient + convection = diffusion + source.", "Table: continuity $\\phi = 1, \\Gamma = 0, S = 0$; momentum $\\phi = \\vec V, \\Gamma = \\mu, S = \\rho\\vec g - \\nabla P$; energy $\\phi = c_pT, \\Gamma = k/c_p, S = \\dot q_G$; species $\\phi = Y_i, \\Gamma = \\rho D$.", "Write each resulting equation."], key="Practised in Mock 3 Q1(a).", asked=[]),
 T(u="U1", kind="Theory", name="Dirichlet, Neumann, Robin boundary conditions (backup)", spot="'Explain the types of boundary conditions with examples'.",
   steps=["Dirichlet: value given, $T|_{x=0} = T_0$.", "Neumann: flux given, heater $k\\,dT/dx|_{x=L} = q_0$; insulated $dT/dx = 0$.", "Robin: convection, $-k\\,dT/dx|_{x=L} = h(T_L - T_\\infty)$.", "Interface: $T$ and flux continuous."], key="Practised in Mock 2 Q1(a).", asked=[]),
 T(u="U2", kind="Theory", name="Taylor-series derivation of FD formulas (backup)", spot="'Derive forward, backward, central difference ... order of error'.",
   steps=["Write $\\phi_{i+1}$ and $\\phi_{i-1}$ as Taylor series.", "Forward / backward: $O(\\Delta x)$; central first derivative (subtract): $O(\\Delta x^2)$; second derivative (add): $\\dfrac{\\phi_{i+1} - 2\\phi_i + \\phi_{i-1}}{\\Delta x^2} + O(\\Delta x^2)$."], key="Practised in Mock 2 Q2(a).", asked=[]),
 T(u="U2", kind="Theory", name="Explicit vs implicit schemes and stability (backup)", spot="'Derive explicit and implicit FD equations and compare stability'.",
   steps=["Explicit: $T_i^{n+1} = Fo\\,T_{i-1}^n + (1 - 2Fo)T_i^n + Fo\\,T_{i+1}^n$, stable for $Fo \\le 1/2$.", "Implicit: $-Fo\\,T_{i-1}^{n+1} + (1 + 2Fo)T_i^{n+1} - Fo\\,T_{i+1}^{n+1} = T_i^n$, always stable, matrix each step.", "Comparison table: unknowns, stability, cost, accuracy."], key="Practised in Mock 3 Q2(a).", asked=[]),
 T(u="U3", kind="Theory", name="θ-scheme: explicit, Crank-Nicolson, implicit (backup)", spot="'Compare explicit, Crank-Nicolson and implicit schemes ... weighting factor'.",
   steps=["General: flux $= \\theta(\\text{new}) + (1 - \\theta)(\\text{old})$.", "$\\theta = 0$ explicit (conditional: $\\Delta t \\le \\rho c\\Delta x^2/2k$ for an interior node; a convective boundary node is stricter); $\\theta = 0.5$ Crank-Nicolson; $\\theta = 1$ implicit (unconditional)."], key="Practised in Mock 2 Q3(a).", asked=[]),
 T(u="U3", kind="Theory", name="FVM discretised equation with linearised source (backup)", spot="'Derive the discretised equation ... coefficients'.",
   steps=["Integrate over the CV, linear profile at the faces, $\\bar S\\Delta V = S_c\\Delta V + S_p\\Delta V\\phi_P$.", "$a_W = k_wA_w/\\delta x_{WP}$, $a_E = k_eA_e/\\delta x_{PE}$, $a_P = a_W + a_E - S_p\\Delta V$, $S_u = S_c\\Delta V$; keep $S_p \\le 0$."], key="Practised in Mock 3 Q3(a).", asked=[]),
 T(u="U4", kind="Theory", name="Convection-diffusion FVM: F, D, Pe and CDS/UDS derivation (backup)", spot="'Develop the discretised equation ... central / upwind ... Peclet'.",
   steps=["$F_e\\phi_e - F_w\\phi_w = D_e(\\phi_E - \\phi_P) - D_w(\\phi_P - \\phi_W)$; $F = \\rho u$, $D = \\Gamma/\\delta x$, $Pe = F/D$.", "CDS: $a_W = D + F/2$, $a_E = D - F/2$, needs $Pe \\le 2$.", "UDS ($F > 0$): $a_W = D + F$, $a_E = D$; bounded at any $Pe$, first order, false diffusion."], key="Practised in Mock 2 Q4(a) and Mock 3 Q4(a).", asked=[]),
 T(u="U5", kind="Theory", name="Staggered grid and under-relaxation (backup)", spot="'Why staggered grid?' / 'role of under-relaxation'.",
   steps=["Collocated grid: $\\partial P/\\partial x \\approx (P_E - P_W)/2\\delta x$ cannot see a checkerboard (100, 50, 100, 50).", "Staggered: $P$ at nodes, $u$ at faces, so the pressure difference across each velocity uses adjacent nodes.", "Under-relaxation: $P = P^* + \\alpha_PP'$, $u^{new} = \\alpha_uu^{calc} + (1 - \\alpha_u)u^{old}$, $0 < \\alpha < 1$."], key="Practised in Mock 2 Q5(a).", asked=[]),
]

# ---------------- one-page formula sheet for the Quick revise tab (two columns, variations, GDE builder)
def two(lh, rh, l, r):
    return f'<div class="two"><div><h4>{lh}</h4>{l}</div><div><h4>{rh}</h4>{r}</div></div>'
def ul(items): return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"
SHEET = (
 '<style>.sheet{background:#fff;color:#111;border:2px solid #1f3a5f;border-radius:8px;padding:10px 14px;margin:8px 0 14px;font-size:14.5px;line-height:1.55}'
 '.sheet h3{margin:10px 0 4px;font-size:16px;border-bottom:1px solid #bbb}.sheet h4{margin:4px 0;font-size:14px;color:#1f3a5f}'
 '.sheet .two{display:grid;grid-template-columns:1fr 1fr;gap:12px}.sheet .two>div{border:1px solid #ddd;border-radius:6px;padding:4px 8px;background:#fafbff}'
 '.sheet ul{margin:2px 0;padding-left:18px}.sheet table{border-collapse:collapse;width:100%;font-size:13.5px}.sheet td,.sheet th{border:1px solid #bbb;padding:3px 6px;vertical-align:top}'
 '.sheet .warn{background:#fff4dc;padding:3px 8px;border-radius:4px}.sheet .katex-display{overflow-x:auto;overflow-y:hidden}.sheet table{display:block;max-width:100%;overflow-x:auto;position:relative}@media(max-width:700px){.sheet .two{grid-template-columns:1fr}.sheet{padding:8px;font-size:14px}.sheet td,.sheet th{padding:3px 4px}}</style>'
 '<div class="sheet"><h3>0. Read the question first (30 seconds, before writing anything)</h3>'
 '<p class="warn">Underline: <b>steady or transient</b> · <b>FDM or FVM</b> · <b>scheme</b> (CDS / UDS / explicit / implicit) · <b>N</b> ("node points" or "control volumes") · <b>each end</b> (fixed / flux / insulated / convection) · <b>source</b> (constant or depends on $T$) · <b>what to find</b> (after how many time steps? heat flux? Δt?). Write these as <b>Given</b> and <b>To find</b>, then start.</p>'
 '<h3>1. Write the GDE from the words</h3>'
 '<table><tr><th>Question says</th><th>GDE</th></tr>'
 '<tr><td>steady conduction with heat generation</td><td>$k\\dfrac{d^2T}{dx^2} + q_G = 0$</td></tr>'
 '<tr><td>transient / unsteady conduction</td><td>$\\dfrac{\\partial T}{\\partial t} = \\alpha\\dfrac{\\partial^2 T}{\\partial x^2}$ (FVM form: $\\rho c\\dfrac{\\partial T}{\\partial t} = \\dfrac{\\partial}{\\partial x}\\left(k\\dfrac{\\partial T}{\\partial x}\\right)$)</td></tr>'
 '<tr><td>fin attached to a wall</td><td>$\\dfrac{d}{dx}\\left(kA_c\\dfrac{dT}{dx}\\right) - hP(T - T_\\infty) = 0$</td></tr>'
 '<tr><td>air / fluid flows over a plate, convection-diffusion</td><td>$\\dfrac{d}{dx}(\\rho uT) = \\dfrac{d}{dx}\\left(\\Gamma\\dfrac{dT}{dx}\\right) + S$</td></tr>'
 '<tr><td>steady flow in a duct (SIMPLE)</td><td>$\\dfrac{d}{dx}(\\rho uA) = 0$, $\\;\\dfrac{d}{dx}(\\rho uuA) = -A\\dfrac{dP}{dx}$</td></tr>'
 '<tr><td>"predict the mathematical behaviour"</td><td>$A\\phi_{xx} + B\\phi_{xy} + C\\phi_{yy} = 0$, use $B^2 - 4AC$</td></tr></table>'
 '<h3>2. Small numbers (compute these first, they go into every row)</h3>'
 + two("Conduction (U2, U3)", "Convection and flow (U4, U5)",
   ul(["$\\alpha = \\dfrac{k}{\\rho c}$: how fast heat spreads", "$Fo = \\dfrac{\\alpha\\Delta t}{\\Delta x^2}$: how far heat moves in one step, in grid gaps", "$Bi = \\dfrac{h\\Delta x}{k}$: surface convection vs conduction (convective node only)", "$a_P^0 = \\dfrac{\\rho c\\Delta x}{\\Delta t}$: heat stored per CV per step (half at a boundary node)", "$S_u = \\dfrac{q_G\\Delta x^2}{k}$ (FDM) or $S\\Delta x$ (FVM)", "fin: $A_c = b\\,t$, $P = 2b$ (sir)"]),
   ul(["$F = \\rho u$: flow carries $\\phi$ downstream", "$D = \\dfrac{\\Gamma}{\\Delta x}$: diffusion spreads $\\phi$ both ways", "$Pe = \\dfrac{F}{D}$: small = diffusion wins (CDS OK), above 2 = flow wins (UDS)", "SIMPLE: $d_i$ is given; $u^*_i = \\text{given} + d_i(P^*_{up} - P^*_{down})$"]))
 + '<h3>3. FDM (Unit 2) | FVM (Unit 3): the interior row</h3>'
 + two("FDM (finite difference)", "FVM (control volume)",
   ul(["steady: $-T_{i-1} + 2T_i - T_{i+1} = \\dfrac{q_G\\Delta x^2}{k}$", "source $q_0 + \\beta T$: diagonal $2 - \\dfrac{\\beta\\Delta x^2}{k}$, RHS $\\dfrac{q_0\\Delta x^2}{k}$", "implicit: $-Fo\\,T_{i-1} + (1 + 2Fo)T_i - Fo\\,T_{i+1} = T_i^{old}$ (always stable)", "explicit: $T_i^{new} = Fo\\,T_{i-1} + (1 - 2Fo)T_i + Fo\\,T_{i+1}$ (needs $Fo \\le \\tfrac12$)"]),
   ul(["steady: $a_W = a_E = \\dfrac{k}{\\Delta x}$, $a_P = a_W + a_E - S_p\\Delta x$, $S_u = S_c\\Delta x$", "fin: $a_W = a_E = \\dfrac{kA_c}{\\Delta x}$, $a_P = \\dfrac{2kA_c}{\\Delta x} + hP\\Delta x$, $S_u = hP\\Delta x\\,T_\\infty$", "implicit: $(a_P^0 + \\dfrac{2k}{\\Delta x})T_P - \\dfrac{k}{\\Delta x}(T_W + T_E) = a_P^0T_P^{old}$", "explicit: same as FDM with $Fo$; surface node adds $Bi$"]))
 + '<h3>4. CDS (Central) | UDS (Upwind): Unit 4, the only difference is the face value</h3>'
 + '<p>Both start from $F(\\phi_e - \\phi_w) = D(\\phi_E - \\phi_P) - D(\\phi_P - \\phi_W) + S\\Delta x$.</p>'
 + two("CDS: face = average", "UDS: face = upstream value",
   ul(["$\\phi_e = \\dfrac{\\phi_P + \\phi_E}{2}$, flow shared half-half", "$a_W = D + \\dfrac{F}{2}$, $\\;a_E = D - \\dfrac{F}{2}$, $\\;a_P = a_W + a_E$", "east loses $F/2$ and must stay $\\ge 0$ $\\Rightarrow$ <b>$Pe \\le 2$</b>", "2nd order accurate, not bounded for $Pe > 2$"]),
   ul(["$\\phi_e = \\phi_P$ (flow in $+x$), all flow from the west", "$a_W = D + F$, $\\;a_E = D$, $\\;a_P = a_W + a_E$", "all coefficients positive $\\Rightarrow$ stable at any $Pe$", "1st order, false diffusion"]))
 + '<p>Check for both: $a_P = a_W + a_E$ (CDS: $2D$, UDS: $2D + F$).</p>'
 + '<h3>5. Boundary rows: the only part that changes between questions</h3>'
 + '<table><tr><th>End condition</th><th>FDM row</th><th>FVM row (boundary node owns a half CV)</th></tr>'
 '<tr><td>fixed temperature</td><td>$T_1 = T_0$</td><td>$T_1 = T_0$</td></tr>'
 '<tr><td>insulated / symmetry ($dT/dx = 0$)</td><td>$T_1 = T_2$ (or $T_N = T_{N-1}$)</td><td>half CV, no flux out: fin tip $a_E = 0$, $a_P = \\dfrac{kA_c}{\\Delta x} + \\dfrac{hP\\Delta x}{2}$; CDS end $-(D + \\tfrac F2)T_{N-1} + (D + \\tfrac F2)T_N = \\dfrac{S\\Delta x}{2}$; transient mid-plane $(\\tfrac{a_P^0}{2} + \\tfrac{k}{\\Delta x})T_1 - \\tfrac{k}{\\Delta x}T_2 = \\tfrac{a_P^0}{2}T_1^{old}$</td></tr>'
 '<tr><td>heat flux $q$ into the domain</td><td>$k\\dfrac{T_N - T_{N-1}}{\\Delta x} = q$</td><td>UDS inlet: $D(T_1 - T_2) = q$</td></tr>'
 '<tr><td>convection $h$, $T_\\infty$</td><td>(not asked in FDM)</td><td>steady: $a_P = \\dfrac{k}{\\Delta x} + h$, $S_u = hT_\\infty + \\dfrac{S\\Delta x}{2}$; implicit: $(\\tfrac{a_P^0}{2} + \\tfrac{k}{\\Delta x} + h)T_N - \\tfrac{k}{\\Delta x}T_{N-1} = \\tfrac{a_P^0}{2}T_N^{old} + hT_\\infty$; explicit: $T_N^{new} = T_N + 2Fo[(T_{N-1} - T_N) + Bi(T_\\infty - T_N)]$</td></tr></table>'
 + '<h3>6. If the question varies, here is the flow</h3>'
 + '<table><tr><th>Variation in the question</th><th>What changes</th></tr>'
 '<tr><td>"5 node points" vs "5 control volumes"</td><td>sir reads both as 5 divisions = 6 nodes; write your reading in one line</td></tr>'
 '<tr><td>one end fixed → flux / insulated / convection</td><td>only that boundary row (table 5); interior rows stay the same</td></tr>'
 '<tr><td>source becomes $T$-dependent ($q_0 + \\beta T$)</td><td>$\\beta T$ moves to the left: diagonal $2 - \\beta\\Delta x^2/k$</td></tr>'
 '<tr><td>steady → transient</td><td>add $Fo$ or $a_P^0$; implicit = matrix per step, explicit = march with $Fo \\le \\tfrac12$</td></tr>'
 '<tr><td>no $\\Delta t$ given (explicit)</td><td>find $\\Delta t_{max}$ from the strictest node: $\\Delta t \\le \\dfrac{\\Delta x^2}{2\\alpha(1 + Bi)}$</td></tr>'
 '<tr><td>CDS ↔ UDS</td><td>only $a_W$, $a_E$ change (table 4); for CDS write $Pe \\le 2$ first</td></tr>'
 '<tr><td>SIMPLE 3 nodes ↔ 4 nodes</td><td>one more P\' row; same steps</td></tr>'
 '<tr><td>SIMPLE constant area ↔ tapering</td><td>multiply by face area: $a_W = A_wd_w$, $a_E = A_ed_e$, $b = (Au^*)_w - (Au^*)_e$; check $Au$ equal</td></tr>'
 '<tr><td>classification: number $M$ given vs region in $x$, $y$</td><td>put the number in and get the sign of $B^2 - 4AC$; for a region, solve $B^2 - 4AC = 0$ to split it</td></tr></table>'
 + '<h3>7. Theory that was not asked before: the 5-part frame (never leave it blank)</h3>'
 + ul(["<b>1. Definition</b> in one line (what it is and why it is needed).", "<b>2. Equation or derivation</b> (start from the GDE or Taylor series, 3-4 lines).", "<b>3. Figure or table</b> (CV sketch $W - w - P - e - E$, flow chart, or comparison table).", "<b>4. Advantages and limitations</b> (stability, accuracy order, cost).", "<b>5. Conclusion</b> (when to use it)."])
 + '<p>Asked theory (learn these 5 word for word): CFD-code flow chart · consistency, stability, convergence + Lax · FVM procedure (Steps I-V) · assessment of CDS · SIMPLE flow chart.</p></div>'
)

TYPES += [
 T(u="U5", kind="Theory", name="SIMPLER, SIMPLEC and PISO (syllabus, not in sir's notes: textbook answer)", spot="'Compare SIMPLE, SIMPLER, SIMPLEC and PISO' / 'explain the variants of SIMPLE'.",
   steps=["<b>SIMPLE</b> (Patankar and Spalding, 1972): guess $P^*$ → momentum for $u^*$ → $P'$ equation → correct $P$ and $u$; drops $\\sum a_{nb}u'_{nb}$, so it needs under-relaxation of $P$ ($\\alpha_P \\approx 0.3$-0.8).",
          "<b>SIMPLER</b> (SIMPLE-Revised, Patankar 1980): first solves a <b>pressure equation</b> directly from pseudo-velocities $\\hat u = \\dfrac{\\sum a_{nb}u_{nb} + b}{a_e}$, so the pressure field is obtained without approximation; $P'$ is used only to correct the velocities. Fewer iterations, about 30% more work per iteration.",
          "<b>SIMPLEC</b> (SIMPLE-Consistent, Van Doormaal and Raithby 1984): keeps the neighbour corrections consistently, $d_e = \\dfrac{A_e}{a_e - \\sum a_{nb}}$ instead of $\\dfrac{A_e}{a_e}$; the pressure correction is not over-estimated, so little or no pressure under-relaxation is needed.",
          "<b>PISO</b> (Pressure-Implicit with Splitting of Operators, Issa 1986): one predictor + <b>two corrector</b> steps per time step; built for <b>transient</b> flows, non-iterative per step, more memory and work per step.",
          "Comparison table: equation solved for $P$ (SIMPLE: $P'$ only; SIMPLER: $P$ + $P'$; SIMPLEC: $P'$ with consistent $d$; PISO: $P'$ twice) · under-relaxation needed (yes / less / little / not per step) · best for (steady / steady, faster / steady, robust / unsteady)."],
   key="Write the table; one line each on what changes from SIMPLE.", asked=[]),
 T(u="U5", kind="Theory", name="Turbulence models: Reynolds averaging, mixing length, k-ε (syllabus, not in sir's notes: textbook answer)", spot="'Explain the mixing length model' / 'k-epsilon model' / 'Reynolds averaged equations'.",
   steps=["<b>Reynolds averaging:</b> $u = \\bar u + u'$; averaging the Navier-Stokes equations (RANS) leaves extra <b>Reynolds stresses</b> $-\\rho\\overline{u'v'}$, which need a model (closure problem).",
          "<b>Boussinesq hypothesis:</b> $-\\rho\\overline{u'v'} = \\mu_t\\dfrac{\\partial\\bar u}{\\partial y}$, with $\\mu_t$ the turbulent (eddy) viscosity.",
          "<b>Mixing-length model</b> (Prandtl, zero-equation): $\\mu_t = \\rho\\,l_m^2\\left|\\dfrac{\\partial\\bar u}{\\partial y}\\right|$; simple and cheap, good for thin shear layers and boundary layers; $l_m$ must be specified, fails for separated and recirculating flows.",
          "<b>k-ε model</b> (two-equation): transport equations for turbulent kinetic energy $k$ and its dissipation rate $\\varepsilon$; $\\mu_t = \\rho C_\\mu\\dfrac{k^2}{\\varepsilon}$, standard constants $C_\\mu = 0.09$, $C_{1\\varepsilon} = 1.44$, $C_{2\\varepsilon} = 1.92$, $\\sigma_k = 1.0$, $\\sigma_\\varepsilon = 1.3$.",
          "k-ε: most widely used, good for high-Re fully turbulent flows, needs wall functions near walls; weak for strong curvature, swirl, separation and low-Re flows."],
   key="Frame: definition → equation → table (zero vs two-equation) → pros and cons → when to use.", asked=[]),
]

NOTE1 = "Mock 1 is the write-along paper: try each part yourself, then open its solution and copy it out by hand."
NOTE2 = "Mock 2 is the blind paper: 3 hours (or 90 minutes for speed), closed book, then mark yourself with the solutions."
payload = "window.MOCKS = " + json.dumps({"css": APP_CSS, "p1": pbody(1, m1, NOTE1), "p2": pbody(2, m2, NOTE2), "theory": {"m2": [ALLPARTS[10 + 2 * k] for k in range(5)], "m3": [ALLPARTS[20 + 2 * k] for k in range(5)]}, "weights": {
 "25-1a": "CFD-code flowchart: asked 2x (Apr 2025 Q1(a), MST-1 Q1)", "m26-1": "CFD-code flowchart: asked 2x (Apr 2025 Q1(a), MST-1 Q1)",
 "25-1c": "Velocity-potential classification: asked 3x word for word (Apr 2025 Q1(c), MST-1 Q2, A1 Q1). TOP WEIGHT", "m26-2": "Velocity-potential classification: asked 3x word for word (Apr 2025 Q1(c), MST-1 Q2, A1 Q1). TOP WEIGHT", "a1-01": "Velocity-potential classification: asked 3x word for word (Apr 2025 Q1(c), MST-1 Q2, A1 Q1). TOP WEIGHT",
 "25-1b": "Euler-Tricomi classification: asked 1x (Apr 2025 Q1(b)); same method as the 3x velocity potential",
 "25-2a": "Accuracy (consistency, stability, convergence): asked 1x (Apr 2025 Q2(a)); the only U2 theory ever asked",
 "m26-3": "Steady FDM with source: type asked 3x (MST-1 Q3, A1 Q2, Apr 2025 Q2(b)); MST-1 Q3 and A1 Q2 both have a T-dependent source + heater flux", "a1-02": "Steady FDM with source: type asked 3x (MST-1 Q3, A1 Q2, Apr 2025 Q2(b))", "25-2b": "Steady FDM with source: type asked 3x (Apr 2025 Q2(b), MST-1 Q3, A1 Q2); this one has both ends fixed",
 "m26-4": "Transient FDM, fully implicit: type asked 3x (MST-1 Q4, Apr 2025 Q2(c), A1 Q3)", "25-2c": "Transient FDM, fully implicit: type asked 3x (Apr 2025 Q2(c), MST-1 Q4, A1 Q3)", "a1-03": "Transient FDM: implicit type asked 3x; its explicit part is the only explicit FDM ever asked (1x)",
 "25-3a": "FVM procedure: asked 2x (Apr 2025 Q3(a), MST-2 Q1(a))", "m26b-1a": "FVM procedure: asked 2x (Apr 2025 Q3(a), MST-2 Q1(a))",
 "m26b-1b": "Fin by FVM: asked 2x word for word (MST-2 Q1(b), A2 Q2)", "a2-02": "Fin by FVM: asked 2x word for word (MST-2 Q1(b), A2 Q2)",
 "m26b-1c": "Transient FVM slab with convection: asked 2x word for word (MST-2 Q1(c), A2 Q3)", "a2-03": "Transient FVM slab with convection: asked 2x word for word (MST-2 Q1(c), A2 Q3); A2 asks explicit AND implicit",
 "25-3c": "Transient FVM, fully implicit: type asked 2x (Apr 2025 Q3(c), A2 Q3(ii))",
 "25-3b": "Steady FVM with source: type asked 2x (Apr 2025 Q3(b), A2 Q1)", "a2-01": "Steady FVM with source + convection: type asked 2x (A2 Q1, Apr 2025 Q3(b))",
 "25-4a": "Assessment of CDS: asked 1x (Apr 2025 Q4(a)); the only U4 theory ever asked",
 "25-4b": "CDS convection-diffusion: type asked 3x (Apr 2025 Q4(b), MST-2 Q2(a), A3 Q1)", "m26b-2a": "CDS convection-diffusion: type asked 3x (MST-2 Q2(a), A3 Q1 near-identical, Apr 2025 Q4(b))", "a3-01": "CDS convection-diffusion: type asked 3x (A3 Q1, MST-2 Q2(a) near-identical, Apr 2025 Q4(b))",
 "25-4c": "UDS convection-diffusion: type asked 3x (Apr 2025 Q4(c), MST-2 Q2(b), A3 Q2)", "m26b-2b": "UDS with heat-flux inlet: type asked 3x (MST-2 Q2(b), A3 Q2 near-identical, Apr 2025 Q4(c))", "a3-02": "UDS with heat-flux inlet: type asked 3x (A3 Q2, MST-2 Q2(b) near-identical, Apr 2025 Q4(c))",
 "a3-03": "QUICK scheme: asked 1x (A3 Q3 only). LOWEST weight, skip if short of time",
 "25-5a": "SIMPLE flowchart: asked 1x (Apr 2025 Q5(a)); the only U5 theory ever asked",
 "25-5b": "SIMPLE, constant area, 3 nodes: asked 2x word for word (Apr 2025 Q5(b), A3 Q4); SIMPLE type asked 4x. TOP WEIGHT", "a3-04": "SIMPLE, constant area, 3 nodes: asked 2x word for word (A3 Q4, Apr 2025 Q5(b)); SIMPLE type asked 4x. TOP WEIGHT",
 "25-5c": "SIMPLE, constant area, 4 nodes: asked 2x (Apr 2025 Q5(c), A3 Q5); SIMPLE type asked 4x. TOP WEIGHT", "a3-05": "SIMPLE, constant area, 4 nodes: asked 2x (A3 Q5, Apr 2025 Q5(c)); SIMPLE type asked 4x",
 "a3-06": "SIMPLE, tapering duct: asked 1x (A3 Q6)"
}, "purpose": {"1": "Top weight, part 1: velocity potential (asked 3x word for word), steady FDM (type asked 3x), SIMPLE 3-node (asked 2x word for word). Read each solution fully, then write it once.", "2": "Top weight, part 2: fin (asked 2x word for word), CDS with source (type asked 3x), SIMPLE 4-node (asked 2x). Read each solution fully, then write it once."}, "sheet": SHEET, "exact": {"1": [[1, "25-1a", "m26-2"], [2, "25-2a", "m26-3"], [5, "25-5a", "25-5b"]], "2": [[3, "m26b-1a", "m26b-1b"], [4, "25-4a", "m26b-2a"], [5, "T:m3:4", "25-5c"]]}}) + ";\nwindow.TYPES = " + json.dumps(TYPES) + ";\n"
for d in sys.argv[1:]:
    d = pathlib.Path(d)
    assert (d / "index.html").exists(), f"not a site dir: {d}"
    (d / "data" / "mocks.js").write_text(payload, encoding="utf-8")
    idx = (d / "index.html").read_text(encoding="utf-8")
    idx = re.sub(r'\n?<a id="mockbtn"[^\n]*</a>', '', idx)
    if '"data/mocks.js' not in idx:
        idx = idx.replace('window.ME_DATA = ["data/course.js", "data/resources.js"', 'window.ME_DATA = ["data/course.js", "data/resources.js", "data/mocks.js"', 1)
    assert '"data/mocks.js' in idx
    (d / "index.html").write_text(idx, encoding="utf-8")
    if (d / "mock.html").exists(): (d / "mock.html").unlink()
    log(f"wrote {d / 'data/mocks.js'} ({len(payload)//1024} KB), index.html loads it, mock.html removed")
log("PASS")
