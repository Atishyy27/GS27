"""Builds the CFD study site: built/site/index.html (one file, opens from file://), plus img/ and vendor/.
Content: recipe cards + lessons (written here), worked solutions (sections from build_pack.py), sir's April 2025 handwritten pages (images),
self-check practice problems whose answers come from tools/ref_assign.json (validated against sir's printed answers).
Run: python -I tools/build_site.py
"""
import json, os, shutil, runpy, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
PACK = HERE.parent
BUILT = PACK / "built"
PUBLIC = "public" in sys.argv                      # public build: no scans of sir's paper or solution
SITE = BUILT / ("site-public" if PUBLIC else "site")
SCRATCH = pathlib.Path(r"C:/Users/ATISHA~1/AppData/Local/Temp/claude/s/851228401473/scratchpad")
R = json.load(open(HERE / "ref_assign.json", encoding="utf-8"))
ns = runpy.run_path(str(HERE / "build_pack.py"))
SECS = ns["SECS"]


def sec_html(prefix):
    for t, h in SECS:
        if t.startswith(prefix): return h
    raise KeyError(prefix)


# ------------------------------------------------------------------ files: images, katex
if not PUBLIC:
    (SITE / "img" / "apr25").mkdir(parents=True, exist_ok=True)
    (SITE / "img" / "paper").mkdir(parents=True, exist_ok=True)
    for i in range(1, 41):
        shutil.copyfile(SCRATCH / "sol" / f"s{i:02d}.png", SITE / "img" / "apr25" / f"s{i:02d}.png")
    for name in ("a1_p1", "a1_p2", "a2_p1", "a2_p2", "a3_p1", "a3_p2", "a3_p3", "qp_p1", "qp_p2"):
        shutil.copyfile(SCRATCH / "asg" / f"{name}.png", SITE / "img" / "paper" / f"{name}.png")
    import fitz
    d = fitz.open(str(pathlib.Path(r"C:/Users/Atishay Jain/Downloads/ME46707_Question Paper.pdf")))
    for i, p in enumerate(d): p.get_pixmap(dpi=85).save(str(SITE / "img" / "paper" / f"apr25_q{i + 1}.png"))
if (SITE / "vendor").exists(): shutil.rmtree(SITE / "vendor")
shutil.copytree(BUILT / "vendor", SITE / "vendor")


def pages(a, b): return [f"img/apr25/s{i:02d}.png" for i in range(a, b + 1)]


def r(vals, n=3): return [round(float(v), n) for v in vals]


# ------------------------------------------------------------------ recipe cards and lessons (the teaching part)
GAUSS = r"""
<h3>Lesson A: Gauss elimination, the way sir writes it</h3>
<p>Why: every numerical in this paper ends in a small tridiagonal system. Sir wants it solved by Gauss elimination, rows shown. This is the one skill all five units share.</p>
<p><b>Rule:</b> go top to bottom. To kill the entry under a pivot, multiply the <i>lower</i> row by the pivot above it, add the <i>upper</i> row (times the size of the entry), and the entry disappears. Then back-substitute from the bottom.</p>
<p><b>Worked (sir's April Q3b, $T_1=100$, $T_5=500$ moved to the right):</b></p>
$$\begin{bmatrix}2&-1&0\\-1&2&-1\\0&-1&2\end{bmatrix}\begin{bmatrix}T_2\\T_3\\T_4\end{bmatrix}=\begin{bmatrix}350\\250\\750\end{bmatrix}$$
<ol>
<li>$R_2\to 2R_2+R_1$: $3T_3-2T_4=850$.</li>
<li>$R_3\to 3R_3+R_2$: $4T_4=3100$, so $T_4=775$.</li>
<li>Back: $3T_3=850+2(775)$, so $T_3=800$. Then $2T_2=350+800$, so $T_2=575$.</li>
</ol>
<p>The multipliers were the pivots 2 then 3. If the entry under the pivot is $-3$ (as in CDS), use $R\to p\,R_{lower}+3\,R_{upper}$.</p>
"""

PDE = r"""
<h3>Lesson B: Unit 1, type of a PDE</h3>
<p>Write the equation as $A\phi_{xx}+B\phi_{xy}+C\phi_{yy}=0$, then $D=B^2-4AC$. $D<0$ elliptic, $D=0$ parabolic, $D>0$ hyperbolic.</p>
<p><b>Why it matters:</b> elliptic means the boundaries shape the whole field (subsonic). Hyperbolic means disturbances travel one way, like waves (supersonic).</p>
<p><b>Worked:</b> Euler-Tricomi $\phi_{xx}+x\phi_{yy}=0$: $A=1,B=0,C=x$, so $D=-4x$. $x=1$: $-4$ elliptic. $x=0$: $0$ parabolic. $x=-1$: $4$ hyperbolic.</p>
<p><b>Velocity potential:</b> $A=C=1-M^2$, $B=-2M^2$, so $D=4(2M^2-1)$. Sir's answer shows the table of $M$, $D$, type, then one line of conclusion.</p>
"""

RECIPE_FDM = r"""
<h3>Recipe: steady finite difference (FDM)</h3>
<p><b>Spot it:</b> "finite difference", "central difference", generation $q_G$, "$2T_i=T_{i+1}+T_{i-1}+S_u$", Gauss elimination, nodes or $\Delta x$ given.</p>
<table><tr><th>Step (sir's layout)</th><th>What you write</th><th>Why</th></tr>
<tr><td>I</td><td>$k\,T''+q_G=0$</td><td>energy balance on a slab: conduction in minus out plus generation is zero</td></tr>
<tr><td>II</td><td>$T(0)=\ldots$; other end fixed $T$, or flux, or insulated</td><td>a second-order equation needs two conditions</td></tr>
<tr><td>III</td><td>$N$ nodes, $\Delta x=L/(N-1)$; interior: $-T_{i-1}+2T_i-T_{i+1}=q_G\Delta x^2/k=S_u$</td><td>replace $T''$ by $(T_{i-1}-2T_i+T_{i+1})/\Delta x^2$ (Taylor series)</td></tr>
<tr><td>IV</td><td>fixed end: $T_1=$ value. Heater into the slab at the right end: $T_N-T_{N-1}=q\Delta x/k$. Insulated: $T_N=T_{N-1}$</td><td>one-sided difference at the boundary: sir's rule</td></tr>
<tr><td>V</td><td>matrix, Gauss elimination, final table</td><td>marks are for the rows shown</td></tr></table>
<p><b>Source depends on $T$</b> (for example $1000-5T$): move the $T$ part left, so the diagonal becomes $2+5\Delta x^2/k$ and $S_u=1000\Delta x^2/k$.</p>
<p><b>Self-checks:</b> the end nodes equal the boundary values; with a heat source the profile bulges like a parabola; a symmetric problem gives a symmetric answer.</p>
"""

