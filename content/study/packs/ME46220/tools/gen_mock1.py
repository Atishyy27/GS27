"""Mock 1 WITH model answers (write-along practice), real paper shape: 5 units x (theory 7 + numerical 7) = 70.
New numbers; numericals solved with the solvers that reproduce Dr. Lodhi's printed answers (ref_lodhi.py / ref_assign.py),
Gauss elimination steps generated here and checked against numpy. Run: python -I tools/gen_mock1.py
"""
import time, pathlib, json
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BUILT = HERE.parent / "built"
LOGF = pathlib.Path.home() / "claude-logs" / f"gen_mock1-{time.strftime('%Y%m%d-%H%M%S')}.log"
def log(m):
    print(m); LOGF.open("a", encoding="utf-8").write(m + "\n")

ns = {}; exec((HERE / "ref_lodhi.py").read_text(encoding="utf-8").split("\nOUT = {}")[0], ns)
na = {}; exec((HERE / "ref_assign.py").read_text(encoding="utf-8").split("\nOUT = {}")[0], na)
fdm_implicit, fvm_fin, fvm_convdiff, simple_duct = ns["fdm_implicit"], ns["fvm_fin"], ns["fvm_convdiff"], na["simple_duct"]

def f(x, n=3):
    if abs(x - round(x)) < 1e-9: return str(int(round(x)))
    return f"{x:.{n}f}".rstrip("0").rstrip(".")

def gauss(A, b, names):
    """Forward elimination on a tridiagonal-ish system, returning printable steps; checked against numpy."""
    A = np.array(A, float); b = np.array(b, float); n = len(b); steps = []
    for i in range(1, n):
        if abs(A[i, i - 1]) < 1e-15: continue
        m = A[i, i - 1] / A[i - 1, i - 1]
        A[i] = A[i] - m * A[i - 1]; b[i] = b[i] - m * b[i - 1]
        terms = " ".join(f"{'+' if A[i,j] >= 0 else '-'} {f(abs(A[i,j]),4)} {names[j]}" for j in range(n) if abs(A[i, j]) > 1e-12)
        steps.append(f"R{i+1} - ({f(m,4)}) R{i}: {terms.lstrip('+ ')} = {f(b[i],4)}")
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - A[i, i + 1:] @ x[i + 1:]) / A[i, i]
    return steps, x

def eqrows(A, b, names):
    out = []
    for i in range(len(b)):
        t = " ".join(f"{'+' if A[i][j] >= 0 else '-'} {f(abs(A[i][j]),4)} {names[j]}" for j in range(len(b)) if abs(A[i][j]) > 1e-12)
        out.append(f"{t.lstrip('+ ')} = {f(b[i],4)}")
    return out

def tbl(head, rows):
    return "<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"

def pre(lines): return "<pre>" + "\n".join(lines) + "</pre>"
K = {}

# ---- U2(b): FDM transient, fully implicit, insulated left, fixed right (MST-1 Q4 type)
L2, N2, k2, rho2, c2, T02, TR2, dt2 = 0.004, 4, 0.5, 1000.0, 2500.0, 20.0, 200.0, 2.5
alpha2 = k2 / (rho2 * c2); dx2 = L2 / N2
Fo2, A2, H2 = fdm_implicit(L2, N2, alpha2, dt2, 1, T02, TR2)
b2 = H2[0].copy(); b2[0] = 0.0; b2[-1] = TR2
# unknowns T1..T4 (T5 = 200 known): reduce
Ar = A2[:4, :4].copy(); br = b2[:4].copy(); br[3] += Fo2 * TR2
st2, x2 = gauss(Ar, br, ["T1", "T2", "T3", "T4"])
assert np.allclose(x2, H2[1][:4], atol=1e-9)
K["u2"] = {"Fo": Fo2, "T": H2[1].tolist()}

