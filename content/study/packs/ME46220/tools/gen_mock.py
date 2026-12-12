"""Blind mock for the CFD end-sem (9 Dec 2026). Numbers changed from the assignment / MST / April 2025 types.
Answer key comes from the solvers in ref_assign.py that reproduce Dr. Lodhi's printed numbers (validated there),
plus an independent hand-style recomputation here for every numerical (asserts must agree).
Run: python -I tools/gen_mock.py   -> built/ME46220_mock_paper.pdf, built/ME46220_mock_key.pdf, logs to ~/claude-logs.
"""
import os, sys, time, pathlib, html, json
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BUILT = HERE.parent / "built"
LOGF = pathlib.Path.home() / "claude-logs" / f"gen_mock-{time.strftime('%Y%m%d-%H%M%S')}.log"
LOGF.parent.mkdir(exist_ok=True)
def log(m):
    print(m); LOGF.open("a", encoding="utf-8").write(m + "\n")

# pull only the function defs from ref_assign.py (its module body runs validations and writes files)
src = (HERE / "ref_assign.py").read_text(encoding="utf-8")
ns = {}
exec(src.split("\nOUT = {}")[0], ns)
fdm_steady, fvm_unsteady, simple_duct = ns["fdm_steady"], ns["fvm_unsteady"], ns["simple_duct"]
import importlib.util
lsrc = (HERE / "ref_lodhi.py").read_text(encoding="utf-8")
lns = {}
exec(lsrc.split("\nOUT = {}")[0], lns)
fvm_convdiff = lns["fvm_convdiff"]

def f(x, n=3): return f"{x:.{n}f}".rstrip("0").rstrip(".") if abs(x - round(x)) > 1e-9 else str(int(round(x)))
KEY = {}

# ---------------- Q1 U1: classification ----------------
# phi_xx + 2 phi_xy + y phi_yy = 0, -2 <= y <= 2  -> A=1, B=2, C=y, B^2-4AC = 4 - 4y
KEY["q1"] = "A = 1, B = 2, C = y, so B^2 - 4AC = 4 - 4y. y < 1: positive, HYPERBOLIC (-2 <= y < 1). y = 1: zero, PARABOLIC (the line y = 1). y > 1: negative, ELLIPTIC (1 < y <= 2). Characteristics: dy/dx = [B +- sqrt(B^2-4AC)]/(2A) = 1 +- sqrt(1-y): two real for y<1, one (dy/dx = 1) at y=1, none real for y>1."

# ---------------- Q2 U2: FDM steady, T-dependent source, flux end ----------------
L2, N2, k2, q0, beta, TL, qR = 0.4, 4, 2.0, 800.0, -4.0, 100.0, 500.0
_, A2, b2, T2 = fdm_steady(L2, N2, k2, q0, beta, TL, flux_right_into=qR)
dx2 = L2 / N2
# independent: interior -T(i-1) + (2 + 4 dx^2/k) T(i) - T(i+1) = 800 dx^2/k ; last: T5 - T4 = q dx / k
eps = -beta * dx2**2 / k2; s = q0 * dx2**2 / k2
M = np.zeros((5, 5)); r = np.zeros(5); M[0, 0] = 1; r[0] = TL
for i in range(1, 4): M[i, i-1] = -1; M[i, i] = 2 + eps; M[i, i+1] = -1; r[i] = s
M[4, 3] = -1; M[4, 4] = 1; r[4] = qR * dx2 / k2
assert np.allclose(np.linalg.solve(M, r), T2, atol=1e-9)
KEY["q2"] = {"dx": dx2, "eps": eps, "Su": s, "last_rhs": qR * dx2 / k2, "T": T2.tolist(), "q_left": float(-k2 * (T2[1] - T2[0]) / dx2)}