RECIPE_CD = r"""
<h3>Recipe: convection-diffusion (Unit 4)</h3>
<p><b>Spot it:</b> $\rho$, $u$ and $\Gamma$ (or "viscosity $\tau$") given, $\dfrac{d}{dx}(\rho u\phi)=\dfrac{d}{dx}\left(\Gamma\dfrac{d\phi}{dx}\right)$, "central" or "upwind".</p>
<ol>
<li><b>Step I:</b> write the GDE above. <b>Step II:</b> $\phi$ at both ends (or a flux at the inlet).</li>
<li><b>Step III:</b> $\Delta x=L/(N-1)$; $F=\rho u$; $D=\Gamma/\Delta x$; $Pe=F/D$. <i>Why:</i> $F$ is how hard the flow carries $\phi$, $D$ is how hard diffusion spreads it; $Pe$ compares them.</li>
<li><b>Coefficient table:</b> <b>CDS</b> (face value = average of the two nodes): $C_{AW}=D+F/2$, $C_{AE}=D-F/2$. <b>UDS</b> (face value = upstream node, flow in $+x$): $C_{AW}=D+F$, $C_{AE}=D$. Both: $C_{AP}=C_{AW}+C_{AE}$, $S_u=0$ (or $S\Delta x$ with a source).</li>
<li><b>Interior nodes:</b> $-C_{AW}\phi_{i-1}+C_{AP}\phi_i-C_{AE}\phi_{i+1}=S_u$. <b>Step IV:</b> end nodes are just the boundary values.</li>
<li><b>Step V:</b> Gauss elimination (the sub-diagonal is $-C_{AW}$, so use the pivot rule from lesson A).</li>
</ol>
<p><b>Self-checks:</b> CDS needs $Pe<2$ to stay bounded; UDS is always bounded but smears the profile. With $F=D$ (Pe = 1) the table is $C_{AW}=1.5D$, $C_{AE}=0.5D$ for CDS.</p>
"""

RECIPE_SIMPLE = r"""
<h3>Recipe: SIMPLE on a 1-D duct (Unit 5)</h3>
<p><b>Spot it:</b> $u_1$ given at the inlet, $P$ given at the outlet node, $d_2,d_3,\ldots$ given, "guessed velocity $u^*$", "corrected pressure at nodes A, B".</p>
<p><b>Why this exists:</b> the momentum equation needs a pressure, and pressure is not given; so guess it, solve for velocity, see that mass is not conserved, and correct the pressure until it is.</p>
<table><tr><th>SIMPLE step</th><th>What you write</th></tr>
<tr><td>I guess</td><td>$P^*=0$ at the unknown nodes (sir's choice)</td></tr>
<tr><td>II velocity from the guess</td><td>$u_i^*=\hat u_i+d_i\,[P^*_{I-1}-P^*_I]$, where $\hat u_i$ is the number the question calls the guessed velocity; the outlet node has the given $P$. <i>This is where the outlet pressure enters.</i></td></tr>
<tr><td>III pressure correction</td><td>$C_{AW}=d_w$, $C_{AE}=d_e$, $C_{AP}=C_{AW}+C_{AE}$, $S_u=u_w^*-u_e^*$; first node has $d_1=0$; $P'$ at the outlet is 0. Write the 2x2 or 3x3 system and do Gauss elimination.</td></tr>
<tr><td>IV update</td><td>$P=P^*+P'$; $u_i=u_i^*+d_i\,[P'_{I-1}-P'_I]$</td></tr>
<tr><td>V check</td><td>$b=u_w-u_e=0$ at every node: all velocities equal $u_1$ (constant area)</td></tr></table>
<p><b>Shortcut check:</b> the final answer does not depend on the guess. In sir's example $15=5+2.5(P_A-P_B)$ and $15=5+7.5(P_B-10)$ give $P_B=11.33$, $P_A=15.33$. Tapering duct: replace $d$ by $A\,d$ and $u$ by $A\,u$ in the equations (mass flow $A u$ is what stays constant).</p>
"""

RECIPE_FVM = r"""
<h3>Recipe: steady finite volume (FVM)</h3>
<p><b>Spot it:</b> "finite volume", $[C_{AP}]T_P=[C_{AE}]T_E+[C_{AW}]T_W+S_u$, control volumes.</p>
<ol>
<li><b>Step I:</b> $\dfrac{d}{dx}\left(kA\dfrac{dT}{dx}\right)+A\,q_G=0$. <b>Step II:</b> end conditions.</li>
<li><b>Step III:</b> $N$ nodes on the boundaries, $\Delta x=L/(N-1)$. Integrate over one control volume from face $w$ to face $e$. <i>Why:</i> the heat leaving through $e$ minus entering through $w$ equals the heat generated inside. Interior: $C_{AW}=C_{AE}=k/\Delta x$, $C_{AP}=C_{AW}+C_{AE}$, $S_u=q_G\Delta x$.</li>
<li><b>Step IV, boundary nodes:</b> fixed temperature: $T_1=$ value. Convective face (half control volume): $(k/\Delta x+h)T_1-(k/\Delta x)T_2=hT_\infty+q_G\Delta x/2$.</li>
<li><b>Step V:</b> matrix and Gauss elimination.</li>
</ol>
<p><b>Self-check:</b> with fixed ends and uniform source, FVM gives the same matrix as FDM: sir's April Q3b is just Q2b with other numbers.</p>
"""

RECIPE_TRANS = r"""
<h3>Recipe: transient problems</h3>
<p><b>Spot it:</b> $\partial T/\partial t$, initial condition, "fully explicit" or "fully implicit", $\Delta t$.</p>
<ol>
<li>$\alpha=k/\rho c$, $Fo=\alpha\Delta t/\Delta x^2$. Sir gives $\Delta x$ and $\Delta t$; April: $\alpha=10^{-6}$, $Fo=0.5$.</li>
<li><b>Fully implicit</b> (new time level on the left, any $\Delta t$ is stable): $-Fo\,T_{i-1}+(1+2Fo)T_i-Fo\,T_{i+1}=T_i^0$. With $Fo=0.5$: $-T_{i-1}+4T_i-T_{i+1}=2T_i^0$. Needs a matrix and Gauss elimination at every time step.</li>
<li><b>Fully explicit</b> (everything on the right is old): $T_i^{n+1}=Fo\,T_{i-1}+(1-2Fo)T_i+Fo\,T_{i+1}$. No matrix, but stable only if $Fo\le0.5$. <i>Say the stability check in one line.</i></li>
<li>Boundary: fixed end $T=$ value; insulated end $T_N=T_{N-1}$ (sir's one-sided rule).</li>
<li>FVM version: $C_{AP}^0=\rho c\Delta x/\Delta t$, $C_{AP}=C_{AW}+C_{AE}+C_{AP}^0$, $S_u=C_{AP}^0T_P^0$. Note: sir's April 2025 solution uses the full $C_{AP}^0$ at the insulated end node; his 2026 slides use half.</li>
<li><b>Crank-Nicolson ($\theta=0.5$), in sir's decks (FDM slides 72 to 76, FVM slides 31 to 36):</b> half implicit, half explicit: $-\tfrac{Fo}{2}T_{i-1}^{n+1}+(1+Fo)T_i^{n+1}-\tfrac{Fo}{2}T_{i+1}^{n+1}=\tfrac{Fo}{2}T_{i-1}^{n}+(1-Fo)T_i^{n}+\tfrac{Fo}{2}T_{i+1}^{n}$. Always stable. General $\theta$: 0 explicit, 1 implicit, 0.5 Crank-Nicolson. Insulated end: $\theta(T_1^{n+1}-T_2^{n+1})+(1-\theta)(T_1^n-T_2^n)=0$. It was not asked in April 2025; I have no printed answer for it, so only the set-up is checked below.</li>
</ol>
"""

