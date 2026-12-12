"""Builds built/exam-pack.html: theory answers + the 3 assignments solved in sir's layout. Numbers come from tools/ref_assign.json (run ref_assign.py first)."""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "built")
R = json.load(open(os.path.join(HERE, "ref_assign.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)


def f(x, n=2): return f"{x:.{n}f}"


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def mat(A, rhs, names):
    rows = " \\\\ ".join(" & ".join(num(v) for v in r) for r in A)
    unk = " \\\\ ".join(names)
    r = " \\\\ ".join(num(v) for v in rhs)
    return "$$\\begin{bmatrix}" + rows + "\\end{bmatrix}\\begin{bmatrix}" + unk + "\\end{bmatrix}=\\begin{bmatrix}" + r + "\\end{bmatrix}$$"


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def given(t): return "<p class='given'><b>Given:</b> " + t + "</p>"
def note(t): return "<p class='note'>" + t + "</p>"
SECS = []


def sec(t, body):
    html = "<section><h2>" + t + "</h2>" + body + "</section>"
    SECS.append((t, html))
    return html


Tn = lambda n: [f"T_{{{i + 1}}}" for i in range(n)]
S = []

# ============================================================ how the paper is built
S.append("<div class='top'><b>Read this first (2 minutes).</b><br>"
         "Sir's own solved April 2025 end-sem (40 handwritten pages, file <i>ME46207#Solution.pdf</i>) has 5 questions, one per unit. Each has (a) a theory part and then (b) a numerical, with (c) as the OR numerical, and <b>every part is 7 marks</b> (April 2025 question paper, file <i>ME46707_Question Paper.pdf</i>): 5 x (7 + 7) = 70. "
         "A 7-mark theory part is worth as much as a numerical, so write the six theory answers below properly. Every numerical in it has a twin among the assignments: same method, usually other data (for Q5(b) and Q5(c) the data is identical). The 2026 MSTs follow the same rule: 7 of the 9 MST questions are assignment problems (4 reuse the assignment's own data, 3 change the numbers) and the other 2 are theory.<br>"
         + table(["unit", "April 2025 paper (sir's solution)", "assignment problem", "2026 MST"],
                 [["1", "Q1(a) flow chart of a CFD code. Q1(b) Euler-Tricomi type. Q1(c) velocity-potential type (the paper says only subsonic, sonic, supersonic; his solution uses M = 1/2, 1, 2)", "A1 Q1 (M = 1/&radic;2, 1, 2). Euler-Tricomi is Q1 of the classmate's copy of A1", "MST-1 Q1, Q2"],
                  ["2", "Q2(a) consistency, stability, convergence. Q2(b) steady FDM, uniform source, 5 nodes. Q2(c) OR transient FDM, fully implicit, insulated end", "A1 Q2, A1 Q3", "MST-1 Q3, Q4"],
                  ["3", "Q3(a) general solution procedure of FVM. Q3(b) steady FVM, rod with uniform source and fixed end temperatures. Q3(c) OR transient FVM, fully implicit", "A2 Q1 (same method, convective faces instead of fixed ends), A2 Q3; A2 Q2 (fin) is in MST-2", "MST-2 Q1(a), (b), (c)"],
                  ["4", "Q4(a) CDS: conservativeness, boundedness, transportiveness. Q4(b) CDS, 5 CVs. Q4(c) OR UDS, 5 CVs", "A3 Q1 (CDS), A3 Q2 (UDS)", "MST-2 Q2(a), (b)"],
                  ["5", "Q5(a) SIMPLE flow chart. Q5(b) 3-node duct, u<sub>1</sub>=15, P=10. Q5(c) OR 4-node duct, u<sub>1</sub>=10, P=0", "A3 Q4, Q5, Q6 (A3 Q4 and Q5 carry the same data as Q5(b) and Q5(c))", "not asked yet"]])
         + "<b>Therefore:</b> practise each assignment problem from a blank page, and expect other numbers; the six theory answers are separate and also worth 7 marks each. No MST has tested Unit 5, so my guess is that SIMPLE is the weakest spot: do it first. A3 Q6 (tapering duct) has no April twin, so treat it as a bonus.<br>"
           "<b>How sir writes every numerical (marks follow this):</b> Step I governing equation, Step II boundary (and initial) conditions, Step III discretise the domain and the equation (grid, coefficient table), Step IV discretise the boundary conditions, Step V solve (matrix, Gauss elimination: forward elimination, backward substitution), then the final table. "
           "<b>Grid rule, both of his sources:</b> nodes sit on the boundaries; <i>N</i> nodes give &Delta;x = L/(N&minus;1); a boundary node of an FVM grid is a half control volume; a flux or insulated end uses the one-sided difference. "
           "&ldquo;N control volumes&rdquo; or &ldquo;N divisions&rdquo; means N+1 nodes. &ldquo;N node points&rdquo; is ambiguous: his MST-1 Q3 answer turned &ldquo;five equally spaced node points&rdquo; into 5 divisions and 6 nodes, while the assignment tables list 5 rows. Write your reading in one line ('taking 5 nodes, dx = L/4') and go on; if the paper gives dx or dt, use them. Do not round the coefficients.<br>"
           "<b>Warning about the classmate's solved assignments (CFD_Assignment_1/2/3.pdf):</b> they use the other layout, 4 unknown nodes at the centres of the 4 control volumes (Versteeg style), so their temperatures differ from the tables below (for example A2 Q1: 145, 170, 170, 145). "
           "Sir's own 2026 MST solution and his April 2025 solution both put nodes on the boundaries (N control volumes, N+1 nodes). Follow sir. Where the two layouts agree (A1 Q2, SIMPLE) I checked the classmate's numbers against mine.</div>")

# ============================================================ theory
S.append(sec("Theory 1 (7 marks, Q1a): basic structure of a CFD code. Sir's April 2025 answer, boxes in this order",
             "<ol><li><b>Pre-processor:</b> define the computational domain; generate the grid/mesh; select the physical model; define the thermo-physical properties of fluid and solid; specify the initial and boundary conditions.</li>"
             "<li><b>Solver:</b> select the solution method for pressure-velocity coupling (SIMPLE, SIMPLEC, PISO); specify the discretisation method for first-order accuracy; set the convergence criterion for the solution; initialise the solution.</li>"
             "<li><b>Post-processor:</b> generate the vector and contour plots; plot the line and 2-D surface plots; extract the post-script data file.</li></ol>"
             + note("Draw three boxes joined by arrows, Pre-Processor, Solver, Post-Processing, with the bullets under each, as he does.")))

S.append(sec("Theory 2 (7 marks, Q1b/Q1c): type of a second-order PDE",
             r"<p>General form $A\phi_{xx}+B\phi_{xy}+C\phi_{yy}=0$. Discriminant $B^2-4AC$: $<0$ elliptic, $=0$ parabolic, $>0$ hyperbolic.</p>"
             r"<p><b>Euler-Tricomi</b> $\phi_{xx}+x\,\phi_{yy}=0$, $-1&lt;x&lt;1$: $A=1,B=0,C=x$, so $B^2-4AC=-4x$. $x=1$: $-4<0$ elliptic. $x=0$: $0$ parabolic. $x=-1$: $4>0$ hyperbolic.</p>"
             r"<p><b>Velocity potential</b> $(1-M^2)\phi_{xx}-2M^2\phi_{xy}+(1-M^2)\phi_{yy}=0$: $B^2-4AC=4(2M^2-1)$.</p>"
             + table(["flow", "$M_\\infty$", "$B^2-4AC$", "type"],
                     [["subsonic", "1/2 (sir's April 2025 solution)", "-2", "elliptic"], ["subsonic", "1/&radic;2 (assignment)", "0", "parabolic"], ["sonic", "1", "4", "hyperbolic"], ["supersonic", "2", "28", "hyperbolic"], ["supersonic", "&radic;2 (MST-1 2026)", "12", "hyperbolic"]])))

S.append(sec("Theory 3 (7 marks, Q2a): accuracy of a finite difference solution. Sir's three words",
             "<ol><li><b>Consistency:</b> a finite difference equation (FDE) is consistent if it becomes the corresponding partial differential equation as the grid size and time step approach zero, i.e. the truncation errors go to zero. FDE &rarr; PDE.</li>"
             "<li><b>Stability:</b> a numerical scheme is stable if there is no amplification of the numerical perturbation due to the propagation of round-off errors.</li>"
             "<li><b>Convergence:</b> a finite difference scheme is convergent if its solution approaches that of the PDE as the grid size and time step tend to zero. Consistency + stability &rArr; convergence.</li></ol>"))

S.append(sec("Theory 4 (7 marks, Q3a): general solution procedure of the finite volume method",
             r"<ol><li><b>Step I:</b> divide the computational domain into a number of finite-sized sub-domains (control volumes); draw nodes W, P, E, faces w, e, widths $\Delta x_w$, $\Delta x$, $\Delta x_e$.</li>"
             r"<li><b>Step II:</b> integrate the governing differential equation over each control volume, face $w$ to face $e$ (and over $t$ to $t+\Delta t$ if unsteady): $\left(k\dfrac{d\phi}{dx}\right)_e-\left(k\dfrac{d\phi}{dx}\right)_w+\bar S\,\Delta x=0$.</li>"
             r"<li><b>Step III:</b> assume a profile for the dependent variable to evaluate the integrals (piecewise linear): $k\dfrac{d\phi}{dx}\Big|_e\approx k_e\dfrac{\phi_E-\phi_P}{\Delta x_e}$, $k\dfrac{d\phi}{dx}\Big|_w\approx k_w\dfrac{\phi_P-\phi_W}{\Delta x_w}$.</li>"
             r"<li>Result: algebraic equation at every grid point, $[C_{AP}]\phi_P=[C_{AE}]\phi_E+[C_{AW}]\phi_W\,(+[C_{AP}^0]\phi_P^0)+S_u$, solved by Gauss elimination.</li></ol>"))

S.append(sec("Theory 5 (7 marks, Q4a): assessment of the central differencing scheme for convection-diffusion",
             r"<p><b>(i) Conservativeness.</b> To conserve $\phi$ over the whole domain, the flux of $\phi$ leaving one control volume through a face must equal the flux entering the neighbouring control volume through the same face ($\phi_w=\phi_e$ at a shared face). Consistent flux expressions give overall conservation; inconsistent ones give unsuitable schemes. CDS is conservative.</p>"
             r"<p><b>(ii) Boundedness</b> (Scarborough criterion). Sufficient condition for a convergent iterative method: $\dfrac{\sum|a_{nb}|}{|a_P|}\le1$ at all nodes and $<1$ at at least one node, i.e. the coefficient matrix is diagonally dominant. With $a_W=D_w+F_w/2$, $a_E=D_e-F_e/2$, $a_P=a_E+a_W+(F_e-F_w)$, CDS satisfies it only if the cell Peclet number $Pe=F/D<2$. In the absence of sources the internal values must be bounded by the boundary values.</p>"
             r"<p><b>(iii) Transportiveness.</b> $Pe=F/D=\rho u\,\Delta x/\Gamma$. Pure diffusion: $Pe\to0$, influence spreads equally in all directions. Pure convection: $Pe\to\infty$, influence only downstream. CDS does not recognise the direction of the flow or the strength of convection relative to diffusion, so it lacks transportiveness for $Pe>2$.</p>"))

S.append(sec("Theory 6 (7 marks, Q5a): solution methodology of the SIMPLE algorithm (his flow chart)",
             r"<ol><li><b>Step I:</b> initial guess $P^*$, $u^*$.</li>"
             r"<li><b>Step II:</b> solve the discretised momentum equation: $u_e^*=\dfrac{\sum a_{nb}u_{nb}^*+b}{a_e}+d_e\,[P_P^*-P_E^*]$, giving $u^*$.</li>"
             r"<li><b>Step III:</b> solve the pressure-correction equation $[C_{AP}]P_P'=[C_{AE}]P_E'+[C_{AW}]P_W'+S_u$, with $C_{AE}=\rho_ed_e$, $C_{AW}=\rho_wd_w$, $C_{AP}=C_{AE}+C_{AW}$, $S_u=\rho_wu_w^*-\rho_eu_e^*$.</li>"
             r"<li><b>Step IV:</b> update $P=P^*+P'$ and $u_e=u_e^*+d_e\,[P_P'-P_E']$.</li>"
             r"<li><b>Step V:</b> check convergence, $b=u_w^*-u_e^*=0$. If not, set $P^*=P$, $u^*=u$ and go back to Step II.</li></ol>"
             + note("SIMPLE = Semi-Implicit Method for Pressure-Linked Equations (Patankar and Spalding, 1972). Two lines from his Unit V sheet: it exaggerates the pressure correction because the neighbour velocity corrections are dropped; boundary conditions for the corrections are d = 0 where u is given and P' = 0 where P is given.")))

# ============================================================ Unit 1
S.append(sec("Unit 1 numerical: A1 Q1, the velocity-potential equation",
             given(r"$(1-M_\infty^2)\phi_{xx}-2M_\infty^2\phi_{xy}+(1-M_\infty^2)\phi_{yy}=0$, $1\le M_\infty\le1$ as printed; $M_\infty=1/\sqrt2$, $1$, $2$.")
             + table(["case", "$M_\\infty$", "$M_\\infty^2$", "$B^2-4AC=4(2M_\\infty^2-1)$", "behaviour"],
                     [["(i) subsonic", "1/&radic;2", "0.5", "0", "<b>parabolic</b>"], ["(ii) sonic", "1", "1", "4", "<b>hyperbolic</b>"], ["(iii) supersonic", "2", "4", "28", "<b>hyperbolic</b>"]])
             + note("Sir's April table and this one give the same method. Note the assignment's subsonic case is exactly the boundary D = 0.")))

# ============================================================ Unit 2: A1 Q2
a = R["a1q2"]
S.append(sec("Unit 2: A1 Q2, steady FDM with generation $1000-5T$ and a heater (same layout as April Q2b)",
             given(r"$L=20$ cm, generation $1000-5T$ W/m&sup3;, $T(0)=300$ °C, heater flux 1000 W/m&sup2; <b>into</b> the slab at $x=20$ cm, $k=1$, 5 node points.")
             + r"<p><b>Step I:</b> $\dfrac{d^2T}{dx^2}+\dfrac{1000-5T}{k}=0$. <b>Step II:</b> $T|_{x=0}=300$; $-k\,dT/dx|_{x=L}=-1000$, so $T_5-T_4=q\Delta x/k=50$. "
               r"<b>Step III:</b> 5 nodes, $\Delta x=0.2/4=0.05$ m. Central difference: $-T_{i-1}+(2+5\Delta x^2)T_i-T_{i+1}=1000\Delta x^2$, i.e. $-T_{i-1}+2.0125\,T_i-T_{i+1}=2.5$, $i=2\ldots4$. "
               r"<b>Step IV:</b> $T_1=300$; $-T_4+T_5=50$.</p>"
             + mat(a["A"], a["b"], Tn(5))
             + table(["node", "$x$ (m)", "analytical", "numerical"], [[i + 1, f(x, 2), f(an, 2), f(t, 2)] for i, (x, an, t) in enumerate(zip(a["x"], a["ana"], a["T"]))])
             + f"<p><b>Heat flux at $x=0$:</b> $-k(T_2-T_1)/\\Delta x=\\mathbf{{{f(a['flux0_num'], 1)}}}$ W/m&sup2; (analytical $-814$).</p>"
             + note("The last node is 6 K high and the flux 5% off because both use the first-order one-sided difference, which is his rule. It is the method, not an arithmetic slip. "
                    "I checked the analytical expression: it satisfies $T(0)=300$, $T'(0.2)=1000$ and $q(0)=-814$. The classmate's notebook gets the same 342.94, 387.67, 434.75, 484.77 and $-858.6$.")
             + (lambda c: "<p><b>The classmate's notebook version of this assignment also has Case 1 (uniform generation 1000 W/m&sup3;, analytical $T=-500x^2+1200x+300$, $q(0)=-1200$).</b> Same grid; $-T_{i-1}+2T_i-T_{i+1}=2.5$, $T_1=300$, $-T_4+T_5=50$:</p>"
               + table(["node", "$x$ (m)", "analytical", "numerical"], [[i + 1, f(x, 2), f(an, 2), f(t, 2)] for i, (x, an, t) in enumerate(zip(c["x"], c["ana"], c["T"]))])
               + f"<p>$q(0)=-k(T_2-T_1)/\Delta x={f(c['flux0_num'], 0)}$ W/m&sup2;.</p>")(R["a1q2_case1"])))

# ============================================================ Unit 2: A1 Q3


def transient_table(d, label):
    xs = d["x"]; H = d["hist"]; An = d["ana"]
    head = ["node", "$x$ (mm)"] + [f"step {s} ($t$={f(s * d['dt'], 2)} s)" for s in range(1, 5)]
    rows = [[i + 1, f(xs[i] * 1000, 2)] + [f"{f(H[s][i], 2)} / <i>{f(An[s][i], 2)}</i>" for s in range(1, 5)] for i in range(5)]
    return table(head, rows)


e = R["a1q3_explicit"]; im = R["a1q3_implicit"]; hh = R["a1q3_half_implicit"]


def transient_table_full(d):
    xs = d["x"]; H = d["hist"]; An = d["ana"]
    head = ["node", "$x$ (mm)", "$t=0$"] + [f"step {s_} ($t$={f(s_ * d['dt'], 1)} s)" for s_ in range(1, 5)]
    rows = [[i + 1, f(xs[i] * 1000, 2), f(H[0][i], 0)] + [f"{f(H[s_][i], 2)} / <i>{f(An[s_][i], 2)}</i>" for s_ in range(1, 5)] for i in range(5)]
    return table(head, rows)


S.append(sec("Unit 2: A1 Q3, transient FDM, fully explicit and fully implicit (same layout as April Q2c)",
             given(r"slab of thickness $2b$, $b=5$ mm, $T_0=30$ °C, faces at $x=\pm b$ raised to $T_b=250$ °C, $k=0.25$, $\rho=1300$, $c=2000$; 5 nodes (the assignment's table has 5 rows).")
             + rf"<p><b>Step I:</b> $\partial T/\partial t=\alpha\,\partial^2T/\partial x^2$, $\alpha=k/\rho c={e['alpha']:.4e}$ m&sup2;/s. <b>Step II:</b> $T(x,0)=30$; $T(\pm b,t)=250$. "
               rf"<b>Step III:</b> whole slab from $-b$ to $+b$, 5 nodes, 4 divisions, $\Delta x=10/4={f(e['dx'] * 1000, 1)}$ mm, nodes at $x=-5,-2.5,0,2.5,5$ mm. The problem gives no $\Delta t$: take the explicit stability limit $Fo=\alpha\Delta t/\Delta x^2=0.5$, so $\Delta t={f(e['dt'], 1)}$ s, and use the same $\Delta t$ for both schemes. <b>Step IV:</b> $T_1=T_5=250$.</p>"
             + r"<p><b>(i) Fully explicit ($\theta=0$):</b> $T_i^{n+1}=Fo\,T_{i-1}^n+(1-2Fo)T_i^n+Fo\,T_{i+1}^n$; with $Fo=0.5$ this is $T_i^{n+1}=\tfrac12(T_{i-1}^n+T_{i+1}^n)$. Numerical / <i>analytical</i>:</p>"
             + transient_table_full(e)
             + r"<p><b>(ii) Fully implicit ($\theta=1$):</b> $-Fo\,T_{i-1}^{n+1}+(1+2Fo)T_i^{n+1}-Fo\,T_{i+1}^{n+1}=T_i^n$, i.e. $-0.5T_{i-1}+2T_i-0.5T_{i+1}=T_i^n$, or $-T_{i-1}+4T_i-T_{i+1}=2T_i^n$. Step 1 for nodes 2 to 4:</p>"
             + mat([[4, -1, 0], [-1, 4, -1], [0, -1, 4]], [2 * 30 + 250, 2 * 30, 2 * 30 + 250], ["T_2", "T_3", "T_4"]) + "<p>Numerical / <i>analytical</i>:</p>"
             + transient_table_full(im)
             + note("The analytical column is the same for both schemes because both use $\Delta t=32.5$ s (series with $\lambda_nb=(2n-1)\pi/2$, 200 terms, $x$ from the centre). "
                    "The explicit scheme at $Fo=0.5$ jumps in lumps of the grid (30, 140, 195) and is far from the analytical values early on; implicit is smoother. Say that in one line. "
                    "The classmate's notebook has the same explicit table (140, 140, 195, 195) and the same implicit steps 1 and 2 (92.86, 61.43; 133.27, 97.35); their steps 3 and 4 carry a small arithmetic slip (160.84 and 180.12), mine are " + f(im["hist"][3][1], 2) + " and " + f(im["hist"][4][1], 2) + ". "
                    "<b>If your paper gives $\Delta x$ and $\Delta t$, use them.</b> The MST-1 version used the half slab: $\Delta x=1.25$ mm, insulated centre, $\Delta t=16.25$ s ($Fo=1$), first implicit step " + ", ".join(f(v, 2) for v in hh["hist"][1]) + ".")))

# ============================================================ Unit 3: A2 Q1
a = R["a2q1"]
S.append(sec("Unit 3: A2 Q1, steady FVM, slab with generation and convection on both faces (same layout as April Q3b)",
             given(r"slab of width $2a$, $a=0.1$ m, generation $20000$ W/m&sup3; (temperature independent), both faces to ambient 20 °C with $h=20$, $k=2$; 4 control volumes.")
             + r"<p><b>Step I:</b> $\dfrac{d}{dx}\left(k\dfrac{dT}{dx}\right)+\dot q_G=0$. <b>Step II:</b> $-k\,dT/dx=h(T-T_\infty)$ at both faces. "
               r"<b>Step III:</b> 4 CVs, 5 nodes, $\Delta x=0.2/4=0.05$ m, end nodes are half CVs. Interior: $C_{AW}=C_{AE}=k/\Delta x=40$, $C_{AP}=80$, $S_u=\dot q_G\Delta x=1000$. "
               r"<b>Step IV, end nodes (half CV):</b> $(k/\Delta x+h)T_1-(k/\Delta x)T_2=hT_\infty+\dot q_G\Delta x/2$, i.e. $60\,T_1-40\,T_2=900$; same at node 5.</p>"
             + mat(a["A"], a["b"], Tn(5))
             + table(["node", "$x$ from left face (m)", "$x$ from centre (m)", "analytical $170-5000x_c^2$", "numerical"],
                     [[i + 1, f(xl, 2), f(xc, 3), f(an, 2), f(t, 2)] for i, (xl, xc, an, t) in enumerate(zip(a["x_left"], a["x_centre"], a["ana"], a["T"]))])
             + note("The two columns agree exactly: for a uniform source the finite volume equations reproduce the quadratic at the nodes. "
                    "The assignment's table lists $x=0\\ldots0.20$ but its analytical formula $T=170-5000x^2$ only works with $x$ measured from the centre (at $x=0.2$ it would give $-30$). Show $x$ from the centre in the analytical column, as above. "
                    "If you use the symmetry instead, solve $0\\le x\\le0.1$ with 4 CVs ($\\Delta x=0.025$): node 1 insulated, node 5 convective; the temperatures at $x_c=0,\\,0.025,\\ldots$ are again exact.")))

# ============================================================ Unit 3: A2 Q2
a = R["a2q2"]
S.append(sec("Unit 3: A2 Q2, fin with 4 control volumes (= MST-2 Q1(b), full working is in the MST key)",
             table(["node", "$x$ (mm)", "analytical (cosh form)", "numerical"], [[i + 1, f(x * 1000, 0), f(an, 2), f(t, 2)] for i, (x, an, t) in enumerate(zip(a["x"], a["ana"], a["T"]))])
             + f"<p>$m=\\sqrt{{hP/kA_c}}={f(a['m'], 3)}$ m<sup>-1</sup>. Heat loss: numerical $\\sum hP\\Delta x(T_i-T_\\infty)={f(a['Q'], 2)}$ W; analytical $\\sqrt{{hPkA_c}}\\,\\theta_b\\tanh mL={f(a['Q_ana'], 2)}$ W.</p>"
             + note(f"<b>The assignment prints the fin solution with cos, not cosh.</b> That is a typo: a fin gives cosh. Using cos would make the analytical column {f(a['ana_cos_typo'][1], 2)}, {f(a['ana_cos_typo'][2], 2)} &hellip; which does not match the physics. Write cosh and say so.")))

# ============================================================ Unit 3: A2 Q3
ex = R["a2q3_explicit"]; ip = R["a2q3_implicit"]


def transient_table_m(d):
    xs = d["x"]; H = d["hist"]; An = d["ana"]
    head = ["node", "$x$ (m)"] + [f"step {s} ($t$={f(s * d['dt'], 1)} s)" for s in range(1, 5)]
    rows = [[i + 1, f(xs[i], 3)] + [f"{f(H[s][i], 2)} / <i>{f(An[s][i], 2)}</i>" for s in range(1, 5)] for i in range(5)]
    return table(head, rows)


S.append(sec("Unit 3: A2 Q3, unsteady FVM, fully explicit and fully implicit (same layout as MST-2 Q1(c) and April Q3c)",
             given(r"slab of width $2a$, $a=0.1$ m, $T_i=120$ °C, ambient 20 °C, $h=20$, $k=2$, $\rho=1000$, $c=20$; 4 CVs. No $\Delta t$ printed: I take $\Delta t=2.5$ s for both so one analytical column serves both.")
             + f"<p><b>Symmetry:</b> solve $0\\le x\\le a$, $\\Delta x=0.025$ m, 5 nodes, node 1 at the centre (insulated half CV), node 5 on the face (convective half CV). $\\alpha=k/\\rho c=10^{{-4}}$ m&sup2;/s, $Fo=\\alpha\\Delta t/\\Delta x^2={f(ex['Fo'], 2)}$, $Bi_{{\\Delta x}}=h\\Delta x/k={f(ex['Bi'], 2)}$.</p>"
             + r"<p><b>(i) Fully explicit:</b> interior $T_i^{n+1}=Fo(T_{i-1}+T_{i+1})+(1-2Fo)T_i$; node 1: $T_1^{n+1}=2Fo\,T_2+(1-2Fo)T_1$; node 5: $T_5^{n+1}=2Fo\,T_4+(1-2Fo(1+Bi))T_5+2Fo\,Bi\,T_\infty$. Stable if $2Fo(1+Bi)\le1$, so $\Delta t\le2.5$ s. </p>"
             + transient_table_m(ex)
             + r"<p><b>(ii) Fully implicit:</b> node 1: $(C^0/2+k/\Delta x)T_1-(k/\Delta x)T_2=(C^0/2)T_1^0$; interior: $(C^0+2k/\Delta x)T_i-(k/\Delta x)(T_{i-1}+T_{i+1})=C^0T_i^0$; node 5: $(C^0/2+k/\Delta x+h)T_5-(k/\Delta x)T_4=(C^0/2)T_5^0+hT_\infty$, with $C^0=\rho c\Delta x/\Delta t$.</p>"
             + transient_table_m(ip)
             + note("Each cell is numerical / <i>analytical</i> (series with $\\lambda_n\\tan\\lambda_n=ha/k=1$, 80 terms). "
                    "<b>Two conventions exist for the end node of an implicit FVM:</b> sir's 2026 slides use the half capacity $C^0/2$ (the one above, it reproduces his printed MST-2 numbers); the April 2025 solution uses the full $C^0$ at the end node (row $-T_5+3T_6=2T_6^0$). Follow the 2026 slides.")))

# ============================================================ Unit 4: A3 Q1, Q2
a = R["a3q1"]
S.append(sec("Unit 4: A3 Q1, convection-diffusion with generation, CDS, 4 CVs (same layout as MST-2 Q2(a) and April Q4b)",
             given(r"$L=0.6$ m, $u=0.4$, $\rho=1.1$, $\Gamma=0.08$, $T(0)=200$ °C, $dT/dx=0$ at $x=L$, $\dot q_G=40$ W/m&sup3;; CDS; 4 CVs.")
             + f"<p><b>Step III:</b> 5 nodes, $\\Delta x=0.6/4={f(a['dx'], 2)}$ m. $F=\\rho u={f(a['F'], 2)}$, $D=\\Gamma/\\Delta x={f(a['D'], 4)}$, $Pe=F/D={f(a['F'] / a['D'], 3)}<2$ so CDS is fine. "
               f"Interior: $C_{{AW}}=D+F/2={f(a['aW'], 4)}$, $C_{{AE}}=D-F/2={f(a['aE'], 4)}$, $C_{{AP}}={f(a['aW'] + a['aE'], 4)}$, $S_u=\\dot q_G\\Delta x={f(a['b'][1], 2)}$. "
               f"<b>Step IV:</b> $T_1=200$; node 5 (insulated half CV): $-(D+F/2)T_4+(D+F/2)T_5=\\dot q_G\\Delta x/2$, i.e. $-T_4+T_5={f(a['b'][4] / a['aW'], 4)}$.</p>"
             + mat(a["A"], a["b"], Tn(5))
             + table(["node", "$x$ (m)", "analytical", "numerical"], [[i + 1, f(x, 2), f(an, 2), f(t, 2)] for i, (x, an, t) in enumerate(zip(a["x"], a["ana"], a["T"]))])
             + note("The assignment's table lists $x=0,0.5,\\ldots,2.0$, which does not fit $L=0.6$ m: copy-paste from another problem. Use the 5 nodes above and say so.")))

a = R["a3q2"]
S.append(sec("Unit 4: A3 Q2, convection-diffusion with a heated inlet, UDS, 4 CVs (same layout as MST-2 Q2(b) and April Q4c)",
             given(r"$L=0.5$ m, $u=0.1$, $\rho=1$, $\Gamma=0.02$, heat flux $200$ W/m&sup2; at $x=0$, $T(L)=30$ °C; UDS; 4 CVs.")
             + f"<p><b>Step III:</b> 5 nodes, $\\Delta x={f(a['dx'], 3)}$ m, $F={f(a['F'], 2)}$, $D={f(a['D'], 2)}$. Interior (flow in $+x$): $C_{{AW}}=D+F={f(a['aW'], 2)}$, $C_{{AE}}=D={f(a['aE'], 2)}$, $C_{{AP}}={f(a['aW'] + a['aE'], 2)}$, $S_u=0$. "
               f"<b>Step IV:</b> node 1 (flux): $D(T_1-T_2)=q$, i.e. ${f(a['D'], 2)}\\,T_1-{f(a['D'], 2)}\\,T_2=200$; node 5: $T_5=30$.</p>"
             + mat(a["A"], a["b"], Tn(5))
             + table(["node", "$x$ (m)", "analytical", "numerical"], [[i + 1, f(x, 3), f(an, 1), f(t, 1)] for i, (x, an, t) in enumerate(zip(a["x"], a["ana"], a["T"]))])
             + note("The numerical column is far below the analytical one (about 47% at $x=0$). That is first-order upwind plus the first-order flux condition on a coarse grid with $\\Gamma$ this small: it is the same pattern as his printed MST answer (13217.5 against 22395). Do not &lsquo;fix&rsquo; it; one line saying UDS is first-order and adds false diffusion is enough.")))

# ============================================================ Unit 5: SIMPLE


def simple_block(title, given_txt, nodes, areas, d, uhat, u1, Pout, s, extra=""):
    n = len(areas); m = n - 1
    faces = list(range(1, n + 1))
    Pst = [0.0] * m + [Pout]
    body = given(given_txt)
    body += (r"<p><b>Step I:</b> GDE: $\dfrac{d}{dx}(\rho uA)=0$ and $\dfrac{d}{dx}(\rho u^2A)=-A\dfrac{dp}{dx}$. <b>Step II:</b> $u_1=" + num(u1) + r"$ m/s at the inlet, $P_{" + nodes[-1] + "}=" + num(Pout) + r"$ Pa at the outlet. "
             r"<b>Step III:</b> staggered grid, nodes " + ", ".join(nodes) + ", faces " + ", ".join(str(x) for x in faces) + ". "
             r"Discretised momentum (velocity correction): $u_i=u_i^*+d_i\,[P_{I-1}'-P_I']$. Discretised continuity (pressure correction): $[C_{AP}]P_I'=[C_{AE}]P_{I+1}'+[C_{AW}]P_{I-1}'+S_u$ with $C_{AW}=\rho A_wd_w$, $C_{AE}=\rho A_ed_e$, $C_{AP}=C_{AW}+C_{AE}$, $S_u=\rho A_wu_w^*-\rho A_eu_e^*$ ($d_1=0$ because $u_1$ is given, $P'_{" + nodes[-1] + r"}=0$ because $P$ is given).</p>")
    body += "<p><b>SIMPLE Step I:</b> guess $P^*=0$ at nodes " + ", ".join(nodes[:-1]) + " (as in his worked example). <b>SIMPLE Step II:</b> the guessed velocities in the question are the momentum-equation values, so $u_i^*=\\hat u_i+d_i[P^*_{I-1}-P^*_I]$:</p>"
    rows = []
    for i in range(1, n):
        rows.append([i + 1, num(uhat[i]), num(d[i]), f"{num(uhat[i])}+{num(d[i])}[{num(Pst[i - 1])}&minus;{num(Pst[i])}]", num(s["ustar"][i])])
    body += table(["face", "given $\\hat u_i$", "$d_i$", "calculation", "$u_i^*$ (m/s)"], rows)
    body += "<p><b>SIMPLE Step III, coefficient table:</b></p>"
    body += table(["node", "$C_{AW}$", "$C_{AE}$", "$C_{AP}$", "$S_u$"], [[nodes[r["node"] - 1], num(r["CAW"]), num(r["CAE"]), num(r["CAP"]), num(r["Su"])] for r in s["rows"]])
    body += mat(s["A"], s["b"], [f"P'_{nodes[i]}" for i in range(m)])
    body += "<p>Gauss elimination gives " + ", ".join(f"$P'_{{{nodes[i]}}}={f(v, 3)}$" for i, v in enumerate(s["Pprime"])) + " Pa.</p>"
    body += "<p><b>SIMPLE Step IV, update:</b> " + ", ".join(f"$P_{{{nodes[i]}}}=0+{f(v, 3)}={f(v, 3)}$ Pa" for i, v in enumerate(s["P"])) + "; "
    body += ", ".join(f"$u_{i + 1}={f(s['u'][i], 3)}$ m/s" for i in range(1, n)) + ".</p>"
    body += "<p><b>SIMPLE Step V, check:</b> $\\rho A_iu_i$ is " + ", ".join(f(x, 4) for x in s["mass"]) + " at faces 1 to " + str(n) + ": equal everywhere, so $b=0$ and the iteration has converged in one pass.</p>"
    body += table(["node", "pressure (Pa)", "face", "velocity (m/s)"],
                  [[nodes[i] if i < n else "", f(s["P"][i], 3) if i < m else num(Pout), faces[i], f(s["u"][i], 3)] for i in range(n)])
    return sec(title, body + extra)


s4 = R["a3q4"]; s5 = R["a3q5"]; s6 = R["a3q6"]
S.append(simple_block("Unit 5: A3 Q4, SIMPLE, constant-area duct, 3 nodes (same data as sir's Unit V example and April Q5(b))",
                      r"$u_1=15$ m/s, $P_C=10$ Pa, $d_2=2.5$, $d_3=7.5$, $\hat u_2=\hat u_3=5$ m/s, constant density, constant area (so $\rho A$ cancels).",
                      ["A", "B", "C"], [1, 1, 1], [0, 2.5, 7.5], [0, 5, 5], 15.0, 10.0, s4,
                      note("This is word for word his Unit V example and April 2025 Q5(b): $u_3^*=-70$, $P'_A=15.33$, $P'_B=11.33$, all $u=15$. "
                           "The assignment does not print the pressure guess; $P^*=0$ is what he uses in both. <b>Quick check you can do in the exam:</b> the final answer does not depend on the guess, because $u_i=\hat u_i+d_i(P_I-P_{I+1})$ must also satisfy continuity: here $15=5+2.5(P_A-P_B)$ and $15=5+7.5(P_B-10)$ give $P_B=11.33$, $P_A=15.33$. "
                           "The classmate's notebook gets $P_A=5.33$, $P_B=1.33$ for this problem: they used $P^*=0$ but skipped Step II, so their pressures are shifted by 10 Pa. Their $u=15$ is right, their pressures are not what sir's April 2025 solution prints.")))
alt = R["a3q5_d_other"]
S.append(simple_block("Unit 5: A3 Q5, SIMPLE, constant-area duct, 4 nodes (same data as April Q5(c))",
                      r"$u_1=10$ m/s, $P_D=0$ Pa, $\hat u_2=8$, $\hat u_3=11$, $\hat u_4=7$ m/s. <b>The assignment forgets to print $d$.</b> Sir's April 2025 solution of this exact problem uses $d_2=d_3=d_4=1.0$; I use that.",
                      ["A", "B", "C", "D"], [1, 1, 1, 1], [0, 1.0, 1.0, 1.0], [0, 8, 11, 7], 10.0, 0.0, s5,
                      note("April 2025 Q5(c) prints $P_A=4$, $P_B=2$, $P_C=3$, $u=10$: identical. If your paper gives other $d$ values, the velocities stay 10 m/s whatever $d$ is (continuity), and only the pressures change. "
                           "For $d_2=d_3=d_4=d$ the pressures are $P_A=P'_A=" + f(alt['0.5']['P'][0], 1) + "$ at $d=0.5$, $" + f(alt['2.0']['P'][0], 1) + "$ at $d=2$ (scale as $1/d$), "
                           "because $P'_C=3/d_4$, $P'_B=P'_C-1/d_3$, $P'_A=P'_B+2/d_2$.")))
S.append(simple_block("Unit 5: A3 Q6, SIMPLE, linearly tapering duct (the one new variant: areas enter the coefficients)",
                      r"$A_1=0.1$, $A_2=0.08$, $A_3=0.06$ m&sup2;, $u_1=5$ m/s, $P_C=50$ Pa, $d_2=1.5$, $d_3=2.0$, $\hat u_2=6$, $\hat u_3=7$ m/s. $A_4=0.04$ is the outlet area at C and is not needed (no continuity equation is written at C).",
                      ["A", "B", "C"], [0.1, 0.08, 0.06], [0, 1.5, 2.0], [0, 6, 7], 5.0, 50.0, s6,
                      note("Note $u_3^*=7+2.0\\,(0-50)=-93$: the outlet pressure of 50 Pa enters Step II, exactly as the 10 Pa did in A3 Q4. "
                           "Mass flow check: $A_1u_1=0.1\\times5=0.5=A_2u_2=0.08\\times6.25=A_3u_3=0.06\\times8.333$. Not in sir's example or April paper, so expect it only as a variant; the method is identical to Q4 with $A$ multiplying $d$ and $u^*$.")))

# ============================================================ appendix
q = R["a3q3"]
val = [["Q2(b) steady FDM, 5 nodes", "100, 125.075, 150.10, 175.075, 200", R["v_q2b"]["diff"]],
       ["Q2(c) transient FDM implicit, 1 step", "0, 146.4, 185.62, 196.07, 198.69, 198.69", R["v_q2c"]["diff"]],
       ["Q3(b) steady FVM", "100, 575, 800, 775, 500", R["v_q3b"]["diff"]],
       ["Q3(c) transient FVM (his full-capacity end node)", "0, 146.41, 185.64, 196.15, 198.95, 199.65", R["v_q3c"]["diff"]],
       ["Q4(b) CDS", "1, 0.992, 0.966, 0.892, 0.669, 0", R["v_q4b"]["diff"]],
       ["Q4(c) UDS", "1, 0.967, 0.903, 0.775, 0.516, 0", R["v_q4c"]["diff"]],
       ["Q5(b) SIMPLE", "P' 15.33, 11.33; u 15, 15, 15", R["v_q5b"]["diff"]],
       ["Q5(c) SIMPLE", "P 4, 2, 3; u 10 everywhere", R["v_q5c"]["diff"]]]
S.append(sec("Only if time: A3 Q3, QUICK scheme (not in sir's notes, not in the April paper)",
             given(r"$L=0.2$ m, $u=0.05$, $\rho=1$, $c_p=1000$, $k=0.025$, heating $500$ W/m&sup2; at $x=0$, $T(L)=320$ K; QUICK; 4 CVs.")
             + r"<p><b>Formulas (Versteeg, section 5.9, flow in $+x$):</b> $\phi_e=\tfrac68\phi_P+\tfrac38\phi_E-\tfrac18\phi_W$, $\phi_w=\tfrac68\phi_W+\tfrac38\phi_P-\tfrac18\phi_{WW}$. "
               r"Coefficients: $a_W=D_w+\tfrac68F_w+\tfrac18F_e$, $a_{WW}=-\tfrac18F_w$, $a_E=D_e-\tfrac38F_e$, $a_P=a_W+a_E+a_{WW}+(F_e-F_w)$. Next to the inlet there is no $\phi_{WW}$: use $\phi_{WW}=2\phi_W-\phi_P$, which turns that face into central differencing.</p>"
             + f"<p><b>With these numbers:</b> multiply the energy equation by $c_p$: $F=\\rho uc_p={f(q['F'], 0)}$, $D=k/\\Delta x={f(q['D'], 2)}$, so the cell Peclet number is {f(q['Pe_cell'], 0)}. At $Pe=100$ QUICK is unbounded: $a_E=D-\\tfrac38F<0$ and the solution oscillates wildly (my solve gives {', '.join(f(v, 0) for v in q['T'][:4])} K), and the analytical expression itself contains $e^{{400}}$. "
               "So the problem is degenerate as printed; if it appears, write the QUICK face formulas, the coefficient table with the sign of $a_E$, the matrix, and state that Pe &gt;&gt; 2 makes the result unphysical.</p>"))
S.append(sec("How I checked these numbers", "<p>Before using my solver on the assignments I made it reproduce the numbers printed in sir's April 2025 solution (his handwriting, largest difference from his printed values):</p>"
             + table(["problem", "his printed answer", "largest difference"], [[a_, b_, f(c_, 4)] for a_, b_, c_ in val])
             + "<p>The assignment-only problems (A1 Q2, A1 Q3, A2 Q1, A3 Q1, A3 Q2, A3 Q4 to Q6) have no printed answer from sir, so they were checked another way: continuity after the SIMPLE correction ($\\rho A u$ equal at every face), A2 Q1 equal to its analytical solution at every node, and the transient and convection solutions against the analytical expressions in each assignment.</p>"))

CSS = """body{font:13px/1.45 Georgia,serif;max-width:830px;margin:18px auto;padding:0 14px;color:#111}
h1{font-size:20px;margin:0 0 4px}h2{font-size:15px;margin:18px 0 6px;border-bottom:1px solid #999;padding-bottom:2px}
table{border-collapse:collapse;margin:6px 0}td,th{border:1px solid #bbb;padding:3px 8px;text-align:right}th{background:#f1f1f1}
.note{font-size:12px;color:#444;border-left:3px solid #c80;padding-left:8px}.top{background:#fff6e0;border:1px solid #c80;padding:6px 10px;margin:8px 0}
.given{font-size:12px;color:#333;background:#f6f6f6;padding:3px 8px}td:nth-child(2),td:first-child{text-align:left}
section{break-inside:avoid-page}@media print{body{margin:0}h2{margin-top:12px}}"""
HTML = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>ME46220 CFD exam pack</title><link rel='stylesheet' href='vendor/katex/katex.min.css'><style>" + CSS + "</style></head><body>"
        "<h1>ME46220 CFD end-sem pack: theory answers and the three assignments, solved in sir's layout</h1>" + "".join(S) +
        "<script src='vendor/katex/katex.min.js'></script><script src='vendor/katex/contrib/auto-render.min.js'></script>"
        "<script>renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});document.body.dataset.ready='1';</script></body></html>")
open(os.path.join(OUT, "exam-pack.html"), "w", encoding="utf-8").write(HTML)
print("wrote", os.path.join(OUT, "exam-pack.html"), len(HTML))