# ---------------- Q3 U3: FVM transient, explicit, convective slab (half domain) ----------------
a3, N3, k3, rho3, c3, h3, Tinf3, Ti3 = 0.08, 4, 2.5, 1200.0, 25.0, 25.0, 30.0, 150.0
dx3 = a3 / N3; alpha3 = k3 / (rho3 * c3); Bi3 = h3 * dx3 / k3
dtmax = dx3**2 / (2 * alpha3 * (1 + Bi3))
dt3 = 1.5
assert dt3 <= dtmax + 1e-12
_, Fo3, Bi3b, H3 = fvm_unsteady(a3, N3, k3, rho3, c3, h3, Tinf3, Ti3, dt3, 2, "explicit")
# independent: plain CV energy balance per node
T = np.full(5, Ti3); hist = [T.copy()]; cap = rho3 * c3 * dx3 / dt3
for _ in range(2):
    Tn = T.copy()
    Tn[0] = T[0] + (k3 / dx3 * (T[1] - T[0])) / (cap / 2)
    for i in range(1, 4): Tn[i] = T[i] + (k3 / dx3 * (T[i-1] - 2*T[i] + T[i+1])) / cap
    Tn[4] = T[4] + (k3 / dx3 * (T[3] - T[4]) + h3 * (Tinf3 - T[4])) / (cap / 2)
    T = Tn; hist.append(T.copy())
assert np.allclose(np.array(hist), H3, atol=1e-9)
KEY["q3"] = {"dx": dx3, "alpha": alpha3, "Fo": Fo3, "Bi": Bi3, "dt_max": dtmax, "dt": dt3, "hist": H3.tolist()}

# ---------------- Q4 U4: CDS, source, fixed inlet, insulated outlet ----------------
L4, N4, rho4, u4, G4, S4, Tin4 = 0.4, 4, 1.2, 0.5, 0.1, 50.0, 150.0
dx4, D4, F4, A4, b4, T4 = fvm_convdiff(L4, N4, rho4, u4, G4, "CDS", ("T", Tin4), ("insulated",), S=S4)
aW, aE = D4 + F4 / 2, D4 - F4 / 2
M = np.zeros((5, 5)); r = np.zeros(5); M[0, 0] = 1; r[0] = Tin4
for i in range(1, 4): M[i, i-1] = -aW; M[i, i] = aW + aE; M[i, i+1] = -aE; r[i] = S4 * dx4
M[4, 3] = -(D4 + F4/2); M[4, 4] = D4 + F4/2; r[4] = S4 * dx4 / 2
assert np.allclose(np.linalg.solve(M, r), T4, atol=1e-9)
KEY["q4"] = {"dx": dx4, "F": F4, "D": D4, "Pe": F4 / D4, "CAW": aW, "CAE": aE, "CAP": aW + aE, "Su": S4 * dx4,
             "last": {"CAW": D4 + F4/2, "CAP": D4 + F4/2, "Su": S4 * dx4 / 2}, "T": T4.tolist()}

# ---------------- Q5 U5: SIMPLE, constant area, nodes A,B,C unknown, D given ----------------
u1, PD, dd, us = 10.0, 5.0, [0, 1.5, 2.0, 2.5], [0, 9.0, 13.0, 8.0]
s5 = simple_duct([1, 1, 1, 1], dd, us, u1, PD)
# independent: P' system from continuity with u* = given guesses (P* = 0 at A,B,C, P_D given)
ust = [u1, us[1] + dd[1]*(0-0), us[2] + dd[2]*(0-0), us[3] + dd[3]*(0-PD)]
M = np.array([[dd[1], -dd[1], 0], [-dd[1], dd[1]+dd[2], -dd[2]], [0, -dd[2], dd[2]+dd[3]]])
r = np.array([ust[0]-ust[1], ust[1]-ust[2], ust[2]-ust[3]])
Pp = np.linalg.solve(M, r)
assert np.allclose(Pp, s5["Pprime"], atol=1e-9) and np.allclose(ust, s5["ustar"], atol=1e-9)
KEY["q5"] = s5
log(json.dumps(KEY, indent=1, default=float))