# ------------------------------------------------------------------ practice problems
q = R


def prob(pid, title, stmt, inputs, sir=None, pack=None, hint=None):
    return {"id": pid, "title": title, "stmt": stmt, "inputs": inputs, "sir": sir or [], "pack": pack, "hint": hint}


def inp(label, ans, tol): return {"label": label, "ans": float(ans), "tol": tol}


gauss_T = [100.0, 416.6667, 483.3333, 300.0]
P = {}
P["gauss"] = prob("gauss", "T1. Gauss drill",
                  r"Solve $-T_{i-1}+2T_i-T_{i+1}=250$ for $i=2,3$, with $T_1=100$ and $T_4=300$, by hand in sir's style (rows shown). Enter $T_2$ and $T_3$.",
                  [inp("T2", 416.6667, 0.05), inp("T3", 483.3333, 0.05)], hint=r"Right-hand sides: $250+100=350$ and $250+300=550$.")
P["pde"] = prob("pde", "T2. Unit 1: A1 Q1",
                r"$(1-M^2)\phi_{xx}-2M^2\phi_{xy}+(1-M^2)\phi_{yy}=0$. Find $D=B^2-4AC$ for $M=1/\sqrt2$, $M=1$, $M=2$. Then say the type for each (elliptic, parabolic or hyperbolic) on paper.",
                [inp("D at M=1/√2", 0, 0.001), inp("D at M=1", 4, 0.001), inp("D at M=2", 28, 0.001)],
                sir=pages(3, 3), pack="Unit 1 numerical", hint=r"$D=4(2M^2-1)$.")
P["euler"] = prob("euler", "T3. April Q1(b): Euler-Tricomi",
                  r"$\phi_{xx}+x\,\phi_{yy}=0$, $-1<x<1$. Find $D$ at $x=1$, $x=0$, $x=-1$ and name the type.",
                  [inp("D at x=1", -4, 0.001), inp("D at x=0", 0, 0.001), inp("D at x=-1", 4, 0.001)], sir=pages(2, 2))
v = q["v_q2b"]["mine"]
P["q2b"] = prob("q2b", "April Q2(b): steady FDM, uniform source",
                r"$k\,d^2T/dx^2+\dot q_G=0$, $0\le x\le2$ cm, $\dot q_G=1000$ W/m&sup3;, $T(0)=100$ °C, $T(2\text{ cm})=200$ °C, $k=0.5$, $\Delta x=0.5$ cm. Form $2T_i=T_{i+1}+T_{i-1}+S_u(i)$. Find the temperatures by Gauss elimination.",
                [inp("T2", v[1], 0.01), inp("T3", v[2], 0.01), inp("T4", v[3], 0.01)], sir=pages(5, 7),
                hint=r"$S_u=\dot q_G\Delta x^2/k=1000(0.005)^2/0.5=0.05$.")
c0 = q["a1q2"]; c1 = q["a1q2_case1"]
P["a1q2"] = prob("a1q2", "A1 Q2: steady FDM, case 1 (uniform 1000 W/m&sup3;)",
                 r"Slab $L=20$ cm, $k=1$, $T(0)=300$ °C, heater flux 1000 W/m&sup2; <b>into</b> the slab at $x=20$ cm, generation $1000$ W/m&sup3; (uniform), 5 equally spaced nodes. Find $T_2\ldots T_5$ and the flux at $x=0$ (first-order $-k(T_2-T_1)/\Delta x$).",
                 [inp("T2", c1["T"][1], 0.05), inp("T3", c1["T"][2], 0.05), inp("T4", c1["T"][3], 0.05), inp("T5", c1["T"][4], 0.05), inp("flux at x=0", c1["flux0_num"], 0.5)],
                 pack="Unit 2: A1 Q2", hint=r"Heater end: $T_5-T_4=q\Delta x/k=50$. $S_u=1000(0.05)^2/1=2.5$.")
P["a1q2b"] = prob("a1q2b", "A1 Q2: steady FDM, case 2 (generation 1000 - 5T)",
                  r"Same slab, but generation is $1000-5T$ W/m&sup3;. Interior: $-T_{i-1}+2.0125\,T_i-T_{i+1}=2.5$. Find $T_2\ldots T_5$ and the flux at $x=0$.",
                  [inp("T2", c0["T"][1], 0.05), inp("T3", c0["T"][2], 0.05), inp("T4", c0["T"][3], 0.05), inp("T5", c0["T"][4], 0.05), inp("flux at x=0", c0["flux0_num"], 0.5)],
                  pack="Unit 2: A1 Q2")
v = q["v_q4b"]["mine"]; w = q["v_q4c"]["mine"]
P["q4b"] = prob("q4b", "April Q4(b): CDS",
                r"$\dfrac{d}{dx}(\rho u\phi)=\dfrac{d}{dx}\left(\tau\dfrac{d\phi}{dx}\right)$, $0\le x\le2$ m, $\phi(0)=1$, $\phi(2)=0$, $\rho=1$, $u=2$, $\tau=0.8$, $\Delta x=0.4$ m, central differencing. Find $\phi_2\ldots\phi_5$.",
                [inp("φ2", v[1], 0.003), inp("φ3", v[2], 0.003), inp("φ4", v[3], 0.003), inp("φ5", v[4], 0.003)], sir=pages(23, 26),
                hint=r"$F=2$, $D=0.8/0.4=2$, $Pe=1$. $C_{AW}=3$, $C_{AE}=1$, $C_{AP}=4$.")
P["q4c"] = prob("q4c", "April Q4(c): UDS",
                r"The same problem with the upwind scheme. Find $\phi_2\ldots\phi_5$.",
                [inp("φ2", w[1], 0.003), inp("φ3", w[2], 0.003), inp("φ4", w[3], 0.003), inp("φ5", w[4], 0.003)], sir=pages(27, 30),
                hint=r"$C_{AW}=D+F=4$, $C_{AE}=D=2$, $C_{AP}=6$.")
a = q["a3q1"]; b = q["a3q2"]
P["a3q1"] = prob("a3q1", "A3 Q1: CDS with a heat source",
                 r"$L=0.6$ m, $u=0.4$, $\rho=1.1$, $\Gamma=0.08$, $T(0)=200$ °C, $dT/dx=0$ at $x=L$, generation 40 W/m&sup3;, CDS, 4 CVs (5 nodes). Find $T_2\ldots T_5$.",
                 [inp("T2", a["T"][1], 0.05), inp("T3", a["T"][2], 0.05), inp("T4", a["T"][3], 0.05), inp("T5", a["T"][4], 0.05)], pack="Unit 4: A3 Q1",
                 hint=r"$\Delta x=0.15$, $F=0.44$, $D=0.5333$. Last node: $-T_4+T_5=\dot q_G\Delta x/(2(D+F/2))$.")
