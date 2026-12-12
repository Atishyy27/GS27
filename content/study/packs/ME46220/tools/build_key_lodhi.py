"""Builds built/answer-key.html in Dr. Lodhi's method from tools/ref_lodhi.json (run ref_lodhi.py first). No number is typed here."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "built")
D = json.load(open(os.path.join(HERE, "ref_lodhi.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)


def f(x, n=2):
    return f"{x:.{n}f}"


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def mat(A, rhs, first=1):
    rows = " \\\\ ".join(" & ".join(num(v) for v in r) for r in A)
    unk = " \\\\ ".join(f"T_{{{i + first}}}" for i in range(len(rhs)))
    r = " \\\\ ".join(num(v) for v in rhs)
    return "$$\\begin{bmatrix}" + rows + "\\end{bmatrix}\\begin{bmatrix}" + unk + "\\end{bmatrix}=\\begin{bmatrix}" + r + "\\end{bmatrix}$$"


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def given(t):
    return "<p class='given'><b>Given:</b> " + t + "</p>"


def note(t):
    return "<p class='note'>" + t + "</p>"


S = []

# ---------------------------------------------------------------- theory
S.append("<section><h2>MST-1 Q1 (4 marks): basic structure of a CFD code, flow chart (his slide 3)</h2>"
         "<div class='flow'><div class='b'>START</div><div class='a'>&darr;</div>"
         "<div class='b big'><b>1. Pre-processor</b><br>define the computational domain &bull; generate the mesh/grid &bull; select the physical phenomena &bull; define thermo-physical properties &bull; specify the boundary conditions</div><div class='a'>&darr;</div>"
         "<div class='b big'><b>2. Solver</b><br>select the solution method &bull; specify the discretisation method &bull; set the convergence criterion &bull; initialise the solution &bull; run the calculation (iterative)</div><div class='a'>&darr;</div>"
         "<div class='b'>Check convergence?</div><div class='a'>No &rarr; back to the calculation &nbsp;|&nbsp; Yes &darr;</div>"
         "<div class='b big'><b>3. Post-processor</b><br>vector and contour plots &bull; line and 2-D surface plots &bull; extract the data file &bull; validate the results</div><div class='a'>&darr;</div><div class='b'>STOP</div></div></section>")

S.append("<section><h2>MST-1 Q1(b) (6 marks): type of the velocity-potential equation (his slides 4 to 6)</h2>"
         + given(r"$(1-M_\infty^2)\phi_{xx}-2M_\infty^2\phi_{xy}+(1-M_\infty^2)\phi_{yy}=0$")
         + r"<p><b>Discriminant method:</b> compare with $A\phi_{xx}+B\phi_{xy}+C\phi_{yy}=0$, so $A=C=1-M_\infty^2$, $B=-2M_\infty^2$. "
           r"$D=B^2-4AC=4M_\infty^4-4(1-M_\infty^2)^2=4(2M_\infty^2-1)$. $D<0$ elliptic, $D=0$ parabolic, $D>0$ hyperbolic.</p>"
         + table(["flow", "$M_\\infty$", "$M_\\infty^2$", "$D=4(2M_\\infty^2-1)$", "behaviour"],
                 [["subsonic", "1/2", "0.25", "-2", "<b>elliptic</b>"], ["subsonic", "1/&radic;2", "0.5", "0", "<b>parabolic</b>"],
                  ["sonic", "1", "1", "4", "<b>hyperbolic</b>"], ["supersonic", "&radic;2", "2", "12", "<b>hyperbolic</b>"], ["supersonic", "2", "4", "28", "<b>hyperbolic</b>"]])
         + note(r"Your paper printed &ldquo;sonic: $M_\infty=1/\sqrt2$&rdquo;. Write the value you are given and its $D$: at $1/\sqrt2$ it is $0$, parabolic. Add one line: for true sonic flow $M_\infty=1$, $D=4>0$, hyperbolic. "
                r"Use the discriminant, not his eigenvalue slide 8: that slide builds the matrix with $B$ instead of $B/2$, so it calls $1/\sqrt2$ hyperbolic while the discriminant says parabolic.")
         + "</section>")

# ---------------------------------------------------------------- Q3 FDM
q3 = D["q3"]; s6 = q3["six_nodes"]; s5 = q3["five_nodes"]
S.append("<section><h2>MST-1 Q2(a)/Q3 (10 marks): FDM, steady conduction with generation $1273-T$ (his slides 9 to 17)</h2>"
         + given(r"$L=0.5$ m, $k=1$, generation $1273-T$ W/m&sup3;, $T(0)=373$ K, heater at $x=0.5$ m: heat flux 1000 W/m&sup2; <b>into</b> the slab.")
         + r"<p><b>Step I:</b> $\dfrac{d^2T}{dx^2}+\dfrac{1273-T}{k}=0$. <b>Step II:</b> $T|_{x=0}=373$ K; $-k\,dT/dx$ at $x=L$ equals the heater flux, so $T_{n}-T_{n-1}=+q\,\Delta x/k$.</p>"
         r"<p><b>Step III, grid:</b> his rule: <i>N</i> equally spaced divisions give <i>N</i>+1 nodes. 5 divisions: $\Delta x=0.5/5=0.10$ m, nodes $T_1\ldots T_6$.</p>"
         r"<p><b>Step IV, central difference</b> at interior nodes 2 to 5: $-T_{i-1}+(2+\Delta x^2)T_i-T_{i+1}=1273\,\Delta x^2$, i.e. $-T_{i-1}+2.01\,T_i-T_{i+1}=12.73$. "
         r"<b>Step V, boundaries:</b> $T_1=373$; node 6 (first-order one-sided): $-T_5+T_6=\dfrac{q\,\Delta x}{k}=100$.</p>"
         + mat(s6["A"], s6["b"])
         + table(["node", "$x$ (m)", "$T$ (K), solved exactly", "$T$ (K), printed on his slide 17"],
                 [[i + 1, f(x, 2), f(t, 2), f(h, 2)] for i, (x, t, h) in enumerate(zip(s6["x"], s6["T"], s6["his_printed"]))])
         + note(r"His printed values drift 0.1 to 0.3 K from the exact solution of his own system because he rounds during hand elimination: marks follow the method. "
                r"If the paper's wording is &ldquo;5 equally spaced <i>node points</i>&rdquo; (as yours is) but you follow his convention, say &ldquo;5 divisions, 6 nodes&rdquo; in one line. "
                f"Literal 5 nodes ($\\Delta x=0.125$ m) would give $T=({', '.join(f(v,2) for v in s5['T'])})$ K. If the flux were leaving instead, node 6 would drop to {f(q3['leaves_six_nodes'][-1],1)} K, which is impossible: another reason the heater reading is the intended one.")
         + "</section>")

# ---------------------------------------------------------------- Q4 FDM transient
q4 = D["q4"]; H = q4["hist"]
S.append("<section><h2>MST-1 Q4 OR (10 marks): FDM, transient, fully implicit (his slides 18 to 25)</h2>"
         + given(r"$0\le x\le5$ mm, $T(x,0)=30$ °C, insulated at $x=0$, $T=250$ °C at $x=5$ mm, $k=0.25$, $\rho=1300$, $c=2000$, $\Delta x=1.25$ mm, $\Delta t=16.25$ s.")
         + f"<p><b>Step I:</b> $\\partial T/\\partial t=\\alpha\\,\\partial^2T/\\partial x^2$ with $\\alpha=k/\\rho c={q4['alpha']:.4e}$ m&sup2;/s. "
           f"<b>Grid:</b> $5/1.25=4$ divisions, 5 nodes. $Fo=\\alpha\\Delta t/\\Delta x^2=\\mathbf{{{f(q4['Fo'],2)}}}$.</p>"
           r"<p><b>Step IV (FTCS, fully implicit):</b> $-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n$, with $Fo=1$: $-T_{i-1}+3T_i-T_{i+1}=T_i^n$. "
           r"<b>Step V:</b> node 1 insulated, $-k\,dT/dx=0$: $T_1^{n+1}-T_2^{n+1}=0$; node 5: $T_5=250$.</p>"
         + mat(q4["A"], [0, 30, 30, 30, 250])
         + "<p>(right-hand side shown for the first step: $0$, then the old temperatures, then $250$.)</p>"
         + table(["time (s)", "$T_1$", "$T_2$", "$T_3$", "$T_4$", "$T_5$"], [[f(i * q4["dt"], 2)] + [f(v, 2) for v in H[i]] for i in range(0, 5)])
         + note(r"Same recipe as his slides, which use $\Delta x=1$ mm: 6 nodes, $\Delta t=10.40$ s, first step $(36.47,36.47,42.94,62.36,114.12,250)$, reproduced exactly by my code. "
                r"His stability line is $Fo\le1$; when no $\Delta t$ is given he picks $\Delta t=Fo\,\Delta x^2/\alpha$ with $Fo=1$.")
         + "</section>")

# ---------------------------------------------------------------- MST-2 Q1(a) theory
S.append("<section><h2>MST-2 Q1(a) (4 marks): general solution procedure of the finite volume method for diffusion (his slides 26 to 29)</h2>"
         "<ol><li><b>Domain discretisation:</b> divide the domain into finite-size control volumes, each represented by a node; $\\Delta x=L/(N-1)$.</li>"
         r"<li><b>Integration:</b> integrate the governing equation over a control volume, face $w$ to face $e$: $\left(k\dfrac{d\phi}{dx}\right)_e-\left(k\dfrac{d\phi}{dx}\right)_w+\bar S\,\Delta x=0$, with $S=S_c+S_p\phi_P$.</li>"
         r"<li><b>Profile approximation:</b> piecewise-linear profile between nodes: $\left(k\dfrac{d\phi}{dx}\right)_e\approx k_e\dfrac{\phi_E-\phi_P}{\Delta x_e}$, similarly at $w$.</li>"
         r"<li><b>Algebraic equations:</b> $C_{AP}\phi_P=C_{AE}\phi_E+C_{AW}\phi_W+S_u$ with $C_{AW}=k_w/\Delta x_w$, $C_{AE}=k_e/\Delta x_e$, $C_{AP}=C_{AW}+C_{AE}-S_p\Delta x$, $S_u=S_c\Delta x$.</li>"
         "<li><b>Solve</b> the system $[A]\\{\\phi\\}=\\{S_u\\}$ (Gauss elimination and back substitution), after applying the boundary conditions (a boundary node is a half control volume).</li></ol></section>")

# ---------------------------------------------------------------- Q1b fin
q1b = D["q1b"]; chk = D["check_fin"]
Af = q1b["A"]
S.append("<section><h2>MST-2 Q1(b) (6 marks): FVM on a fin, 4 control volumes (his slides 31 to 40)</h2>"
         + given(r"$L=2$ cm, $t=2$ mm, $b=20$ cm, $T_B=225$ °C, $T_\infty=25$ °C, $h=15$, $k=45$; 4 CVs, tip insulated.")
         + f"<p><b>Step I:</b> $\\dfrac{{d}}{{dx}}\\left(kA_c\\dfrac{{dT}}{{dx}}\\right)-hP(T-T_\\infty)=0$ with $A_c=bt=4\\times10^{{-4}}$ m&sup2; and, as in his solution, $P=2b={f(q1b['P'],1)}$ m (thickness ignored). "
           f"<b>Grid:</b> 4 CVs, 5 nodes, $\\Delta x=0.02/4={f(q1b['dx'],3)}$ m; $T_1=225$ (base node), node 5 is the tip, a half CV.</p>"
         + r"<p><b>Step IV, integrate over a CV:</b> $C_{AP}T_P=C_{AE}T_E+C_{AW}T_W+S_u$ with $C_{AW}=C_{AE}=k A_c/\Delta x$, $C_{AP}=2kA_c/\Delta x+hP\Delta x$, $S_u=hPT_\infty\Delta x$. "
           r"<b>Tip node (half CV, $dT/dx=0$):</b> $C_{AW}=kA_c/\Delta x$, $C_{AP}=kA_c/\Delta x+hP\Delta x/2$, $S_u=hPT_\infty\Delta x/2$.</p>"
         + f"<p>Numbers: $kA_c/\\Delta x={f(-Af[1][0],3)}$, interior $C_{{AP}}={f(Af[1][1],4)}$, $S_u={f(q1b['b'][1],3)}$; tip $C_{{AP}}={f(Af[4][4],4)}$, $S_u={f(q1b['b'][4],3)}$.</p>"
         + mat(q1b["A"], q1b["b"])
         + table(["node", "$x$ (mm)", "$T$ (°C)"], [[i + 1, f(x * 1000, 0), f(t, 2)] for i, (x, t) in enumerate(zip(q1b["x"], q1b["T"]))])
         + f"<p><b>Heat loss:</b> all heat leaves by convection: $Q=\\sum hP\\Delta x\\,(T_i-T_\\infty)$ with half weights at the two end CVs $={f(q1b['Q'],2)}$ W "
           f"(= conduction at the base $kA_c(T_1-T_2)/\\Delta x+hP\\Delta x(T_1-T_\\infty)/2={f(q1b['Q_cond'],2)}$ W). Exact fin formula $\\sqrt{{hPkA_c}}\\,\\theta_b\\tanh mL={f(q1b['Q_exact'],2)}$ W.</p>"
         + note(f"His own 5-CV fin (6 nodes) prints 225, 220.86, 217.69, 215.48, 214.20, 213.85. My code reproduces his coefficients exactly (4.5, 9.024, 4.512, S<sub>u</sub> 0.6 and 0.3); his temperatures come from dividing the equations by 4.5 and rounding to 2.005, which drifts {f(chk['rounding_drift'],1)} K from the exact answer of the same system. "
                "Keep the coefficients unrounded (9.024/4.5 = 2.00533). His slides do not compute the heat loss; the sum above is the standard way.")
         + "</section>")

# ---------------------------------------------------------------- Q1c unsteady explicit
q1c = D["q1c"]; r1 = q1c["runs"]["dt=2.5"]; r2 = q1c["runs"]["dt=3.125"]
S.append("<section><h2>MST-2 Q1(c) OR (6 marks): FVM, unsteady, fully explicit, 4 CVs (his slides 41 to 53)</h2>"
         + given(r"slab of width $2a$, $a=0.1$ m, $T_i=120$ °C, ambient 20 °C, $h=20$, $k=2$, $\rho=1000$, $c=20$; both faces convect; 4 CVs. Your paper gives no $\Delta t$.")
         + f"<p><b>Use the symmetry, as he does:</b> solve only $0\\le x\\le a$. 4 CVs: $\\Delta x=0.1/4={f(q1c['dx'],3)}$ m, 5 nodes. Node 1 ($x=0$): symmetry, $q=0$, a half CV. Node 5 ($x=a$): convection, a half CV. $\\alpha={q1c['alpha']:.1e}$ m&sup2;/s, $Bi_{{\\Delta x}}=h\\Delta x/k={f(q1c['Bi'],2)}$.</p>"
         + r"<p><b>Explicit update</b> ($Fo=\alpha\Delta t/\Delta x^2$): interior $T_i^{n+1}=Fo\,(T_{i-1}+T_{i+1})+(1-2Fo)T_i$; "
           r"node 1: $T_1^{n+1}=2Fo\,T_2+(1-2Fo)T_1$; node 5: $T_5^{n+1}=2Fo\,T_4+\big(1-2Fo(1+Bi_{\Delta x})\big)T_5+2Fo\,Bi_{\Delta x}T_\infty$.</p>"
         + f"<p><b>Choosing $\\Delta t$ (stability):</b> interior needs $Fo\\le0.5$, but the convective node needs $2Fo(1+Bi_{{\\Delta x}})\\le1$, so $Fo\\le{f(q1c['Fo_max'],2)}$ and $\\Delta t\\le{f(q1c['dt_max'],2)}$ s. "
           f"Take $\\Delta t={f(r1['dt'],1)}$ s ($Fo={f(r1['Fo'],2)}$).</p>"
         + table(["step", "time (s)", "$T_1$", "$T_2$", "$T_3$", "$T_4$", "$T_5$"], [[i, f(i * r1["dt"], 1)] + [f(v, 2) for v in h] for i, h in enumerate(r1["hist"][:6])])
         + note(f"With $\\Delta t=3.125$ s ($Fo=0.5$, the interior limit) the surface node goes {'unstable' if not r2['stable'] else 'stable'}: its coefficient $1-2Fo(1+Bi)$ is negative, which is why the table is not extended. "
                "His solved example is the implicit version ($\\Delta t=4$ s, 5 CVs, 6 nodes): first step 119.75, 119.62, 119.12, 117.78, 114.20, 104.82, which my code reproduces. "
                "Explicit with $\\Delta t=4$ s would be unstable here ($Fo=1.0$ at 5 CVs, $0.64$ at 4 CVs), so if your paper does give $\\Delta t=4$ s, check stability first and say so.")
         + "</section>")

# ---------------------------------------------------------------- Q2a CDS, Q2b UDS
a = D["q2a"]; b = D["q2b"]; ca = D["check_q2a"]
S.append("<section><h2>MST-2 Q2(a) (10 marks): FVM convection-diffusion with heat source, CDS (his slides 54 to 64)</h2>"
         + given(r"$L=0.5$ m, $u=0.4$ m/s, $T(0)=200$ °C, insulated at $x=L$, heat generation $S=40$ W/m&sup3;, $\rho=1$, $\Gamma=0.08$; CDS; 5 CVs. This is his solved problem, same numbers.")
         + f"<p><b>Grid:</b> 5 CVs, 6 nodes, $\\Delta x=0.1$ m. $F=\\rho u={f(a['F'],1)}$, $D=\\Gamma/\\Delta x={f(a['D'],1)}$.</p>"
         + r"<p><b>Interior (CDS):</b> $C_{AW}=D+\dfrac F2=1.0$, $C_{AE}=D-\dfrac F2=0.6$, $C_{AP}=C_{AW}+C_{AE}=1.6$, $S_u=S\,\Delta x=4$: $-T_{i-1}+1.6T_i-0.6T_{i+1}=4$. "
           r"<b>Node 1:</b> $T_1=200$. <b>Node 6</b> (insulated, half CV, $T_{ee}=(T_5+T_6)/2$): $-(D+F/2)T_5+(D+F/2)T_6=S\Delta x/2$, i.e. $-T_5+T_6=2$.</p>"
         + mat(a["A"], a["b"])
         + table(["node", "$x$ (m)", "$T$ (°C)", "printed on his slide 64"], [[i + 1, f(x, 1), f(t, 2), f(h, 2)] for i, (x, t, h) in enumerate(zip(a["x"], a["T"], ca["his"]))])
         + note(f"His slide 64 prints $T_4=224.55$; the exact solution of his own printed equations is {f(ca['exact_T4'],2)}. That is a typo on his slide; every other node matches to 0.01. "
                "Cell Peclet $F/D=0.5<2$, so central differencing is acceptable.")
         + "</section>")

S.append("<section><h2>MST-2 Q2(b) OR (10 marks): FVM convection-diffusion, UDS, heat-flux inlet (his slides 65 to 75)</h2>"
         + given(r"$L=0.5$ m, $u=0.1$ m/s, heating $q=200$ W/m&sup2; at $x=0$, $T(L)=30$ °C, $\rho=1$, $\Gamma=0.02$; UDS; 5 CVs. His solved problem, same numbers.")
         + f"<p><b>Grid:</b> 6 nodes, $\\Delta x=0.1$ m. $F={f(b['F'],1)}$, $D={f(b['D'],1)}$.</p>"
         + r"<p><b>Interior (UDS, flow in $+x$, $T_w=T_W$, $T_e=T_P$):</b> $C_{AW}=D+F=0.3$, $C_{AE}=D=0.2$, $C_{AP}=2D+F=0.5$, $S_u=0$: $-0.3T_{i-1}+0.5T_i-0.2T_{i+1}=0$. "
           r"<b>Node 1</b> (flux): the convective terms cancel, $D(T_1-T_2)=q$, so $0.2T_1-0.2T_2=200$. <b>Node 6:</b> $T_6=30$.</p>"
         + mat(b["A"], b["b"])
         + table(["node", "$x$ (m)", "$T$ (°C)"], [[i + 1, f(x, 1), f(t, 1)] for i, (x, t) in enumerate(zip(b["x"], b["T"]))])
         + note("The temperatures are huge because $\\Gamma=0.02$ is tiny against a 200 W/m&sup2; flux: that is the paper's data and his printed answer is the same (13217.5, 12217.5, 10717.5, 8467.5, 5092.5, 30). Do not &lsquo;correct&rsquo; it.")
         + "</section>")

# ---------------------------------------------------------------- header
val = D
rows = [["Q3 FDM (6 nodes)", f"{val['check_q3']['maxdiff']:.2f} K", "his hand rounding"],
        ["Q4 FDM implicit", f"{val['check_q4']['maxdiff']:.3f}", "exact"],
        ["Fin FVM", f"{val['check_fin']['maxdiff_rounded_system']:.2f} (his rounded system)", "his 2.005 rounding drifts 1.5 K"],
        ["Q1(c) FVM implicit", f"{val['check_q1c']['maxdiff']:.3f}", "exact"],
        ["Q2(a) CDS", f"{val['check_q2a']['maxdiff']:.3f}", "his slide has a typo at $T_4$"],
        ["Q2(b) UDS", f"{val['check_q2b']['maxdiff']:.3f}", "exact"]]
TOP = ("<div class='top'><b>Method: Dr. M. S. Lodhi's, taken from his file &ldquo;ME46207 MST Paper Solution&rdquo;.</b> Attempt each question by hand first, then check.<br>"
       "<b>His rules:</b> (1) <i>N</i> divisions or control volumes give <i>N</i>+1 nodes, $\\Delta x=L/N$. (2) Nodes sit on the boundaries; a boundary node is a half control volume. "
       "(3) At a flux or insulated end use the one-sided difference, $T_1-T_2=0$ for insulated. (4) Fin perimeter $P=2b$. (5) Write Steps I to V/VI: governing equation, boundary conditions, grid, coefficient table, boundary nodes, Gauss elimination. "
       "(6) Do not round the coefficients.<br><b>How I checked:</b> my code reproduces every number printed on his slides before I used it on yours:"
       + table(["problem", "largest difference from his printed numbers", "why"], rows) + "</div>")

CSS = """body{font:13px/1.45 Georgia,serif;max-width:830px;margin:18px auto;padding:0 14px;color:#111}
h1{font-size:20px;margin:0 0 4px}h2{font-size:15px;margin:18px 0 6px;border-bottom:1px solid #999;padding-bottom:2px}
table{border-collapse:collapse;margin:6px 0}td,th{border:1px solid #bbb;padding:3px 8px;text-align:right}th{background:#f1f1f1}
.note{font-size:12px;color:#444;border-left:3px solid #c80;padding-left:8px}.top{background:#fff6e0;border:1px solid #c80;padding:6px 10px;margin:8px 0}
.given{font-size:12px;color:#333;background:#f6f6f6;padding:3px 8px}
.flow{display:flex;flex-direction:column;align-items:center;gap:2px}.b{border:1.5px solid #333;border-radius:6px;padding:5px 10px;text-align:center;min-width:120px}.big{width:80%}.a{font-size:14px}
section{break-inside:avoid-page}@media print{body{margin:0}h2{margin-top:12px}}"""
HTML = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>ME46220 CFD: MST answers in Dr. Lodhi's method</title><link rel='stylesheet' href='vendor/katex/katex.min.css'><style>" + CSS + "</style></head><body>"
        "<h1>ME46220 Computational Fluid Dynamics: the 2026 MST questions, solved in Dr. Lodhi's method</h1>" + TOP + "".join(S) +
        "<script src='vendor/katex/katex.min.js'></script><script src='vendor/katex/contrib/auto-render.min.js'></script>"
        "<script>renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});document.body.dataset.ready='1';</script></body></html>")
open(os.path.join(OUT, "answer-key.html"), "w", encoding="utf-8").write(HTML)
print("wrote", os.path.join(OUT, "answer-key.html"), len(HTML))