# ---------------- render ----------------
CSS = """body{font-family:Georgia,serif;font-size:13.5px;line-height:1.5;max-width:780px;margin:auto;color:#111}
h1{font-size:19px;text-align:center;margin:4px 0}h2{font-size:15px;margin:14px 0 4px;border-bottom:1px solid #999}
.meta{text-align:center;font-size:12.5px}table{border-collapse:collapse;margin:6px 0}td,th{border:1px solid #888;padding:2px 7px;text-align:center}
.q{margin:8px 0}.why{background:#eef5ff;padding:4px 7px;font-size:12.5px}.m{float:right;font-weight:bold}pre{font-family:Consolas,monospace;font-size:12.5px;white-space:pre-wrap}"""
def page(title, body): return f"<!doctype html><meta charset=utf-8><title>{title}</title><style>{CSS}</style><body>{body}</body>"

paper = f"""<h1>ME46220 Computational Fluid Dynamics: BLIND MOCK</h1>
<div class=meta>Time: 90 minutes &nbsp;|&nbsp; Max marks: 49 &nbsp;|&nbsp; No choices. Notes, PDFs and phone closed. Use Dr. Lodhi's method: nodes on the boundaries, N divisions give N+1 nodes, half control volume at boundary nodes, Gauss elimination where a system appears.<br>Suggested pace: ~14 min per numerical, ~10 min per theory.</div>
<h2>Part A: Numericals (5 x 7 = 35)</h2>
<div class=q><span class=m>[7]</span><b>Q1 (Unit 1).</b> A two-dimensional second-order PDE is given by: d2phi/dx2 + 2 d2phi/dxdy + y d2phi/dy2 = 0, in the region -2 &le; y &le; 2. Predict the mathematical behaviour (elliptic, parabolic or hyperbolic) of this equation in the region, and state where each type occurs. Also find the slopes dy/dx of the characteristic lines.</div>
<div class=q><span class=m>[7]</span><b>Q2 (Unit 2).</b> Consider one-dimensional steady-state heat conduction in a plane slab of length 40 cm with internal heat generation of (800 - 4T) W/m<sup>3</sup>, governed by k d2T/dx2 + q<sub>G</sub> = 0. The left end (x = 0) is maintained at 100 &deg;C and the right end (x = 40 cm) is heated by a heater supplying a heat flux of 500 W/m<sup>2</sup> into the slab. Take k = 2 W/m&deg;C. Determine the steady-state temperature distribution using the finite difference method with 4 equal divisions (5 nodes), and the heat flux at x = 0 (q = -k dT/dx, positive in +x). Use first-order one-sided differences at the flux end and at x = 0.</div>
<div class=q><span class=m>[7]</span><b>Q3 (Unit 3).</b> A plane slab of width 2a is initially at 150 &deg;C. At t &gt; 0 both sides are exposed to ambient air at 30 &deg;C with h = 25 W/m<sup>2</sup>&deg;C. Take a = 0.08 m, k = 2.5 W/mK, &rho; = 1200 kg/m<sup>3</sup>, c = 25 J/kgK. Using the finite volume method with the FTCS fully explicit scheme and 4 equally spaced control volumes on the half slab (0 &le; x &le; a): (x = 0 is the zero-flux mid-plane) (i) find the maximum stable time step for all nodes; (ii) taking &Delta;t = 1.5 s, calculate the temperature distribution after the first two time steps.</div>
<div class=q><span class=m>[7]</span><b>Q4 (Unit 4).</b> Air flows over a heated plate of length 0.4 m at a uniform velocity of 0.5 m/s. The leading edge (x = 0) is held at 150 &deg;C and the trailing edge (x = 0.4 m) is insulated. The transport is governed by d(&rho;uT)/dx = d/dx(&Gamma; dT/dx) + S with a uniform source S = 50 W/m<sup>3</sup>. Take &rho; = 1.2 kg/m<sup>3</sup> and &Gamma; = 0.1 kg/m.s. Check whether the central differencing scheme is admissible, then calculate the steady-state temperature distribution using FVM with CDS and 4 equally spaced control volumes.</div>
<div class=q><span class=m>[7]</span><b>Q5 (Unit 5).</b> One-dimensional steady flow of a constant-density fluid through a duct of constant cross-section is governed by d(&rho;u)/dx = 0 and d(&rho;uu)/dx = -dP/dx, with u<sub>1</sub> = 10 m/s at the inlet face and P<sub>D</sub> = 5 Pa at the outlet node. The discretised momentum and pressure-correction equations are u<sub>i</sub> = u<sub>i</sub>* + d<sub>i</sub>[P'<sub>I</sub> - P'<sub>I+1</sub>] and [C<sub>AP</sub>]P'<sub>P</sub> = [C<sub>AE</sub>]P'<sub>E</sub> + [C<sub>AW</sub>]P'<sub>W</sub> + S<sub>u</sub>. Layout: inlet face 1 | node A | face 2 | node B | face 3 | node C | face 4 | node D (outlet, P'<sub>D</sub> = 0). Determine the corrected pressure at nodes A, B and C and the velocity at faces 2, 3 and 4 using the SIMPLE algorithm. Take d<sub>2</sub> = 1.5, d<sub>3</sub> = 2.0, d<sub>4</sub> = 2.5, and the initial guessed velocities u<sub>2</sub>* = 9 m/s, u<sub>3</sub>* = 13 m/s, u<sub>4</sub>* = 8 m/s (these are the momentum values before the pressure term; pressure guess P* = 0 at A, B, C, so u<sub>i</sub>* = u<sub>i</sub>(given) + d<sub>i</sub>(P*<sub>I-1</sub> - P*<sub>I</sub>)).</div>
<h2>Part B: Theory (2 x 7 = 14)</h2>
<div class=q><span class=m>[7]</span><b>Q6 (Unit 2).</b> Derive the forward, backward and central difference approximations of the first derivative, and the central approximation of the second derivative, from Taylor series. State the order of the truncation error of each.</div>
<div class=q><span class=m>[7]</span><b>Q7 (Unit 4).</b> Explain the assessment of the central differencing scheme for convection-diffusion problems on the basis of conservativeness, boundedness, transportiveness and accuracy.</div>
<p style="text-align:center;margin-top:18px">*** After 90 min: mark yourself with ME46220_mock_key.pdf. Do not open it before. ***</p>"""