P["a3q2"] = prob("a3q2", "A3 Q2: UDS with a heated inlet",
                 r"$L=0.5$ m, $u=0.1$, $\rho=1$, $\Gamma=0.02$, heat flux 200 W/m&sup2; at $x=0$, $T(L)=30$ °C, UDS, 4 CVs (5 nodes). Find $T_1\ldots T_4$.",
                 [inp("T1", b["T"][0], 1), inp("T2", b["T"][1], 1), inp("T3", b["T"][2], 1), inp("T4", b["T"][3], 1)], pack="Unit 4: A3 Q2",
                 hint=r"Node 1: $D(T_1-T_2)=q$ (the convective terms cancel). $D=0.16$, $F=0.1$.")
s4 = q["a3q4"]; s5 = q["a3q5"]; s6 = q["a3q6"]
P["q5b"] = prob("q5b", "April Q5(b) = A3 Q4: SIMPLE, 3 nodes",
                r"Constant-area duct, $u_1=15$ m/s, $P_C=10$ Pa, $d_2=2.5$, $d_3=7.5$, guessed velocities $\hat u_2=\hat u_3=5$ m/s, guess $P^*=0$ at A and B. Find $u_3^*$, then $P'_A$, $P'_B$, then $P_A$, $P_B$ and the corrected $u_2$.",
                [inp("u3*", s4["ustar"][2], 0.01), inp("P'_A", s4["Pprime"][0], 0.01), inp("P'_B", s4["Pprime"][1], 0.01), inp("P_A", s4["P"][0], 0.01), inp("P_B", s4["P"][1], 0.01), inp("u2", s4["u"][1], 0.01)],
                sir=pages(32, 35), pack="Unit 5: A3 Q4", hint=r"$u_3^*=5+7.5(0-10)$. $S_u$: $15-5=10$ and $5-u_3^*$.")
P["q5c"] = prob("q5c", "April Q5(c) = A3 Q5: SIMPLE, 4 nodes",
                r"Constant-area duct, $u_1=10$ m/s, $P_D=0$, guessed $\hat u_2=8$, $\hat u_3=11$, $\hat u_4=7$ m/s, $d=1.0$ at every face (sir's value, the question does not print it), $P^*=0$. Find $P_A$, $P_B$, $P_C$ and $u_2$.",
                [inp("P_A", s5["P"][0], 0.01), inp("P_B", s5["P"][1], 0.01), inp("P_C", s5["P"][2], 0.01), inp("u2", s5["u"][1], 0.01)],
                sir=pages(36, 40), pack="Unit 5: A3 Q5", hint=r"$S_u$: $10-8=2$, $8-11=-3$, $11-7=4$.")
P["a3q6"] = prob("a3q6", "A3 Q6: SIMPLE, tapering duct",
                 r"$A_1=0.1$, $A_2=0.08$, $A_3=0.06$ m&sup2;, $u_1=5$ m/s, $P_C=50$ Pa, $d_2=1.5$, $d_3=2.0$, $\hat u_2=6$, $\hat u_3=7$ m/s, $P^*=0$. Find $u_3^*$, $P_A$, $P_B$ and the corrected $u_2$, $u_3$.",
                 [inp("u3*", s6["ustar"][2], 0.01), inp("P_A", s6["P"][0], 0.01), inp("P_B", s6["P"][1], 0.01), inp("u2", s6["u"][1], 0.01), inp("u3", s6["u"][2], 0.01)],
                 pack="Unit 5: A3 Q6", hint=r"Equations carry $A$: $A_2d_2(P'_A-P'_B)=A_1u_1-A_2u_2^*$.")
P["q3b"] = prob("q3b", "April Q3(b): steady FVM, uniform source",
                r"Rod, $0\le x\le1$ m, $\dot q_G=20\times10^3$ W/m&sup3;, $T(0)=100$ °C, $T(1)=500$ °C, $k=5$, $A=0.01$, $\Delta x=0.25$ m. Find $T_2\ldots T_4$ (FVM, $C_{AW}=C_{AE}=k/\Delta x$).",
                [inp("T2", 575, 0.05), inp("T3", 800, 0.05), inp("T4", 775, 0.05)], sir=pages(13, 15),
                hint=r"$C_{AW}=C_{AE}=20$, $C_{AP}=40$, $S_u=20000(0.25)=5000$; divide by 20: $-T_{i-1}+2T_i-T_{i+1}=250$.")
a21 = q["a2q1"]
P["a2q1"] = prob("a2q1", "A2 Q1: steady FVM, convection on both faces",
                 r"Slab width $2a=0.2$ m, generation $20000$ W/m&sup3;, both faces to 20 °C with $h=20$, $k=2$, 4 CVs (5 nodes, $\Delta x=0.05$, end nodes are half CVs). Find the face temperature $T_1$, then $T_2$ and the centre $T_3$.",
                 [inp("T1 (face)", a21["T"][0], 0.05), inp("T2", a21["T"][1], 0.05), inp("T3 (centre)", a21["T"][2], 0.05)], pack="Unit 3: A2 Q1",
                 hint=r"End node: $(k/\Delta x+h)T_1-(k/\Delta x)T_2=hT_\infty+q\Delta x/2$, i.e. $60T_1-40T_2=900$.")
v = q["v_q2c"]["mine"]; vv = q["v_q3c"]["mine"]
P["q2c"] = prob("q2c", "April Q2(c): transient FDM, fully implicit, one step",
                r"$0\le x\le2$ cm, $T(x,0)=200$ °C, $T(0)=0$ °C, insulated at $x=2$ cm, $k=10$, $\rho c=10\times10^6$, $\Delta x=0.004$ m, $\Delta t=8$ s. Find $T_2\ldots T_6$ after the first step ($Fo=0.5$).",
                [inp("T2", v[1], 0.05), inp("T3", v[2], 0.05), inp("T4", v[3], 0.05), inp("T5", v[4], 0.05), inp("T6", v[5], 0.05)], sir=pages(8, 11),
                hint=r"$-T_{i-1}+4T_i-T_{i+1}=2(200)=400$; last row $-T_5+T_6=0$.")
P["q3c"] = prob("q3c", "April Q3(c): transient FVM, fully implicit, one step",
                r"The same plate by finite volume. Sir's April solution uses the full capacity term at the insulated end: row $-T_5+3T_6=2T_6^0$. Find $T_2\ldots T_6$.",
                [inp("T2", vv[1], 0.05), inp("T3", vv[2], 0.05), inp("T4", vv[3], 0.05), inp("T5", vv[4], 0.05), inp("T6", vv[5], 0.05)], sir=pages(16, 20))
