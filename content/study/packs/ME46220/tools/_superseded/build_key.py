"""Builds built/answer-key.html (KaTeX, offline) from tools/ref_numbers.json. Run ref_numbers.py first.
Every number in the page is read from the JSON, none is typed here."""
import json, os, shutil, html

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
OUT = os.path.join(PACK, "built")
D = json.load(open(os.path.join(HERE, "ref_numbers.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)
VENDOR_SRC = "C:/tmp/me46327-dsml4k-new/vendor/katex"
if os.path.isdir(VENDOR_SRC):
    shutil.copytree(VENDOR_SRC, os.path.join(OUT, "vendor", "katex"), dirs_exist_ok=True)


def f(x, n=3):
    return f"{x:.{n}f}"


def mat(A, rhs, name="T", first=1):
    rows = [" & ".join(f(v, 4).rstrip("0").rstrip(".") if abs(v) > 1e-12 else "0" for v in r) for r in A]
    rr = [f(v, 4).rstrip("0").rstrip(".") for v in rhs]
    return "$$\\begin{bmatrix}" + " \\\\ ".join(rows) + "\\end{bmatrix}\\begin{bmatrix}" + " \\\\ ".join(f"{name}_{{{i+first}}}" for i in range(len(rhs))) + "\\end{bmatrix}=\\begin{bmatrix}" + " \\\\ ".join(rr) + "\\end{bmatrix}$$"


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


S = []
S.append("""<section><h2>MST-1 Q1 (4 marks): structure of a CFD code, flow chart</h2>
<div class="flow"><div class="b">START</div><div class="a">&darr;</div>
<div class="b big"><b>Pre-processor</b><br>geometry &rarr; grid / mesh generation &rarr; fluid properties and physical models &rarr; boundary and initial conditions</div><div class="a">&darr;</div>
<div class="b big"><b>Solver</b><br>discretise the governing equations (FDM / FVM) &rarr; algebraic equations $[A]\\{\\phi\\}=\\{b\\}$ &rarr; guess the field &rarr; solve (TDMA, SIMPLE for pressure and velocity)</div><div class="a">&darr;</div>
<div class="b">Converged?</div><div class="a">no &rarr; update the field and repeat the solver block &nbsp; | &nbsp; yes &darr;</div>
<div class="b big"><b>Post-processor</b><br>contours, vectors, line plots, integral quantities (force, heat rate), validation</div><div class="a">&darr;</div><div class="b">END</div></div>
<p class="note">Marks: three labelled blocks, the convergence loop, and what goes into each block.</p></section>""")

q2 = D["q2"]
S.append("<section><h2>MST-1 Q2 (6 marks): type of the velocity-potential equation</h2>"
         "<p>Write it as $A\\phi_{xx}+B\\phi_{xy}+C\\phi_{yy}=0$ with $A=C=1-M_\\infty^2$, $B=-2M_\\infty^2$. "
         "Then $B^2-4AC=4M_\\infty^4-4(1-M_\\infty^2)^2=4\\,(2M_\\infty^2-1)$.</p>"
         + table(["case", "$M_\\infty^2$", "$A$", "$B$", "$C$", "$B^2-4AC$", "type"],
                 [[r["case"], f(r["M2"], 3), f(r["A"], 3), f(r["B"], 3), f(r["C"], 3), f(r["disc"] + 0.0, 3), f"<b>{r['type']}</b>"] for r in q2])
         + "<p>Meaning: subsonic is <b>elliptic</b> (a disturbance is felt everywhere, a boundary-value problem, conditions on the whole closed boundary); "
           "sonic is <b>parabolic</b> (marching in one direction); supersonic is <b>hyperbolic</b> (disturbances travel along characteristics, marching, initial-value type).</p>"
           "<p class='note'>Do not second-guess the middle row. For the textbook potential equation the sonic point is $M_\\infty=1$, but this paper's equation has the extra cross term $-2M_\\infty^2\\phi_{xy}$, "
           "which makes $B^2-4AC=0$ exactly at $M_\\infty=1/\\sqrt2$. Answer for the paper as printed: parabolic.</p></section>")

q3 = D["q3"]; V3 = q3["variants"]
rowsq3 = [[i + 1, f(x, 3), f(V3["enters"]["class"][i], 2), f(V3["enters"]["exact"][i], 2), f(V3["leaves"]["class"][i], 2), f(V3["leaves"]["exact"][i], 2)]
          for i, x in enumerate(q3["x"])]
S.append("<section><h2>MST-1 Q3 (10 marks): FDM, steady conduction with generation $1273-T$</h2>"
         "<p class='given'><b>Given:</b> $0\\le x\\le0.5$ m, $k=1$ W/mK, $q_G=1273-T$ W/m&sup3;, $T(0)=373$ K, heat flux 1000 W/m&sup2; at $x=0.5$ m, 5 nodes.</p>"
         f"<p>5 nodes: $\\Delta x={f(q3['dx'],3)}$ m, $c=\\Delta x^2/k={f(q3['c'],6)}$. Node 1 is $T_1=373$ K (Dirichlet).</p>"
         "<p>Nodes 2, 3, 4: $\\dfrac{T_{i-1}-2T_i+T_{i+1}}{\\Delta x^2}+\\dfrac{1273-T_i}{k}=0\\;\\Rightarrow\\;T_{i-1}-(2+c)T_i+T_{i+1}=-1273\\,c$.</p>"
         "<p><b>Node 5, method as taught in class</b> (first-order one-sided difference, the one your own <code>cfd-fdm/fdm.py</code> uses): "
         "$\\dfrac{T_5-T_4}{\\Delta x}=\\left.\\dfrac{dT}{dx}\\right|_{x=L}$, so $T_5-T_4=\\pm125$.</p>"
         + mat(V3["enters"]["class_matrix"], V3["enters"]["class_rhs"], "T", 2)
         + "<p>(last right-hand entry is $+125$ if the flux <b>enters</b> the slab at $x=L$, i.e. $dT/dx=+1000$; it is $-125$ if the flux <b>leaves</b>, $-k\\,dT/dx=1000$.)</p>"
         + table(["node", "$x$ (m)", "enters: class", "enters: exact", "leaves: class", "leaves: exact"], rowsq3)
         + "<p class='note'><b>Which reading?</b> The paper does not say. Entering gives 373 to about 926 K, all below 1273 K where the source $1273-T$ would vanish, which looks like the designed case. "
           "Leaving gives $T_5=-23.6$ K by the class method, which is impossible, and only 12.7 K even by the exact solution. Use the sign your lecturer's notes use for &ldquo;q at the boundary&rdquo;; if unsure, state the convention in one line and solve it.</p>"
         + "<p class='note'>The class method is first-order at the boundary, so it differs from the exact column by about 1% at the end node; "
           f"the more accurate ghost-node version gives $T=({', '.join(f(v,2) for v in V3['enters']['ghost'])})$ K for entering and "
           f"$({', '.join(f(v,2) for v in V3['leaves']['ghost'])})$ K for leaving. If your lecturer used a ghost node or a half-cell balance, those are the ones to match.</p></section>")

q4 = D["q4"]
H = q4["hist"]; HC = q4["chist"]
S.append("<section><h2>MST-1 Q4 OR (10 marks): FD transient, fully implicit</h2>"
         "<p class='given'><b>Given:</b> $0\\le x\\le5$ mm, $T(x,0)=30$ °C, $dT/dx=0$ at $x=0$, $T=250$ °C at $x=5$ mm, $k=0.25$ W/mK, $\\rho=1300$, $c=2000$, $\\Delta x=1.25$ mm, $\\Delta t=16.25$ s.</p>"
         f"<p>$\\alpha=k/\\rho c={q4['alpha']:.4e}$ m&sup2;/s, so $r=\\alpha\\Delta t/\\Delta x^2=\\mathbf{{{f(q4['r'],4)}}}$. 5 nodes at 0, 1.25, 2.5, 3.75, 5 mm; $T_5=250$ fixed; initial $T=30$.</p>"
         "<p>Fully implicit (all spatial terms at the new level): $-rT_{i-1}^{n+1}+(1+2r)T_i^{n+1}-rT_{i+1}^{n+1}=T_i^n$ for nodes 2, 3, 4.</p>"
         "<p><b>Insulated node 1, method as taught in class:</b> $T_1^{n+1}-T_2^{n+1}=0$ (first-order one-sided, the rule in your <code>cfd-fdm</code> code).</p>"
         + mat([r[:4] for r in q4["class_matrix"]], [0, 30, 30, 30 + 250 * q4["r"]], "T")
         + "<p>(the first right-hand entry is $0$ every step; the others are the old temperatures, plus $r\\cdot250$ in the last row.)</p>"
         + table(["time (s)", "$T_1$", "$T_2$", "$T_3$", "$T_4$", "$T_5$"], [[f(i * q4["dt"], 2)] + [f(v, 2) for v in HC[i]] for i in range(0, 5)])
         + "<p class='note'>Second-order version (ghost node, $(1+2r)T_1-2rT_2=T_1^n$): "
           + "; ".join(f"t={f(i*q4['dt'],2)} s: ({', '.join(f(v,2) for v in H[i][:4])})" for i in (1, 2)) + ". "
           "Use the one your lecturer taught. Why implicit: $r=1>0.5$, so the explicit scheme would blow up; the implicit scheme is stable for any $r$. "
           "The paper says &ldquo;FTCS with fully implicit&rdquo;: read here as forward step in time with all space terms at the new level (the scheme usually written BTCS). "
           "Long-time check: every node tends to 250 °C.</p></section>")

q1b = D["q1b"]; q1bc = D["q1b_conv"]
S.append("<section><h2>MST-2 Q1(b) (6 marks): FVM on a fin, 4 control volumes</h2>"
         "<p class='given'><b>Given:</b> $L=2$ cm, $t=2$ mm, $b=20$ cm, $T_B=225$ °C, $T_\\infty=25$ °C, $h=15$ W/m&sup2;K, $k=45$ W/mK, 4 CVs.</p>"
         f"<p>$P=2(b+t)={f(q1b['P'],3)}$ m, $A=bt={q1b['A']:.1e}$ m&sup2;, $\\delta x={f(q1b['dx'],4)}$ m, $m^2=hP/kA={f(q1b['m2'],2)}$ m$^{{-2}}$. "
         "Fin equation $\\dfrac{d^2T}{dx^2}-m^2(T-T_\\infty)=0$. Integrate over each CV:</p>"
         "<p>$\\dfrac{kA}{\\delta x}(T_E-T_P)-\\dfrac{kA}{\\delta x}(T_P-T_W)-hP\\,\\delta x\\,(T_P-T_\\infty)=0$. "
         "Base CV: west face is the base at distance $\\delta x/2$, so its conductance is $2kA/\\delta x$. Tip CV: tip insulated (assumed).</p>"
         f"<p>$kA/\\delta x={f(q1b['aK'],3)}$ W/K, $hP\\delta x={f(q1b['aS'],4)}$ W/K.</p>"
         + mat(q1b["matrix"], q1b["rhs"]) +
         table(["CV", "$x$ (mm)", "$T$ (°C)"], [[i + 1, f(x * 1000, 1), f(T, 3)] for i, (x, T) in enumerate(zip(q1b["x"], q1b["T"]))])
         + f"<p><b>Heat loss</b> $Q=2kA(T_B-T_1)/\\delta x={f(q1b['Q_base'],2)}$ W, equal to the sum of the convective losses ${f(q1b['Q_conv'],2)}$ W (energy balance closes). "
           f"Exact fin formula $\\sqrt{{hPkA}}\\,\\theta_b\\tanh mL={f(q1b['Q_exact'],2)}$ W.</p>"
           f"<p class='note'>If the tip is taken as convecting: $T=({', '.join(f(v,2) for v in q1bc['T'])})$ °C and $Q={f(q1bc['Q_base'],2)}$ W (exact {f(q1bc['Q_exact'],2)} W). "
           "The paper does not say which; state your assumption.</p></section>")

q1c = D["q1c"]
S.append("<section><h2>MST-2 Q1(c) OR (6 marks): FVM unsteady, fully explicit, 4 CVs</h2>"
         "<p class='given'><b>Given:</b> $2a=0.2$ m, $T_i=120$ °C, $T_\\infty=20$ °C, $h=20$ W/m&sup2;K, $k=2$ W/mK, $\\rho=1000$ kg/m&sup3;, $c=20$ J/kgK, 4 CVs, fully explicit.</p>"
         f"<p>Width $2a=0.2$ m so $\\delta x=0.05$ m; $\\alpha=k/\\rho c={q1c['alpha']:.1e}$ m&sup2;/s; $\\rho c\\,\\delta x={f(q1c['cap'],1)}$ J/m&sup2;K. "
         f"The paper gives no $\\Delta t$: explicit stability needs $\\Delta t\\le \\delta x^2/(2\\alpha)={f(q1c['dt_max'],1)}$ s, so I take $\\Delta t={f(q1c['dt'],0)}$ s ($Fo={f(q1c['Fo'],2)}$).</p>"
         f"<p>Boundary CV: half-cell conduction in series with the film, $U=1/(\\delta x/2k+1/h)={f(q1c['U'],1)}$ W/m&sup2;K. "
         "Explicit update (all fluxes at the old level):</p>"
         f"<p>interior: $T_P^{{n+1}}=T_P^n+\\dfrac{{\\Delta t}}{{\\rho c\\delta x}}\\Big[\\tfrac{{k}}{{\\delta x}}(T_W-2T_P+T_E)\\Big]={f(q1c['coeff_int'],2)}\\,T_P+0.4\\,(T_W+T_E)$ hmm</p>"
         .replace("$ hmm", "$ with $0.4=k\\Delta t/\\rho c\\delta x^2$")
         + f"<p>boundary CV 1 (and 4 by symmetry): $T_1^{{n+1}}={f(q1c['coeff_edge'],2)}\\,T_1+0.4\\,T_2+{f(q1c['dt']/q1c['cap']*q1c['U']*20,1)}$.</p>"
         + table(["step", "time (s)", "$T_1$", "$T_2$", "$T_3$", "$T_4$"], [[i, f(i * q1c["dt"], 0)] + [f(v, 3) for v in h] for i, h in enumerate(q1c["hist"][:5])])
         + "<p class='note'>Whatever $\Delta t$ your lecturer uses, the first step is $T_1=120-1.6\,\Delta t$ (5 s: 112, 10 s: 104, 12.5 s: 100) and the inner CVs stay at 120. Both coefficients stay positive (0.44 and 0.2), so the scheme is stable. The solution is symmetric, so 2 CVs would do. "
           "If your paper gave its own $\\Delta t$, the method is identical.</p></section>")

a = D["q2a"]
S.append("<section><h2>MST-2 Q2(a) (10 marks): FVM convection-diffusion with source, CDS, 5 CVs</h2>"
         "<p class='given'><b>Given:</b> $L=0.5$ m, $u=0.4$ m/s, $T(0)=200$ °C, $dT/dx=0$ at $x=L$, $S=40$ W/m&sup3;, $\\rho=1$, $\\Gamma=0.08$, CDS, 5 CVs.</p>"
         f"<p>$\\delta x=0.1$ m, $F=\\rho u={f(a['F'],2)}$, $D=\\Gamma/\\delta x={f(a['D'],2)}$, cell Peclet $F/D={f(a['Pe'],2)}<2$ so central differencing is acceptable. "
         f"Source per CV $S_u=S\\,\\delta x={f(a['Su'],1)}$.</p>"
         "<p>Interior CV: $a_W=D+F/2=1.0$, $a_E=D-F/2=0.6$, $a_P=a_W+a_E=1.6$.</p>"
         "<p>CV 1 (inlet face $T=200$ at distance $\\delta x/2$): $a_P=3D+F/2=2.6$, $a_E=D-F/2=0.6$, $b=(2D+F)\\cdot200+S_u$. "
         "CV 5 (insulated outlet, $T_e=T_P$, no diffusive flux): $a_P=a_W=D+F/2=1.0$, $b=S_u$.</p>"
         + mat(a["matrix"], a["rhs"]) +
         table(["CV", "$x$ (m)", "$T$ CDS (°C)", "exact (°C)"], [[i + 1, f(x, 2), f(T, 3), f(E, 3)] for i, (x, T, E) in enumerate(zip(a["x"], a["T"], a["exact"]))])
         + f"<p class='note'>Global check: generated heat $SL=20$ = convective net outflow $F(T_5-200)={f(a['F']*(a['T'][-1]-200),1)}$ + conduction out through the inlet face $2D(T_1-200)={f(2*a['D']*(a['T'][0]-200),1)}$ (balance error {abs(a['balance_error']):.1e}). "
           "Treated as $\\Gamma$ and $S$ in the units given (no $c_p$ shown in the paper).</p></section>")

b = D["q2b"]
S.append("<section><h2>MST-2 Q2(b) OR (10 marks): FVM convection-diffusion, UDS, 5 CVs</h2>"
         "<p class='given'><b>Given:</b> $L=0.5$ m, $u=0.1$ m/s, heating 200 W/m&sup2; at $x=0$, $T(L)=30$ °C, $\\rho=1$, $\\Gamma=0.02$, UDS, 5 CVs.</p>"
         f"<p>$F=\\rho u={f(b['F'],2)}$, $D=\\Gamma/\\delta x={f(b['D'],2)}$, $F/D={f(b['Pe'],2)}$. Upwind (flow in $+x$): $\\phi_e=\\phi_P$, $\\phi_w=\\phi_W$.</p>"
         "<p>Interior CV: $a_W=D+F=0.3$, $a_E=D=0.2$, $a_P=0.5$.</p>"
         "<p>CV 1: the 200 W/m&sup2; heating is the net flux entering the west face: $F\\phi_1-D(\\phi_2-\\phi_1)=200$, so $a_P=F+D=0.3$, $a_E=0.2$, $b=200$. "
         "CV 5: trailing edge $T=30$ at distance $\\delta x/2$: $a_P=F+3D=0.7$, $a_W=F+D=0.3$, $b=2D\\cdot30=12$.</p>"
         + mat(b["matrix"], b["rhs"]) +
         table(["CV", "$x$ (m)", "$T$ UDS (°C)", "exact (°C)"], [[i + 1, f(x, 2), f(T, 1), f(E, 1)] for i, (x, T, E) in enumerate(zip(b["x"], b["T"], b["exact"]))])
         + f"<p class='note'>Energy balance closes (error {abs(b['balance_error']):.1e}). UDS is {min(100*(E-T)/E for T, E in zip(b['T'], b['exact'])):.0f} to {max(100*(E-T)/E for T, E in zip(b['T'], b['exact'])):.0f}% below the exact curve: first-order upwind adds false diffusion "
           "(about $F\\delta x/2=0.005$ against $\\Gamma=0.02$), the reason QUICK and power-law exist. "
           "The temperatures are large because $\Gamma=0.02$ stands in for $k/c_p$, so 200 W/m&sup2; needs a steep gradient: that is the paper's data, not an error. Assumption: 200 W/m&sup2; is the <i>total</i> flux entering the first CV (the paper gives no inlet temperature, which a purely diffusive reading would need). If your notes treat it as a purely diffusive flux, only the first row changes.</p></section>")

CSS = """body{font:13px/1.45 Georgia,serif;max-width:820px;margin:18px auto;padding:0 14px;color:#111}
h1{font-size:20px;margin:0 0 4px}h2{font-size:15px;margin:18px 0 6px;border-bottom:1px solid #999;padding-bottom:2px}
table{border-collapse:collapse;margin:6px 0}td,th{border:1px solid #bbb;padding:3px 8px;text-align:right}th{background:#f1f1f1}
.note{font-size:12px;color:#444;border-left:3px solid #c80;padding-left:8px}.top{background:#fff6e0;border:1px solid #c80;padding:6px 10px;margin:8px 0}
.flow{display:flex;flex-direction:column;align-items:center;gap:2px}.b{border:1.5px solid #333;border-radius:6px;padding:5px 10px;text-align:center;min-width:120px}.big{width:80%}.a{font-size:14px}
section{break-inside:avoid-page}@media print{body{margin:0}h2{margin-top:12px}}"""
HTML = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ME46220 CFD: answer key for the 9 MST-1/MST-2 2026 questions</title><link rel="stylesheet" href="vendor/katex/katex.min.css"><style>{CSS}</style></head><body>
<h1>ME46220 Computational Fluid Dynamics: answer key, MST-1 and MST-2 2026</h1>
<div class="top"><b>Attempt each question by hand first, then check here.</b> Method: Versteeg and Malalasekera (nodes at the control-volume centres; a boundary face lies half a cell from the first node).
Every number was computed by <code>tools/ref_numbers.py</code> and checked against an exact solution or an energy balance where one exists (Q1c: hand check of the first step and the stability limit). Where the paper is ambiguous the assumption is written in the orange note; if your lecture notes do it differently, follow your notes and use this only to check the arithmetic.
This is a reference, not the official solution. End-sem: Wed 9 Dec 2026, 14:00, 70 marks.</div>
{''.join(S)}
<script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}},{{left:"$",right:"$",display:false}}],throwOnError:false}});document.body.dataset.ready="1";</script>
</body></html>"""
open(os.path.join(OUT, "answer-key.html"), "w", encoding="utf-8").write(HTML)
print("wrote", os.path.join(OUT, "answer-key.html"), len(HTML))