# ---- U3(b): fin, FVM (MST-2 Q1(b) type), sir's P = 2 x breadth
L3, N3, k3, br3, th3, h3, Tb3, Ti3 = 0.04, 4, 40.0, 0.1, 0.002, 20.0, 150.0, 30.0
Ac3 = br3 * th3; P3 = 2 * br3
dx3, A3, b3, T3, Q3, Qc3 = fvm_fin(L3, N3, k3, Ac3, h3, P3, Tb3, Ti3)
st3, x3 = gauss(A3[1:, 1:], b3[1:] - A3[1:, 0] * Tb3, ["T2", "T3", "T4", "T5"])
assert np.allclose(x3, T3[1:], atol=1e-9)
K["u3"] = {"T": T3.tolist(), "Q": Q3}

# ---- U4(b): UDS, flux at inlet, fixed outlet (MST-2 Q2(b) type)
L4, N4, rho4, u4, G4, q4, To4 = 0.4, 4, 1.0, 0.2, 0.05, 20.0, 40.0
dx4, D4, F4, A4, b4, T4 = fvm_convdiff(L4, N4, rho4, u4, G4, "UDS", ("flux", q4), ("T", To4))
st4, x4 = gauss(A4[:4, :4], b4[:4] - A4[:4, 4] * To4, ["T1", "T2", "T3", "T4"])
assert np.allclose(x4, T4[:4], atol=1e-9)
K["u4"] = {"D": D4, "F": F4, "T": T4.tolist()}

# ---- U5(b): SIMPLE, tapering duct (A3 Q6 type)
Af, d5, uh5, u15, Po5 = [0.2, 0.15, 0.1], [0, 1.0, 1.5], [0, 5.0, 8.0], 3.0, 20.0
s5 = simple_duct(Af, d5, uh5, u15, Po5)
K["u5"] = s5
log(json.dumps(K, default=float))

# --------------------------------------------------------------------------- HTML
CSS = """body{font-family:Georgia,serif;font-size:13px;line-height:1.45;max-width:800px;margin:auto;color:#111}
h1{font-size:19px;text-align:center;margin:4px 0}h2{font-size:15px;margin:16px 0 4px;border-bottom:2px solid #333}
.q{background:#f1f1f1;border-left:4px solid #555;padding:5px 8px;margin:8px 0}.a{margin:4px 0 10px 6px}
table{border-collapse:collapse;margin:5px 0}td,th{border:1px solid #888;padding:2px 7px;text-align:center}
pre{font-family:Consolas,monospace;font-size:12px;white-space:pre-wrap;margin:3px 0}.m{float:right;font-weight:bold}
.tip{font-size:12px;color:#444;font-style:italic}"""