e = q["a1q3_explicit"]["hist"]; im = q["a1q3_implicit"]["hist"]
P["a1q3e"] = prob("a1q3e", "A1 Q3: explicit, 4 steps",
                  r"Slab thickness 10 mm ($-5\le x\le5$ mm), $T_0=30$ °C, faces at 250 °C, $\alpha=9.6154\times10^{-8}$, 5 nodes ($\Delta x=2.5$ mm), $\Delta t=32.5$ s so $Fo=0.5$. Fully explicit. Find $T_2$ and $T_3$ at steps 1 and 4.",
                  [inp("T2 step 1", e[1][1], 0.01), inp("T3 step 1", e[1][2], 0.01), inp("T2 step 4", e[4][1], 0.01), inp("T3 step 4", e[4][2], 0.01)], pack="Unit 2: A1 Q3",
                  hint=r"$Fo=0.5$: each new value is the average of its two old neighbours.")
P["a1q3i"] = prob("a1q3i", "A1 Q3: implicit, step 1",
                  r"The same slab, fully implicit, $Fo=0.5$. Solve step 1: $-T_{i-1}+4T_i-T_{i+1}=2T_i^0$ for nodes 2 to 4 (by symmetry $T_4=T_2$). Find $T_2$ and $T_3$.",
                  [inp("T2 step 1", im[1][1], 0.01), inp("T3 step 1", im[1][2], 0.01)], pack="Unit 2: A1 Q3")

P["cn"] = prob("cn", "Crank-Nicolson set-up (sir's deck slide 75; not asked in April 2025)",
                r"April Q2(c) data ($k=10$, $\rho c=10\times10^6$, $\Delta x=0.004$ m, $\Delta t=8$ s, so $Fo=0.5$), $\theta=0.5$. For an interior node write $-a\,T_{i-1}+b\,T_i-a\,T_{i+1}=c$. Enter $a$, $b$ and $c$, where $c$ is the right-hand side when every old temperature is 200.",
                [inp("a", 0.25, 1e-6), inp("b", 1.5, 1e-6), inp("c", 200, 1e-6)], hint=r"$a=Fo/2$, $b=1+Fo$, $c=\tfrac{Fo}{2}T+(1-Fo)T+\tfrac{Fo}{2}T$.")

fin = q["a2q2"]
P["a2q2"] = prob("a2q2", "A2 Q2 = MST-2 Q1(b): fin, 4 control volumes",
                 r"Rectangular fin: length 2 cm, thickness 2 mm, breadth 20 cm, base 225 °C, ambient 25 °C, $h=15$, $k=45$, tip insulated, 4 equally spaced CVs (5 nodes, $\Delta x=0.005$ m). Use $P=2b=0.4$ m (sir's choice) and $A_c=bt$. Find $T_2\ldots T_5$ and the heat loss $Q=\sum hP\,\Delta x\,(T_i-T_\infty)$ with half weights at the two end nodes.",
                 [inp("T2", fin["T"][1], 0.05), inp("T3", fin["T"][2], 0.05), inp("T4", fin["T"][3], 0.05), inp("T5", fin["T"][4], 0.05), inp("Q (W)", fin["Q"], 0.1)],
                 pack="Unit 3: A2 Q2", hint=r"$kA_c/\Delta x=3.6$, $hP\Delta x=0.03$: interior $C_{AP}=2(3.6)+0.03=7.23$, $S_u=hPT_\infty\Delta x=0.75$; tip node (half CV) $C_{AP}=3.6+0.015$, $S_u=0.375$. The assignment prints cos where a fin needs cosh.")
a2e = q["a2q3_explicit"]["hist"]; a2i = q["a2q3_implicit"]["hist"]
P["a2q3e"] = prob("a2q3e", "A2 Q3: unsteady FVM, fully explicit",
                  r"Slab of width $2a$, $a=0.1$ m, initially 120 °C, both faces to 20 °C with $h=20$, $k=2$, $\rho=1000$, $c=20$. Use the half slab ($0\le x\le a$, 4 CVs, $\Delta x=0.025$, node 1 at the centre, node 5 at the face) and $\Delta t=2.5$ s ($Fo=0.4$, $Bi_{\Delta x}=0.25$). Explicit: node 5 is $T_5+2Fo[(T_4-T_5)+Bi(T_\infty-T_5)]$. Find $T_5$ after step 1, then $T_4$ and $T_5$ after step 2.",
                  [inp("T5 step 1", a2e[1][4], 0.01), inp("T4 step 2", a2e[2][3], 0.01), inp("T5 step 2", a2e[2][4], 0.01)], pack="Unit 3: A2 Q3",
                  hint=r"Step 1: $T_5=120+0.8[(0)+0.25(20-120)]=120-20=100$. Interior nodes stay 120 while their neighbours are 120.")
P["a2q3i"] = prob("a2q3i", "A2 Q3: unsteady FVM, fully implicit, step 1",
                  r"The same problem fully implicit ($C^0=\rho c\Delta x/\Delta t=200$, half capacity at the end nodes). Rows: node 1 $(C^0/2+k/\Delta x)T_1-(k/\Delta x)T_2=(C^0/2)T_1^0$; node 5 $(C^0/2+k/\Delta x+h)T_5-(k/\Delta x)T_4=(C^0/2)T_5^0+hT_\infty$. Find $T_1$, $T_4$ and $T_5$ after step 1.",
                  [inp("T1", a2i[1][0], 0.01), inp("T4", a2i[1][3], 0.01), inp("T5", a2i[1][4], 0.01)], pack="Unit 3: A2 Q3",
                  hint=r"$k/\Delta x=80$. Node 1: $180T_1-80T_2=100(120)$. Interior: $-80T_{i-1}+360T_i-80T_{i+1}=200(120)$. Node 5: $(100+80+20)T_5-80T_4=100(120)+20(20)$, i.e. $200T_5-80T_4=12400$.")
P["quick"] = prob("quick", "A3 Q3: QUICK, set-up only (optional; not in sir's notes or the April paper)",
                  r"Energy equation times $c_p$: $F=\rho u c_p=1\times0.05\times1000=50$, $D=k/\Delta x=0.025/0.05=0.5$. For an interior node away from the inlet (flow in $+x$) use $a_W=D+\tfrac68F+\tfrac18F$, $a_{WW}=-\tfrac18F$, $a_E=D-\tfrac38F$, $a_P=a_W+a_E+a_{WW}$. Enter $a_W$, $a_E$, $a_{WW}$, $a_P$. With cell Peclet number 100 the full solution is not physical, so only the set-up is checked.",
                  [inp("a_W", 44.25, 0.01), inp("a_E", -18.25, 0.01), inp("a_WW", -6.25, 0.01), inp("a_P", 19.75, 0.01)], pack="Only if time", hint=r"$\tfrac68(50)=37.5$, $\tfrac18(50)=6.25$, $\tfrac38(50)=18.75$.")