def tbl(head, rows): return "<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
q2, q3, q4, q5 = KEY["q2"], KEY["q3"], KEY["q4"], KEY["q5"]
key = f"""<h1>BLIND MOCK: ANSWER KEY</h1><div class=meta>Numbers computed by solvers that reproduce Dr. Lodhi's printed answers, each re-checked independently twice. Mark: method/table 3, numbers 3, final answer stated 1.</div>
<h2>Q1</h2><p>{html.escape(KEY['q1'])}</p>
<p class=why><b>Why:</b> the type decides how information travels: elliptic (steady, every point feels every other), parabolic (marches in one direction, e.g. time), hyperbolic (along characteristics, waves).</p><h2>Q2 (FDM)</h2><p>dx = {f(q2['dx'])} m. Interior node: k(T<sub>i-1</sub> - 2T<sub>i</sub> + T<sub>i+1</sub>)/dx&sup2; + 800 - 4T<sub>i</sub> = 0 &rArr; -T<sub>i-1</sub> + (2 + 4dx&sup2;/k)T<sub>i</sub> - T<sub>i+1</sub> = 800dx&sup2;/k, i.e. -T<sub>i-1</sub> + {f(2+q2['eps'],3)} T<sub>i</sub> - T<sub>i+1</sub> = {f(q2['Su'])}.
Node 1: T<sub>1</sub> = 100. Node 5 (flux 500 W/m&sup2; entering at x = L, first order, sir's way): k(T<sub>5</sub> - T<sub>4</sub>)/dx = 500 &rArr; T<sub>5</sub> - T<sub>4</sub> = {f(q2['last_rhs'])}.</p>
{tbl(['Node','1','2','3','4','5'], [['x (m)']+[f(i*q2['dx'],2) for i in range(5)], ['T (&deg;C)']+[f(t,2) for t in q2['T']]])}
<p>Heat flux at x = 0: q = -k(T<sub>2</sub> - T<sub>1</sub>)/dx = {f(q2['q_left'],1)} W/m&sup2; (negative sign = heat leaves through the left face).</p>
<p class=why><b>Why:</b> the GDE is an energy balance on a slice (conduction in - out + generation = 0); the central difference replaces d2T/dx2 by neighbour values (Taylor, error O(dx&sup2;)); the flux end uses a one-sided difference because there is no node beyond it. Check: with generation the profile curves upward; T rises toward the heated end.</p><h2>Q3 (FVM explicit)</h2><p>dx = {f(q3['dx'])} m, &alpha; = k/&rho;c = {q3['alpha']:.3e} m&sup2;/s, Bi = h dx/k = {f(q3['Bi'],3)}. Boundary node (convection, half CV) is the strictest: 1 - 2Fo(1 + Bi) &ge; 0 &rArr; &Delta;t &le; dx&sup2;/(2&alpha;(1+Bi)) = <b>{f(q3['dt_max'],3)} s</b>. With &Delta;t = 1.5 s: Fo = {f(q3['Fo'],4)}.<br>
Node 1 (symmetry, half CV): T<sub>1</sub><sup>new</sup> = T<sub>1</sub> + 2Fo(T<sub>2</sub> - T<sub>1</sub>). Interior: T<sub>i</sub><sup>new</sup> = Fo T<sub>i-1</sub> + (1 - 2Fo)T<sub>i</sub> + Fo T<sub>i+1</sub>. Node 5 (convection, half CV): T<sub>5</sub><sup>new</sup> = T<sub>5</sub> + 2Fo[(T<sub>4</sub> - T<sub>5</sub>) + Bi(T<sub>&infin;</sub> - T<sub>5</sub>)].</p>
{tbl(['Time','T1','T2','T3','T4','T5'], [[f"{i*1.5:g} s"]+[f(t,2) for t in row] for i,row in enumerate(q3['hist'])])}
<p class=why><b>Why:</b> explicit = new T from old values directly, so it is cheap but stable only while every coefficient stays positive (the boundary node with convection is strictest). Half CV at the ends because a boundary node owns only dx/2. Check: only the convective surface node cools in step 1; cooling travels inward one node per step.</p><h2>Q4 (CDS)</h2><p>dx = {f(q4['dx'])} m, F = &rho;u = {f(q4['F'])}, D = &Gamma;/dx = {f(q4['D'])}, Pe = F/D = {f(q4['Pe'])} &le; 2, so CDS is admissible.<br>
Interior: C<sub>AW</sub> = D + F/2 = {f(q4['CAW'])}, C<sub>AE</sub> = D - F/2 = {f(q4['CAE'])}, C<sub>AP</sub> = {f(q4['CAP'])}, S<sub>u</sub> = S dx = {f(q4['Su'])}. Node 1: T<sub>1</sub> = 150. Node 5 (insulated, half CV): -(D + F/2)T<sub>4</sub> + (D + F/2)T<sub>5</sub> = S dx/2 = {f(q4['last']['Su'])}.</p>
{tbl(['Node','1','2','3','4','5'], [['T (&deg;C)']+[f(t,3) for t in q4['T']]])}
<p class=why><b>Why:</b> F = &rho;u carries T downstream, D = &Gamma;/dx spreads it; CDS averages the two neighbours, so it stays bounded only if C<sub>AE</sub> = D - F/2 &ge; 0, i.e. Pe &le; 2. Insulated outlet: half CV, no conduction out. Check: T rises along the plate (heat generated and carried downstream) and flattens at the insulated end.</p><h2>Q5 (SIMPLE)</h2><p>u* at faces (P* = 0 at A, B, C; P<sub>D</sub> = 5): u<sub>1</sub> = 10, u<sub>2</sub>* = 9, u<sub>3</sub>* = 13, u<sub>4</sub>* = 8 + 2.5(0 - 5) = {f(q5['ustar'][3])} (same move as sir's April 2025 Q5(b): u<sub>3</sub>* = 5 + 7.5(0 - 10) = -70). P' rows from continuity (C<sub>AW</sub> = d<sub>w</sub>, C<sub>AE</sub> = d<sub>e</sub>, S<sub>u</sub> = u<sub>w</sub>* - u<sub>e</sub>*; inlet face has fixed u so its d = 0):</p>
{tbl(['Node','C_AW','C_AE','C_AP','S_u'], [[chr(64+r['node']), f(r['CAW']), f(r['CAE']), f(r['CAP']), f(r['Su'])] for r in q5['rows']])}
<p>P'<sub>A</sub>, P'<sub>B</sub>, P'<sub>C</sub> = {', '.join(f(p,3) for p in q5['Pprime'])}. Corrected P = P* + P' = <b>{', '.join(f(p,3) for p in q5['P'])} Pa</b> (P<sub>D</sub> = 5).<br>
Corrected velocities u<sub>2</sub>, u<sub>3</sub>, u<sub>4</sub> = <b>{', '.join(f(u,3) for u in q5['u'][1:])} m/s</b> = u<sub>1</sub>, so continuity is satisfied (constant area). One SIMPLE pass only, as in sir's worked example: the pressures need not fall monotonically yet.</p>
<p class=why><b>Why:</b> no equation exists for pressure; pressure is what makes the velocities satisfy continuity. Guess P*, get u*, measure the mass imbalance, solve P' to remove it, correct. Check: A u is equal at every face.</p><h2>Q6 (outline)</h2><p>Taylor: &phi;<sub>i+1</sub> = &phi;<sub>i</sub> + dx &phi;' + dx&sup2;/2 &phi;'' + dx&sup3;/6 &phi;''' + ...; &phi;<sub>i-1</sub> = &phi;<sub>i</sub> - dx &phi;' + dx&sup2;/2 &phi;'' - dx&sup3;/6 &phi;''' + ...<br>
Forward: &phi;' = (&phi;<sub>i+1</sub> - &phi;<sub>i</sub>)/dx + O(dx). Backward: (&phi;<sub>i</sub> - &phi;<sub>i-1</sub>)/dx + O(dx). Central (subtract): (&phi;<sub>i+1</sub> - &phi;<sub>i-1</sub>)/(2dx) + O(dx&sup2;). Second derivative (add): (&phi;<sub>i+1</sub> - 2&phi;<sub>i</sub> + &phi;<sub>i-1</sub>)/dx&sup2; + O(dx&sup2;). Marks: both expansions 2, four formulas 4, orders 1.</p>
<h2>Q7 (outline, textbook: Versteeg and Malalasekera 5.4; not in sir's slides)</h2><p>Conservativeness: CDS uses consistent face fluxes (the flux leaving one CV through a face is the flux entering the next), so it is conservative. Boundedness: needs all coefficients positive and a<sub>P</sub> = &Sigma;a<sub>nb</sub>; C<sub>AE</sub> = D - F/2 goes negative when Pe &gt; 2, so CDS is bounded only for Pe &le; 2 (otherwise wiggles). Transportiveness: CDS weights the upstream and downstream nodes equally at every Pe, so it does not recognise flow direction: not transportive at high Pe. Accuracy: second order (Taylor), good for low Pe. Conclusion: use only for Pe &le; 2 (fine grid or low velocity).</p>"""

(BUILT / "mock-paper.html").write_text(page("CFD mock", paper), encoding="utf-8")
(BUILT / "mock-key.html").write_text(page("CFD mock key", key), encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    exe = str(next((pathlib.Path.home() / "AppData/Local/ms-playwright").glob("chromium-*/chrome-win64/chrome.exe")))
    b = p.chromium.launch(executable_path=exe, args=["--password-store=basic", "--mute-audio"])
    for s_, d_ in (("mock-paper", "ME46220_mock_paper"), ("mock-key", "ME46220_mock_key")):
        pg = b.new_page(); pg.goto((BUILT / f"{s_}.html").as_uri())
        pg.pdf(path=str(BUILT / f"{d_}.pdf"), format="A4", margin={"top": "12mm", "bottom": "12mm", "left": "12mm", "right": "12mm"})
        log(f"wrote {BUILT / (d_ + '.pdf')}")
    b.close()
log("PASS")