u2, u3, u4, u5 = K["u2"], K["u3"], K["u4"], K["u5"]
body = f"""<h1>ME46220 CFD: MOCK 1 WITH MODEL ANSWERS (write-along)</h1>
<p style="text-align:center;font-size:12px">Real paper shape: 5 questions, (a) theory 7 + (b) numerical 7 = 70. Read the question, try the first line yourself, then copy the model answer by hand. Grey box = question, below = what to write.</p>

<h2>Q1 (Unit 1)</h2>
<div class=q><span class=m>[7]</span>(a) Draw the basic structure of a computational fluid dynamics code using a flow chart and explain each block.</div>
<div class=a>{pre([
"   [ PRE-PROCESSOR ] --> [ SOLVER ] --> [ POST-PROCESSOR ]",
"",
"PRE-PROCESSOR (problem set-up)",
"  1. Define geometry and computational domain",
"  2. Grid / mesh generation (divide domain into cells / control volumes)",
"  3. Select physical models (laminar or turbulent, heat transfer, etc.)",
"  4. Define fluid and solid properties (rho, mu, k, c)",
"  5. Specify initial and boundary conditions",
"SOLVER (numerical solution)",
"  1. Integrate governing equations over each control volume",
"  2. Discretise: convert integral/differential equations to algebraic equations",
"     (choose schemes: CDS, UDS, QUICK; explicit/implicit)",
"  3. Pressure-velocity coupling (SIMPLE, SIMPLEC, PISO)",
"  4. Solve the algebraic system iteratively; set convergence criteria",
"POST-PROCESSOR (results)",
"  Domain and grid display, contour and vector plots, line / 2-D / 3-D surface",
"  plots, particle tracking, animation, export data for analysis."])}
<span class=tip>Draw the three boxes with arrows first (2 marks), then the bullets under each (5 marks).</span></div>
<div class=q><span class=m>[7]</span>(b) The equation x &part;&sup2;&phi;/&part;x&sup2; + 4 &part;&sup2;&phi;/&part;x&part;y + x &part;&sup2;&phi;/&part;y&sup2; = 0 holds in -3 &lt; x &lt; 3. Predict its mathematical behaviour in the region.</div>
<div class=a>{pre([
"Compare with A phi_xx + B phi_xy + C phi_yy + D phi_x + E phi_y + F phi = G",
"  A = x,  B = 4,  C = x",
"Characteristic equation: A (dy/dx)^2 - B (dy/dx) + C = 0",
"  dy/dx = [B +- sqrt(B^2 - 4AC)] / 2A",
"Discriminant  B^2 - 4AC = 16 - 4x^2 = 4(4 - x^2)",
"",
"Case 1: |x| < 2  (-2 < x < 2):  4 - x^2 > 0  -> B^2-4AC > 0 -> HYPERBOLIC",
"        two real characteristics.",
"Case 2: x = +-2:                 B^2-4AC = 0 -> PARABOLIC, one characteristic",
"        dy/dx = B/2A = 4/(2x) = +-1.",
"Case 3: 2 < |x| < 3:             B^2-4AC < 0 -> ELLIPTIC, no real characteristic.",
"(At x = 0: A = C = 0, equation is 4 phi_xy = 0, B^2-4AC = 16 > 0: hyperbolic;",
"  characteristics are the lines x = const and y = const.)",
"Result:  -3<x<-2 elliptic | x=-2 parabolic | -2<x<2 hyperbolic | x=2 parabolic | 2<x<3 elliptic"
])}</div>

<h2>Q2 (Unit 2)</h2>
<div class=q><span class=m>[7]</span>(a) Explain the accuracy of finite difference solutions on the basis of (i) consistency (ii) stability (iii) convergence.</div>
<div class=a>{pre([
"Accuracy = how close the numerical solution is to the exact solution of the PDE.",
"Errors: truncation error (dropped H.O.T. of the Taylor series) and round-off error.",
"",
"(i) CONSISTENCY: the finite difference equation tends to the original PDE as",
"    dx -> 0 and dt -> 0, i.e. the truncation error -> 0.",
"    e.g. central difference (phi_i+1 - 2phi_i + phi_i-1)/dx^2 = phi_xx + O(dx^2).",
"(ii) STABILITY: errors (round-off, initial errors) do not grow as the solution",
"    marches in time / iterates. Explicit FTCS for dT/dt = alpha T_xx is stable",
"    only if Fo = alpha dt/dx^2 <= 1/2 (conditionally stable); fully implicit is",
"    unconditionally stable. Check: all coefficients must stay positive.",
"(iii) CONVERGENCE: the numerical solution approaches the exact solution of the PDE",
"    as the grid is refined (dx, dt -> 0). Checked by a grid-independence study.",
"",
"LAX EQUIVALENCE THEOREM: for a well-posed linear initial-value problem, a",
"consistent scheme converges if and only if it is stable:",
"    CONSISTENCY + STABILITY  <=>  CONVERGENCE"])}</div>
<div class=q><span class=m>[7]</span>(b) One-dimensional transient conduction in a plane slab, &part;T/&part;t = &alpha; &part;&sup2;T/&part;x&sup2;, 0 &le; x &le; 4 mm. Initially T = 20 &deg;C. For t &gt; 0: dT/dx = 0 at x = 0 and T = 200 &deg;C at x = 4 mm. k = 0.5 W/mK, &rho; = 1000 kg/m&sup3;, c = 2500 J/kgK. Find the temperature distribution after the first time step using the FDM, FTCS fully implicit scheme. Take &Delta;x = 1 mm and &Delta;t = 2.5 s.</div>
<div class=a>{pre([
"GDE: dT/dt = alpha d2T/dx2.  BCs: dT/dx = 0 at x = 0; T = 200 C at x = 4 mm. IC: T = 20 C.",
"   WHY: GDE = energy balance on a thin slice: rate of heat stored = net heat conducted in.",
f"Step I: alpha = k/(rho c) = 0.5/(1000 x 2500) = {alpha2:.1e} m^2/s",
f"        N = L/dx = 4 divisions -> 5 nodes (x = 0, 1, 2, 3, 4 mm)",
f"        Fo = alpha dt / dx^2 = {alpha2:.1e} x 2.5 / (1e-3)^2 = {f(Fo2,3)}",
"Step II: fully implicit (theta = 1), central in space at the new level:",
"   WHY: FTCS = Forward difference in Time, Central difference in Space (Taylor series).",
"   WHY: Implicit = the space derivative is taken at the NEW time level, so neighbours are unknown",
"          together -> one matrix per time step, but stable for any dt. Explicit (old level) is",
"          direct but stable only if Fo <= 1/2.",
"   (T_i^(n+1) - T_i^n)/dt = alpha (T_i-1^(n+1) - 2T_i^(n+1) + T_i+1^(n+1))/dx^2",
f"   => -Fo T_i-1^(n+1) + (1 + 2Fo) T_i^(n+1) - Fo T_i+1^(n+1) = T_i^n",
f"   => -{f(Fo2)} T_i-1 + {f(1+2*Fo2)} T_i - {f(Fo2)} T_i+1 = T_i^n   (unconditionally stable)",
"Step III: boundary rows",
"   WHY: insulated = no heat crosses, so slope dT/dx = 0; first-order difference gives T1 = T2.",
"   Node 1 (insulated, first-order one-sided): (T2 - T1)/dx = 0  =>  T1 - T2 = 0",
"   Node 5: T5 = 200",
"Step IV: system for the first step (T^n = 20 everywhere inside):",
*["   " + r for r in eqrows(Ar, br, ["T1", "T2", "T3", "T4"])],
"   (node-4 row: the known Fo x T5 = " + f(Fo2 * TR2) + " moved to the right side)",
"Step V: Gauss elimination (forward elimination):",
"   WHY: direct method: forward elimination makes the matrix upper triangular, back substitution solves it.",
*["   " + s for s in st2],
"   back substitution gives:"])}
{tbl(['Node','1','2','3','4','5'], [['x (mm)','0','1','2','3','4'], ['T after 1 step (&deg;C)']+[f(t,2) for t in u2['T']]])}
{pre(["CHECK (write it): after one step heat has entered only near the hot face; far nodes barely moved,", "and T1 = T2 because the left face is insulated."])}</div>

<h2>Q3 (Unit 3)</h2>
<div class=q><span class=m>[7]</span>(a) Explain the general solution procedure of the finite volume method for a diffusion problem.</div>
<div class=a>{pre([
"GDE (1-D steady diffusion with source): d/dx(k dphi/dx) + S = 0",
"STEP I  Grid generation: divide the domain into N control volumes; nodes on the",
"        boundaries, dx = L/N, faces w and e midway between nodes; boundary",
"        nodes own a half CV (dx/2).          W ---w--- P ---e--- E",
"STEP II Integrate the GDE over the CV of node P (from w to e):",
"        (k A dphi/dx)_e - (k A dphi/dx)_w + S_bar dV = 0",
"STEP III Approximate face gradients with a piecewise-linear profile:",
"        (dphi/dx)_e = (phi_E - phi_P)/dx_PE,   (dphi/dx)_w = (phi_P - phi_W)/dx_WP",
"        Linearise the source: S_bar dV = S_u + S_p phi_P",
"STEP IV Discretised equation:  a_P phi_P = a_W phi_W + a_E phi_E + S_u",
"        a_W = k_w A_w/dx_WP,  a_E = k_e A_e/dx_PE,  a_P = a_W + a_E - S_p",
"        Write it for every node; boundary nodes get the BC (fixed value, flux,",
"        convection) through S_u and S_p.",
"STEP V  Assemble [A][phi] = [S_u] (tridiagonal) and solve: Gauss elimination",
"        (forward elimination + back substitution) or TDMA / Gauss-Seidel.",
"Draw the 3-node sketch with w, e faces and dx labels: it carries marks."])}</div>
<div class=q><span class=m>[7]</span>(b) A rectangular aluminium fin, length 4 cm, thickness 2 mm, breadth 10 cm, is attached to a wall at 150 &deg;C. Ambient 30 &deg;C, h = 20 W/m&sup2;K, k = 40 W/mK, tip insulated. Find the steady temperature distribution using FVM with 4 equal control volumes (take perimeter P = 2 x breadth) and the heat loss from the fin.</div>
<div class=a>{pre([
"GDE: d/dx(k Ac dT/dx) - h P (T - T_inf) = 0.  BC: T(0) = 150 C; dT/dx = 0 at tip.",
"   WHY: GDE = energy balance on a fin slice: conduction in - conduction out = heat lost by convection from its surface.",
f"Step I: dx = 0.04/4 = {f(dx3)} m, 5 nodes. Ac = 0.1 x 0.002 = {Ac3:.0e} m^2, P = 2 x 0.1 = {f(P3)} m",
f"   k Ac/dx = 40 x 2e-4 / 0.01 = {f(k3*Ac3/dx3)},   h P dx = 20 x 0.2 x 0.01 = {f(h3*P3*dx3)}",
"Step II/III coefficient table (interior: a_W = a_E = k Ac/dx, S_p = -hP dx, S_u = hP dx T_inf;",
"   tip node: half CV, a_E = 0, S_p = -hP dx/2, S_u = hP dx/2 T_inf):",
"   WHY: integrate over each CV; face gradients from a linear profile between nodes; convection acts",
"   like a source -hP(T - T_inf)dx, its T part goes into a_P. Boundary node owns only half a CV (dx/2);",
"   insulated tip = no conduction out, so a_E = 0."])}
{tbl(['Node','a_W','a_E','a_P','S_u'], [['1','-','-','1 (T1 = 150)','150']] + [[str(i+1), f(-A3[i,i-1],4), f(-A3[i,i+1],4) if i < 4 else '0', f(A3[i,i],4), f(b3[i],4)] for i in range(1,5)])}
{pre(["Step IV: system (T1 = 150 substituted into node 2):", *["   " + r for r in eqrows(A3[1:,1:], b3[1:] - A3[1:,0]*Tb3, ["T2","T3","T4","T5"])],
"Step V: Gauss elimination:", *["   " + s for s in st3], "   back substitution:"])}
{tbl(['Node','1','2','3','4','5'], [['x (cm)','0','1','2','3','4'], ['T (&deg;C)']+[f(t,3) for t in u3['T']]])}
{pre([f"Heat loss Q = sum over CVs of h P dx_cv (T - T_inf) (half CVs at the two ends) = {f(u3['Q'],3)} W", "CHECK (write it): T falls along the fin and flattens at the tip (zero slope); all heat conducted in at the base leaves by convection."])}</div>

<h2>Q4 (Unit 4)</h2>
<div class=q><span class=m>[7]</span>(a) Explain the assessment of the central differencing scheme for convection-diffusion problems on the basis of the properties of discretisation schemes.</div>
<div class=a>{pre([
"CDS: phi_e = (phi_P + phi_E)/2,  phi_w = (phi_W + phi_P)/2",
"   a_W = D_w + F_w/2,  a_E = D_e - F_e/2,  a_P = a_W + a_E + (F_e - F_w)",
"1. CONSERVATIVENESS: the flux through a common face is written with the same",
"   expression for both neighbouring CVs, so what leaves one CV enters the next.",
"   CDS is conservative.",
"2. BOUNDEDNESS: needs all coefficients positive and a_P >= sum a_nb (Scarborough).",
"   a_E = D - F/2 < 0 when Pe = F/D > 2  -> CDS is bounded only for Pe <= 2;",
"   for Pe > 2 the solution shows wiggles (unphysical over/undershoots).",
"3. TRANSPORTIVENESS: the scheme should give more weight to the upstream node as",
"   Pe grows. CDS always weights upstream and downstream equally (1/2, 1/2),",
"   so it does NOT recognise flow direction -> not transportive at high Pe.",
"4. ACCURACY: Taylor series error O(dx^2) -> second-order accurate.",
"CONCLUSION: CDS is conservative and accurate but usable only for Pe <= 2",
"(low velocity or fine grid). For Pe > 2 use upwind / hybrid / QUICK."])}</div>
<div class=q><span class=m>[7]</span>(b) Air flows over a flat plate of length 0.4 m at a uniform velocity 0.2 m/s. The leading edge (x = 0) receives a constant heat flux of 20 W/m&sup2; and the trailing edge (x = 0.4 m) is held at 40 &deg;C. &rho; = 1.0 kg/m&sup3;, &Gamma; = 0.05 kg/m.s. Find the steady temperature distribution using FVM with UDS and 4 equal control volumes.</div>
<div class=a>{pre([
"GDE: d/dx(rho u T) = d/dx(Gamma dT/dx).  BC: heat flux 20 W/m^2 at x = 0; T = 40 C at x = 0.4 m.",
"   WHY: GDE = convection (flow carries T) balanced by diffusion (conduction spreads T).",
"   WHY: F = rho u: strength of carrying; D = Gamma/dx: strength of spreading; Pe = F/D compares them.",
f"Step I: dx = 0.4/4 = {f(dx4)} m, 5 nodes. F = rho u = {f(F4)},  D = Gamma/dx = {f(D4)},  Pe = F/D = {f(F4/D4)}",
"Step II: UDS (F > 0, flow in +x): phi_e = phi_P, phi_w = phi_W",
"   WHY: flow brings information from upstream, so the face takes the upstream node value;",
"          all coefficients stay positive -> bounded at any Pe (first-order accurate).",
f"   interior: a_W = D + F = {f(D4+F4)},  a_E = D = {f(D4)},  a_P = a_W + a_E = {f(2*D4+F4)}",
"Step III boundary rows:",
f"   Node 1 (conducted heat flux q enters at x = 0): D (T1 - T2) = q  =>  {f(D4)} T1 - {f(D4)} T2 = 20",
"   Node 5: T5 = 40",
"Step IV: system:", *["   " + r for r in eqrows(A4[:4,:4], b4[:4] - A4[:4,4]*To4, ["T1","T2","T3","T4"])],
"Step V: Gauss elimination:", *["   " + s for s in st4], "   back substitution:"])}
{tbl(['Node','1','2','3','4','5'], [['x (m)','0','0.1','0.2','0.3','0.4'], ['T (&deg;C)']+[f(t,2) for t in u4['T']]])}
<pre>CHECK (write it): every interior row has a_P = a_W + a_E; T falls toward the cooled outlet;
the heated inlet is hottest because the flux enters where the flow has not yet carried heat away.</pre></div>

<h2>Q5 (Unit 5)</h2>
<div class=q><span class=m>[7]</span>(a) Draw the general solution methodology of the SIMPLE algorithm for pressure-velocity coupling in steady flow using a flow chart.</div>
<div class=a>{pre([
"SIMPLE = Semi-Implicit Method for Pressure-Linked Equations (Patankar & Spalding, 1972)",
"           START",
"             |",
"  [1] Guess pressure field P*  (and u*, v*, phi*)",
"             |",
"  [2] Solve discretised momentum equations -> u*, v*",
"      a_e u*_e = sum a_nb u*_nb + (P*_P - P*_E) A_e + b",
"             |",
"  [3] Solve pressure-correction equation -> P'",
"      a_P P'_P = a_E P'_E + a_W P'_W + b'   (b' = mass imbalance of u*)",
"             |",
"  [4] Correct pressure and velocities:",
"      P = P* + alpha_P P'      u_e = u*_e + d_e (P'_P - P'_E),  d_e = A_e/a_e",
"             |",
"  [5] Solve other transport equations (T, k, epsilon) if needed",
"             |",
"  [6] Converged? (b' -> 0, residuals small) --NO--> set P* = P, u* = u, go to [2]",
"             | YES",
"           STOP",
"Notes: staggered grid (u at faces, P at nodes) avoids checkerboard pressure;",
"sum a_nb u'_nb is dropped (that is the 'semi-implicit' approximation, it",
"over-predicts P', so under-relax: P_new = P* + alpha_P P', 0 < alpha_P < 1)."])}</div>
<div class=q><span class=m>[7]</span>(b) Steady flow of a constant-density fluid through a linearly tapering duct: face areas A<sub>1</sub> = 0.2, A<sub>2</sub> = 0.15, A<sub>3</sub> = 0.1 m&sup2;; u<sub>1</sub> = 3 m/s at the inlet face; P<sub>C</sub> = 20 Pa at the outlet node. Layout: face 1 | node A | face 2 | node B | face 3 | node C. Find the corrected pressure at A and B and velocity at faces 2 and 3 by SIMPLE. d<sub>2</sub> = 1.0, d<sub>3</sub> = 1.5; guessed u<sub>2</sub>* = 5 m/s, u<sub>3</sub>* = 8 m/s; P* = 0 at A, B. (Guessed values are before the pressure term: u<sub>i</sub>* = u<sub>i</sub>(given) + d<sub>i</sub>(P*<sub>I-1</sub> - P*<sub>I</sub>).)</div>
<div class=a>{pre([
"GDE: d(rho u A)/dx = 0;  momentum gives u_i = u_i* + d_i (P'_I-1 - P'_I)",
"   WHY: there is no separate equation for pressure; pressure is whatever makes the velocities satisfy",
"          continuity. So: guess P*, get u*, measure the mass imbalance b, solve P' that removes it, correct u and P.",
"   WHY: Staggered grid: u at faces, P at nodes, so the pressure difference sits right across each velocity.",
"Step I: starred velocities with P* (P*_A = P*_B = 0, P_C = 20):",
f"   u2* = 5 + 1.0 (0 - 0) = {f(u5['ustar'][1])} m/s,   u3* = 8 + 1.5 (0 - 20) = {f(u5['ustar'][2])} m/s",
"Step II: pressure-correction equation from continuity at each node:",
"   (A u)_w - (A u)_e = 0 with u = u* + d (P'_up - P'_down)",
"   => a_P P'_P = a_W P'_W + a_E P'_E + b,  a_W = A_w d_w,  a_E = A_e d_e,",
"      b = (A u*)_w - (A u*)_e.  Inlet face velocity is fixed so d_1 = 0; P'_C = 0."])}
{tbl(['Node','a_W','a_E','a_P','b'], [[chr(64+r['node']), f(r['CAW'],4), f(r['CAE'],4), f(r['CAP'],4), f(r['Su'],4)] for r in u5['rows']])}
{pre(["Step III: solve:", *["   " + r for r in eqrows(u5['A'], u5['b'], ["P'A","P'B"])],
f"   P'A = {f(u5['Pprime'][0],4)},  P'B = {f(u5['Pprime'][1],4)}",
f"Step IV: P = P* + P':  P_A = {f(u5['P'][0],4)} Pa,  P_B = {f(u5['P'][1],4)} Pa,  P_C = 20 Pa",
f"   u2 = u2* + d2 (P'A - P'B) = {f(u5['u'][1],4)} m/s,   u3 = u3* + d3 (P'B - P'C) = {f(u5['u'][2],4)} m/s",
f"Check continuity (rho constant): A u = {', '.join(f(m,4) for m in u5['mass'])}  (all equal -> satisfied)"])}</div>
"""
(BUILT / "mock1.html").write_text(f"<!doctype html><meta charset=utf-8><title>CFD mock 1</title><style>{CSS}</style><body>{body}</body>", encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    exe = str(next((pathlib.Path.home() / "AppData/Local/ms-playwright").glob("chromium-*/chrome-win64/chrome.exe")))
    b = p.chromium.launch(executable_path=exe, args=["--password-store=basic", "--mute-audio"])
    pg = b.new_page(); pg.goto((BUILT / "mock1.html").as_uri())
    pg.pdf(path=str(BUILT / "ME46220_mock1_with_answers.pdf"), format="A4", margin={"top": "10mm", "bottom": "10mm", "left": "10mm", "right": "10mm"})
    b.close()
log(f"wrote {BUILT / 'ME46220_mock1_with_answers.pdf'}")
log("PASS")