# ------------------------------------------------------------------ blocks
BLOCKS = [
    {"id": "b1", "title": "Block 1: Gauss elimination + Unit 1 (PDE type)", "mins": 60,
     "intro": "Do this first. Gauss elimination is used in every unit; Unit 1 is the quickest 7 marks.",
     "lessons": GAUSS + PDE, "problems": ["gauss", "pde", "euler"], "theory": ["Theory 1", "Theory 2"],
     "sir": [("April Q1(a): flow chart of a CFD code", pages(1, 1)), ("April Q1(c): velocity potential", pages(3, 3))]},
    {"id": "b2", "title": "Block 2: Unit 2, steady FDM", "mins": 60,
     "intro": "One matrix, three rows of arithmetic. Write April Q2(b) first, then the assignment.",
     "lessons": RECIPE_FDM, "problems": ["q2b", "a1q2", "a1q2b"], "theory": ["Theory 3"], "sir": []},
    {"id": "b3", "title": "Block 3: Unit 4, CDS and UDS", "mins": 60,
     "intro": "Two coefficient tables decide everything. Learn them, then do April Q4(b) and (c).",
     "lessons": RECIPE_CD, "problems": ["q4b", "q4c", "a3q1", "a3q2", "quick"], "theory": ["Theory 5"], "sir": [("April Q4(a): assessment of CDS", pages(21, 22))]},
    {"id": "b4", "title": "Block 4: Unit 5, SIMPLE", "mins": 60,
     "intro": "Likeliest gap: no MST asked it, but it is a full 14 marks. Pure arithmetic once you know the table.",
     "lessons": RECIPE_SIMPLE, "problems": ["q5b", "q5c", "a3q6"], "theory": ["Theory 6"], "sir": [("April Q5(a): SIMPLE flow chart", pages(31, 31))]},
    {"id": "b5", "title": "Block 5: Unit 3, steady FVM", "mins": 60,
     "intro": "Same matrix as Block 2 with a different coefficient table, plus half-CV boundary nodes.",
     "lessons": RECIPE_FVM, "problems": ["q3b", "a2q1", "a2q2"], "theory": ["Theory 4"], "sir": [("April Q3(a): general procedure of FVM", pages(12, 12))]},
    {"id": "b6", "title": "Block 6: transient (FDM and FVM)", "mins": 60,
     "intro": "Same recipe with $Fo$ added. Do implicit first (sir's April), explicit second.",
     "lessons": RECIPE_TRANS, "problems": ["q2c", "q3c", "a1q3e", "a1q3i", "a2q3e", "a2q3i", "cn"], "theory": [], "sir": []},
]
THEORY_KEYS = ["Theory 1", "Theory 2", "Theory 3", "Theory 4", "Theory 5", "Theory 6"]
theory_html = {k: sec_html(k) for k in THEORY_KEYS}
pack_html = {t: h for t, h in SECS}

DATA = {"blocks": BLOCKS, "problems": P, "theory": theory_html, "pack": {k: sec_html(k) for k in set(p["pack"] for p in P.values() if p["pack"])},
        "top": "", "exam": "2026-12-09T14:00:00+05:30"}

CHEAT = r"""
<h2>One-page cheat sheet</h2>
<table><tr><th>Unit</th><th>Spot it</th><th>The line to remember</th><th>Why</th></tr>
<tr><td>1 PDE type</td><td>"predict the behaviour"</td><td>$D=B^2-4AC$: $<0$ elliptic, $0$ parabolic, $>0$ hyperbolic</td><td>elliptic = boundary-driven, hyperbolic = waves</td></tr>
<tr><td>2 FDM steady</td><td>"finite difference", $q_G$</td><td>$-T_{i-1}+2T_i-T_{i+1}=q_G\Delta x^2/k$</td><td>Taylor series for $T''$</td></tr>
<tr><td>2 FDM transient</td><td>$\partial T/\partial t$</td><td>implicit: $-Fo\,T_{i-1}+(1+2Fo)T_i-Fo\,T_{i+1}=T_i^0$; explicit needs $Fo\le0.5$</td><td>$Fo=\alpha\Delta t/\Delta x^2$</td></tr>
<tr><td>3 FVM</td><td>$[C_{AP}]T_P=\ldots$</td><td>$C_{AW}=C_{AE}=k/\Delta x$, $C_{AP}=$ sum, $S_u=q\Delta x$; half CV at the ends</td><td>flux out minus flux in = generation</td></tr>
<tr><td>4 convection-diffusion</td><td>$\rho u$, $\Gamma$</td><td>CDS: $C_{AW}=D+F/2$, $C_{AE}=D-F/2$. UDS: $D+F$, $D$. $F=\rho u$, $D=\Gamma/\Delta x$</td><td>face value: average vs upstream node</td></tr>
<tr><td>5 SIMPLE</td><td>$u_1$, outlet $P$, $d_i$</td><td>$u^*=\hat u+d(P^*_{I-1}-P^*_I)$; $C_{AW}=d_w$, $C_{AE}=d_e$, $S_u=u_w^*-u_e^*$; $u=u^*+d(P'_{I-1}-P'_I)$</td><td>correct pressure until mass balances</td></tr></table>
<p><b>Every numerical:</b> Step I GDE, II BCs, III grid and coefficient table, IV boundary nodes, V matrix and Gauss elimination, final table. State your reading of "N nodes" in one line.</p>
<p><b>Six theory answers (7 marks each):</b> 1 CFD code structure (pre-processor, solver, post-processor). 2 PDE type table. 3 consistency, stability, convergence. 4 FVM procedure (divide, integrate, profile, algebraic equation). 5 CDS: conservativeness, boundedness, transportiveness. 6 SIMPLE steps I to V.</p>
"""

CSS = """
*{box-sizing:border-box}body{margin:0;font:15px/1.5 Georgia,serif;color:#161616;background:#fafaf7}
#side{position:fixed;left:0;top:0;bottom:0;width:250px;overflow:auto;background:#1f2933;color:#e6e9ed;padding:14px}
#side h1{font-size:16px;margin:0 0 4px}#side a{display:block;color:#cfd6de;text-decoration:none;padding:6px 8px;border-radius:5px;margin:2px 0;font-size:14px}
#side a.on{background:#3b82f6;color:#fff}#side a .ck{float:right}#cd{font:13px monospace;color:#ffd666;margin:6px 0 10px}
.bar{height:6px;background:#3a4654;border-radius:3px;margin:6px 0 12px}.bar>i{display:block;height:6px;background:#4ade80;border-radius:3px}
#main{margin-left:250px;padding:18px 26px;max-width:980px}
h2{font-size:21px;margin:6px 0 8px}h3{font-size:17px;margin:18px 0 6px;border-bottom:1px solid #bbb;padding-bottom:3px}
table{border-collapse:collapse;margin:8px 0;font-size:14px}td,th{border:1px solid #bbb;padding:4px 8px;vertical-align:top;text-align:left}th{background:#eef0f3}
.card{background:#fff;border:1px solid #d5d8dc;border-radius:8px;padding:12px 14px;margin:14px 0}.card h4{margin:0 0 6px;font-size:16px}
.stmt{background:#f4f6f8;border-left:3px solid #3b82f6;padding:6px 10px;margin:6px 0}
.row{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.row label{font-size:13px;color:#444}.row input{width:96px;padding:4px;border:1.5px solid #aab;border-radius:5px;font-size:14px}
.row input.ok{border-color:#16a34a;background:#e8f8ee}.row input.no{border-color:#dc2626;background:#fdecec}
button{font:13px sans-serif;padding:5px 10px;border:1px solid #889;border-radius:6px;background:#fff;cursor:pointer;margin:2px 4px 2px 0}button:hover{background:#eef}
button.pri{background:#2563eb;color:#fff;border-color:#2563eb}.hid{display:none}.note{font-size:13px;color:#555}
img.pg{max-width:100%;border:1px solid #ccc;margin:6px 0;display:block}.tm{font:20px monospace;margin:8px 0}
.blur{filter:blur(7px);user-select:none}.top{background:#fff6e0;border:1px solid #c80;padding:8px 12px;border-radius:6px}
section{margin:10px 0}section h2{font-size:17px;border-bottom:1px solid #aaa}.given{background:#f6f6f6;padding:3px 8px;font-size:13px}p.note{border-left:3px solid #c80;padding-left:8px}
@media(max-width:800px){#side{position:static;width:auto}#main{margin:0;padding:12px}}
"""

JS = r"""
const D = DATA; const $ = s => document.querySelector(s);
const store = {get(k, d){ try { return JSON.parse(localStorage.getItem('cfd:' + k)) ?? d } catch(e){ return d } }, set(k, v){ localStorage.setItem('cfd:' + k, JSON.stringify(v)) }};
function math(el){ if (window.renderMathInElement) renderMathInElement(el, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}], throwOnError:false}) }
function progress(){ const ids = Object.keys(D.problems); const done = ids.filter(i => store.get('w:' + i, false)).length; const th = Object.keys(D.theory).filter(k => store.get('t:' + k, false)).length; return [done + th, ids.length + Object.keys(D.theory).length] }
function side(cur){
  const [a, b] = progress();
  let h = '<h1>ME46220 CFD</h1><div id="cd"></div><div class="bar"><i style="width:' + Math.round(100 * a / b) + '%"></i></div><div class="note" style="color:#aab">' + a + ' of ' + b + ' written by hand</div>';
  const link = (id, t) => '<a href="#' + id + '" class="' + (cur === id ? 'on' : '') + '">' + t + (store.get('d:' + id, false) ? '<span class="ck">&#10003;</span>' : '') + '</a>';
  h += link('home', 'Start here');
  D.blocks.forEach(bk => h += link(bk.id, bk.title.replace(/^Block (\d): /, '$1. ')));
  h += link('b7', '7. Theory (6 answers)') + link('cheat', 'Cheat sheet') + link('exam', 'Exam-day plan') + link('papers', 'Papers and assignments');
  $('#side').innerHTML = h;
}
function tick(){ const t = new Date(D.exam) - new Date(); const el = $('#cd'); if (!el) return; if (t < 0) { el.textContent = 'exam time'; return } const h = Math.floor(t / 36e5), m = Math.floor(t % 36e5 / 6e4); el.textContent = 'exam in ' + h + 'h ' + m + 'm' }
let timer = null, left = 0;
function timerUI(mins){ return '<div class="tm" id="tm">' + String(mins).padStart(2, '0') + ':00</div><button class="pri" onclick="startT(' + mins + ')">Start ' + mins + ' min block</button><button onclick="stopT()">Stop</button>' }
function startT(m){ stopT(); left = m * 60; timer = setInterval(() => { left--; const el = $('#tm'); if (el) el.textContent = String(Math.floor(left / 60)).padStart(2, '0') + ':' + String(left % 60).padStart(2, '0'); if (left <= 0) { stopT(); alert('Block over. Tick it off and move on.') } }, 1000) }
function stopT(){ if (timer) clearInterval(timer); timer = null }
function check(id){
  const p = D.problems[id]; let ok = 0;
  p.inputs.forEach((x, i) => { const el = document.getElementById(id + '_' + i); const v = parseFloat(el.value); el.className = isNaN(v) ? '' : (Math.abs(v - x.ans) <= x.tol ? 'ok' : 'no'); if (el.className === 'ok') ok++ });
  document.getElementById(id + '_res').textContent = ok + ' of ' + p.inputs.length + ' right';
}
function reveal(id){ const p = D.problems[id]; p.inputs.forEach((x, i) => { const el = document.getElementById(id + '_' + i); el.value = Math.round(x.ans * 1000) / 1000; el.className = 'ok' }); document.getElementById(id + '_res').textContent = 'answers shown' }
function tog(id){ document.getElementById(id).classList.toggle('hid') }
function probCard(id){
  const p = D.problems[id]; let h = '<div class="card"><h4>' + p.title + '</h4><div class="stmt">' + p.stmt + '</div><div class="row">';
  p.inputs.forEach((x, i) => h += '<label>' + x.label + '<br><input id="' + id + '_' + i + '" inputmode="decimal"></label>');
  h += '</div><button class="pri" onclick="check(\'' + id + '\')">Check</button><span class="note" id="' + id + '_res"></span>';
  if (p.hint) h += '<button onclick="tog(\'' + id + '_hint\')">Hint</button>';
  h += '<button onclick="reveal(\'' + id + '\')">Show answers</button>';
  if (p.sir.length) h += '<button onclick="tog(\'' + id + '_sir\')">Sir\'s own solution (handwritten)</button>';
  if (p.pack) h += '<button onclick="tog(\'' + id + '_pack\')">Full worked solution</button>';
  h += '<label style="margin-left:8px"><input type="checkbox" ' + (store.get('w:' + id, false) ? 'checked' : '') + ' onchange="store.set(\'w:' + id + '\', this.checked); side(location.hash.slice(1))"> I wrote it by hand</label>';
  if (p.hint) h += '<div class="hid note" id="' + id + '_hint">Hint: ' + p.hint + '</div>';
  if (p.sir.length) h += '<div class="hid" id="' + id + '_sir">' + p.sir.map(s => '<img class="pg" loading="lazy" src="' + s + '">').join('') + '</div>';
  if (p.pack) h += '<div class="hid" id="' + id + '_pack">' + D.pack[p.pack] + '</div>';
  return h + '</div>';
}
function theoryBlock(){
  let h = '<h2>7. Theory: six answers, 7 marks each</h2><p class="note">Read one answer, cover it, write it from memory, uncover and compare. Tick when written.</p>';
  Object.keys(D.theory).forEach(k => { h += '<div class="card"><label><input type="checkbox" ' + (store.get('t:' + k, false) ? 'checked' : '') + ' onchange="store.set(\'t:' + k + '\', this.checked); side(\'b7\')"> written by hand</label> <button onclick="document.getElementById(\'th_' + k.replace(' ', '') + '\').classList.toggle(\'blur\')">Cover / uncover</button><div id="th_' + k.replace(' ', '') + '">' + D.theory[k] + '</div></div>' });
  return h;
}
function route(){
  stopT(); const id = location.hash.slice(1) || 'home'; side(id); let h = '';
  if (id === 'home') {
    h = '<h2>ME46220 Computational Fluid Dynamics: study route</h2><div class="top"><b>The paper (my inference, not a promise):</b> the April 2025 paper, which sir told you to practise, has 5 questions, one per unit, each (a) a 7-mark theory answer and (b) or (c) a 7-mark numerical. Every numerical in it is an assignment problem type. Tomorrow\'s paper is probably built the same way; April 2025 is the only past paper I have.' + (D.public ? '' : ' The solution sir\'s group shared is inside this site.') + '<br><b>Your method:</b> write each numerical by hand once, then tick it. Reading a solution is not practice.<br><b>Order:</b> 1 hour per block, easiest first, phone on Focus.</div><h3>Blocks</h3><ol>' + D.blocks.map(b => '<li><a href="#' + b.id + '">' + b.title + '</a></li>').join('') + '<li><a href="#b7">Block 7: six theory answers</a></li></ol><p>Next morning: four timed redos from a blank page (SIMPLE 20 min, CDS 25, steady FDM 25, steady FVM 25), then theory headings only.</p><p class="note">Numbers on this site were re-derived by two independent checks and reproduce the answers printed in sir\'s own April 2025 solution (8 of 8).</p>';
  } else if (id === 'b7') h = theoryBlock();
  else if (id === 'cheat') h = D.cheat;
  else if (id === 'exam') h = D.exam;
  else if (id === 'papers' && D.public) h = '<h2>Papers</h2><p>The question papers and sir\'s solution are not published online. Open the local copy on the laptop for them.</p>';
  else if (id === 'papers') {
    h = '<h2>Papers and assignments (originals)</h2><h3>April 2025 end-sem question paper (4 pages)</h3>' + [1, 2, 3, 4].map(i => '<img class="pg" loading="lazy" src="img/paper/apr25_q' + i + '.png">').join('') +
      '<h3>MST-1 and MST-2 2026</h3><img class="pg" loading="lazy" src="img/paper/qp_p1.png"><img class="pg" loading="lazy" src="img/paper/qp_p2.png">' +
      '<h3>Assignments 1 to 3</h3>' + ['a1_p1', 'a1_p2', 'a2_p1', 'a2_p2', 'a3_p1', 'a3_p2', 'a3_p3'].map(n => '<img class="pg" loading="lazy" src="img/paper/' + n + '.png">').join('') +
      '<h3>Sir\'s solution of the April 2025 paper (40 pages)</h3><p class="note">Page map: Q1a p1, Q1b p2, Q1c p3, Q2a p4, Q2b 5-7, Q2c 8-11, Q3a 12, Q3b 13-15, Q3c 16-20, Q4a 21-22, Q4b 23-26, Q4c 27-30, Q5a 31, Q5b 32-35, Q5c 36-40.</p><button onclick="tog(\'allsir\')">Show all 40 pages</button><div class="hid" id="allsir">' + Array.from({length: 40}, (_, i) => '<img class="pg" loading="lazy" src="img/apr25/s' + String(i + 1).padStart(2, '0') + '.png">').join('') + '</div>';
  } else {
    const bk = D.blocks.find(b => b.id === id);
    h = '<h2>' + bk.title + '</h2><p>' + bk.intro + '</p>' + timerUI(bk.mins) + '<label style="margin-left:12px"><input type="checkbox" ' + (store.get('d:' + id, false) ? 'checked' : '') + ' onchange="store.set(\'d:' + id + '\', this.checked); side(\'' + id + '\')"> block done</label>' + bk.lessons + '<h3>Do these by hand, then check</h3>' + bk.problems.map(probCard).join('');
    if (bk.theory.length) h += '<h3>Theory for this unit</h3><p class="note">Write it from memory in block 7; read it now once.</p>' + bk.theory.map(k => '<div class="card">' + D.theory[k] + '</div>').join('');
    if (bk.sir.length) h += '<h3>Sir\'s handwritten pages for this unit</h3>' + bk.sir.map(s => '<h4>' + s[0] + '</h4>' + s[1].map(u => '<img class="pg" loading="lazy" src="' + u + '">').join('')).join('');
  }
  $('#main').innerHTML = h; math($('#main')); window.scrollTo(0, 0);
}
window.addEventListener('hashchange', route); window.addEventListener('load', () => { route(); tick(); setInterval(tick, 30000) });
"""


EXAM = r"""
<h2>Exam-day plan (Wed 9 Dec, 2 to 5 PM)</h2>
<h3>Time: 180 minutes</h3>
<table><tr><th>What</th><th>Minutes</th></tr><tr><td>Read the paper, choose (b) or (c) in each unit</td><td>5</td></tr><tr><td>5 theory answers (7 marks each)</td><td>5 x 10 = 50</td></tr><tr><td>5 numericals (7 marks each)</td><td>5 x 24 = 120</td></tr><tr><td>Buffer and checking</td><td>5</td></tr></table>
<p>Start with the numerical you are surest of, so the first 7 marks come fast. In each OR pair pick the one you can finish: usually (b), the shorter one.</p>
<h3>30-second checklist before every numerical</h3>
<ol><li><b>Convert to metres first:</b> 2 cm = 0.02 m, 0.5 cm = 0.005 m, 5 mm = 0.005 m. (You lost marks on units in the FEA paper.)</li>
<li><b>Count nodes:</b> if $&Delta;x$ is given, nodes = $L/&Delta;x+1$. If it says "N control volumes", nodes = N+1. If it only says "N node points", write one line: "taking N nodes, &Delta;x = L/(N-1)" and go on.</li>
<li><b>Write the headings:</b> Step I GDE, Step II boundary conditions, Step III grid and coefficient table, Step IV boundary nodes, Step V matrix and Gauss elimination.</li>
<li><b>Gauss elimination:</b> show every row operation, keep coefficients unrounded until the end, then put one answer back into one equation to check it.</li>
<li><b>Final table:</b> node, position, value, with units (K or &deg;C, Pa, m/s).</li></ol>
<h3>Known ambiguities (say your choice in one line)</h3>
<ul><li>"N node points" can mean N nodes or N divisions.</li><li>Sir's April 2025 solution uses the full storage term at an insulated end node in transient FVM; his 2026 slides use half. Follow the 2026 slides.</li><li>If SIMPLE's $d$ is not printed, sir used 1.0 in April Q5(c). If it is printed, the velocities do not change, only the pressures.</li></ul>
<h3>Carry</h3>
<p>Hall ticket and ID, two pens, a scientific calculator (check the hall ticket for what is allowed), water. Phone off and away.</p>
"""

DATA["cheat"] = CHEAT
DATA["public"] = PUBLIC
if PUBLIC:
    for _p in P.values(): _p["sir"] = []
    for _b in BLOCKS: _b["sir"] = []
DATA["exam"] = EXAM
html = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>ME46220 CFD study site</title>"
        "<link rel='stylesheet' href='vendor/katex/katex.min.css'><style>" + CSS + "</style></head><body><div id='side'></div><div id='main'></div>"
        "<script src='vendor/katex/katex.min.js'></script><script src='vendor/katex/contrib/auto-render.min.js'></script>"
        "<script>const DATA=" + json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/") + ";</script><script>" + JS + "</script></body></html>")
(SITE / "index.html").write_text(html, encoding="utf-8")
print("wrote", SITE / "index.html", len(html), "bytes;", len(P), "practice problems")
