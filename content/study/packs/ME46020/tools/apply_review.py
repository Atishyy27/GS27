"""Apply the 15 reviewer-confirmed fixes (REVIEW-FIXES.md, 21 Nov 2026) to ME46020 pyq-solutions.json.
Run fix_repeats.py first, then this script. Each replacement must match exactly once or the script aborts."""
import json, os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = os.path.join(os.path.dirname(HERE), "units")
LOG = []


def load(u):
    p = os.path.join(UNITS, u, "pyq-solutions.json")
    return p, json.load(open(p, encoding="utf-8"))


def log(id_, field, old, new):
    o = old.replace("\n", " ")[:70]
    n = new.replace("\n", " ")[:70]
    LOG.append("%s | %s | %s  ->  %s" % (id_, field, o, n))


def sub(holder, key, old, new, id_, field):
    s = holder[key]
    assert s.count(old) == 1, "%s %s: old text found %d times: %r" % (id_, field, s.count(old), old[:60])
    holder[key] = s.replace(old, new)
    log(id_, field, old, new)


def setv(holder, key, new, id_, field):
    old = holder[key]
    holder[key] = new
    log(id_, field, old if isinstance(old, str) else json.dumps(old, ensure_ascii=False), new if isinstance(new, str) else json.dumps(new, ensure_ascii=False))


# ---------------------------------------------------------------- u1
p1, u1 = load("u1")

# 11 a1-09
e = u1["a1-09"]["solution"]
st = e["steps"]
setv(st[2], "say", r"2. $\Pi$ needs derivatives of only half the order of the differential equation (first for bars, second for beams), so lower continuity is needed ($C^0$ for bars, $C^1$ for beams); the differential equation need not be written.", "a1-09", "steps[2].say")
sub(st[5], "say", "converge monotonically as the mesh is refined.", "converge monotonically as the mesh is refined (for compatible, complete elements with nested mesh refinement).", "a1-09", "steps[5].say")
setv(e, "examTip", "Write one line: taken as variational (energy) approach.", "a1-09", "examTip")

# 12 a1-06
sub(u1["a1-06"]["solution"]["steps"][5], "say", "$W_i=x^{i}$", r"$W_i=x^{i-1}$, $i=1,\dots,n$ (that is $1,x,x^2,\dots$)", "a1-06", "steps[5].say")

# 13 a1-11
u1["a1-11"]["solution"]["assumptions"].append("A two-term trial $ax+bx^2$ is more accurate (exact $y(1)=0.1815$ vs $0.1667$ from the one-term answer).")
log("a1-11", "assumptions", "(2 items)", "+ two-term trial remark (exact y(1) = 0.1815 vs 0.1667)")

# 14 25-1b
ex = u1["25-1b"]["solution"]["explain"]
assert ex[2] == "The result is already within 2 percent at the free end."
log("25-1b", "explain[2]", ex[2], "The result is about 2 percent (2.06%) off at the free end.")
ex[2] = "The result is off by about 2 percent (2.06%) at the free end."


# ---------------------------------------------------------------- u2
p2, u2 = load("u2")

# 7 shape-function explain line
NEW7 = r"Each $N_i$ is 1 at its own node and 0 at the others; the quadratic end functions $N_1$ and $N_3$ dip below zero (to $-1/8$) inside the element. So the sum of $N_i$ times nodal value passes exactly through every nodal value."
for k in ("23-2c", "25-2a", "a1-18"):
    ex = u2[k]["solution"]["explain"]
    assert ex[0].startswith("Each shape function is a hat"), k
    log(k, "explain[0]", ex[0], NEW7)
    ex[0] = NEW7

# 8 a1-23
e = u2["a1-23"]["solution"]
f = e["formulas"][1]
f["name"] = "Heat flow in an element"
sub(f, "latex", "Q_e=", "q^{(e)}=", "a1-23", "formulas[1].latex")
sub(f, "where", "$Q_e$ in W", "$q^{(e)}$ in W; nodal heat $Q_i$ (W) is positive when it enters the node", "a1-23", "formulas[1].where")
hs = [s for s in e["steps"] if s["say"] == "Heat flow in each element."]
assert len(hs) == 1
setv(hs[0], "say", "Heat flow in each element, then the nodal heat from rows 1 and 3 ($Q_1$ enters at the hot end, $Q_3$ leaves at the cold end).", "a1-23", "heat-flow step.say")
setv(hs[0], "latex", r"$$\begin{aligned}q^{(1)}&=1.5(300-263.64)=54.55\ \mathrm{W},\qquad q^{(2)}=0.3333(263.64-100)=54.55\ \mathrm{W}\ Q_1&=+54.55\ \mathrm{W}\ (\text{in}),\qquad Q_3=-54.55\ \mathrm{W}\ (\text{out})\end{aligned}$$", "a1-23", "heat-flow step.latex")
sub(e, "answer", "heat flow $Q=54.55$ W in element 1 and in element 2 (equal, as it must be in steady state).", "element heat flows $q^{(1)}=q^{(2)}=54.55$ W (equal, as it must be in steady state); nodal heat $Q_1=+54.55$ W (in), $Q_3=-54.55$ W (out).", "a1-23", "answer")

# 9 a1-24
ex = u2["a1-24"]["solution"]["explain"]
assert ex[1].startswith("Each element passes the torque difference")
NEW9 = r"Internal torque $GJ\varphi'$ falls linearly from $+500$ N.m at $x=0$ to 0 at the centre to $-500$ N.m at $x=L$; the element values 375, 125, $-125$, $-375$ N.m are that line at each element mid-point."
log("a1-24", "explain[1]", ex[1], NEW9)
ex[1] = NEW9

# 10 a1-20
e = u2["a1-20"]["solution"]
sub(e["formulas"][0], "where", "= heat inflow at the end nodes (W/m^2 per unit area)", "= heat fluxes at the end nodes, in W/m^2 (multiply by $A$ for W)", "a1-20", "formulas[0].where")
sub(e["formulas"][1], "where", "for cross-section $A$ multiply $k$ and $q_0$ terms by $A$ and $Q$ becomes heat flow (W)", "$Q_1,Q_2$ are heat fluxes in W/m^2 (multiply by $A$ for W); for cross-section $A$ multiply the $k$ and $q_0$ terms by $A$", "a1-20", "formulas[1].where")
for s in e["steps"]:
    if s["say"].startswith("Name the boundary terms"):
        sub(s, "say", "(heat inflow at the end nodes)", "(heat fluxes at the end nodes, W/m^2)", "a1-20", "steps[boundary].say")
assert not any("Also asked as" in s["say"] for s in e["steps"]), "a1-20 still has 'Also asked as' (run fix_repeats.py first)"


# ---------------------------------------------------------------- u3
p3, u3 = load("u3")

# 1 23-3a
e = u3["23-3a"]["solution"]
sub(e["formulas"][1], "where", "Moments are positive counterclockwise, forces positive in the $v$ direction taken downward", r"With $v$ and $q$ positive downward and $\theta=dv/dx$, positive $\theta$ and nodal moments are clockwise", "23-3a", "formulas[1].where")
ex = e["explain"]
assert ex[3].startswith("The answer matching")
NEW1 = r"The answer matching $5qL^4/384EI$ is not luck: FE nodal values are exact (work-equivalent loads, and the cubic is the exact homogeneous solution); between nodes the FE curve is not exact, since the true UDL deflection is quartic."
log("23-3a", "explain[3]", ex[3], NEW1)
ex[3] = NEW1

# 3 25-3c
e = u3["25-3c"]["solution"]
ex = e["explain"]
assert ex[0].startswith("The overhang (2.5 m) wants to rotate")
NEW3 = r"The overhang's hogging moment at the roller bends span 1-2 upward and reduces its sag, and tilts node 2."
log("25-3c", "explain[0]", ex[0], NEW3)
ex[0] = NEW3
e["assumptions"].append("Node 1 read as a fixed wall from the hatched support in the figure.")
log("25-3c", "assumptions", "(3 items)", "+ node 1 read as a fixed wall from the hatched support")

# 5 25-3a
sub(u3["25-3a"]["solution"]["steps"][3], "say", r"Forces transform the same way (virtual work or energy invariance): $\{f\}=[T]^T\{f'\}$.", r"Displacements transform as $u'=TU$; forces transform with the transpose, $f=T^Tf'$ (virtual work or energy invariance).", "25-3a", "steps[3].say")

# 2 25-3b  (numbers computed in scratch Python first, see check[] below)
e3 = u3["25-3b"]
e = e3["solution"]
st = e["steps"]
assert st[4]["say"].startswith("Free DOF are") and st[5]["say"] == "Numbers." and st[6]["say"].startswith("Solve")
assert st[7]["say"].startswith("Stress in member 3-1") and st[9]["say"].startswith("Check by joint equilibrium")
old_steps = list(st)
new_mid = [
    {"say": "Element (1), member 2-1, in global form for DOF $(U_2,V_2,U_1,V_1)$ (orientation $2\\to1$, $l=1$, $m=0$).",
     "latex": r"$$[k]^{(1)}=\begin{bmatrix}280000&0&-280000&0\\0&0&0&0\\-280000&0&280000&0\\0&0&0&0\end{bmatrix}\ \mathrm{N/mm}$$"},
    {"say": "Element (2), member 3-1, in global form for DOF $(U_3,V_3,U_1,V_1)$ (orientation $3\\to1$): multiply the pattern by $AE/L=291217.6$.",
     "latex": r"$$[k]^{(2)}=\begin{bmatrix}201612&134408&-201612&-134408\\134408&89605&-134408&-89605\\-201612&-134408&201612&134408\\-134408&-89605&134408&89605\end{bmatrix}\ \mathrm{N/mm}$$"},
    {"say": "Assemble the $6\\times6$ global system, DOF order $(U_1,V_1,U_2,V_2,U_3,V_3)$. Add the two element matrices at the common node 1; the nodal force vector holds the load $F_{1y}=-1000$ and the unknown support reactions.",
     "latex": r"$$\begin{bmatrix}481612&134408&-280000&0&-201612&-134408\\134408&89605&0&0&-134408&-89605\\-280000&0&280000&0&0&0\\0&0&0&0&0&0\\-201612&-134408&0&0&201612&134408\\-134408&-89605&0&0&134408&89605\end{bmatrix}\begin{Bmatrix}U_1\\V_1\\U_2\\V_2\\U_3\\V_3\end{Bmatrix}=\begin{Bmatrix}0\\-1000\\R_{2x}\\R_{2y}\\R_{3x}\\R_{3y}\end{Bmatrix}$$"},
    {"say": "Elimination method: with $U_2=V_2=U_3=V_3=0$, strike out rows and columns 3 to 6. Only the rows and columns of $U_1,V_1$ remain (the reduced $2\\times2$ system).",
     "latex": r"$$\begin{bmatrix}481612&134408\\134408&89605\end{bmatrix}\begin{Bmatrix}U_1\\V_1\end{Bmatrix}=\begin{Bmatrix}0\\-1000\end{Bmatrix}$$"},
    {"say": r"Solve the $2\times2$ system ($\det=481612\times89605-134408^2=2.5089\times10^{10}$).",
     "latex": r"$$U_1=\frac{1000\times134408}{\det}=5.357\times10^{-3}\ \mathrm{mm},\qquad V_1=\frac{-1000\times481612}{\det}=-1.9196\times10^{-2}\ \mathrm{mm}$$"},
    {"say": "Full displacement vector (the four supported DOF are zero).",
     "latex": r"$$\{U\}=\begin{Bmatrix}U_1\\V_1\\U_2\\V_2\\U_3\\V_3\end{Bmatrix}=\begin{Bmatrix}5.357\times10^{-3}\\-1.9196\times10^{-2}\\0\\0\\0\\0\end{Bmatrix}\ \mathrm{mm}$$"},
]
new_steps = st[:4] + new_mid + [old_steps[7], old_steps[8]] + [
    {"say": "Stress in member 2-1 with $\\{U_2,V_2,U_1,V_1\\}=\\{0,0,U_1,V_1\\}$.",
     "latex": r"$$\sigma_{2-1}=\frac{210000}{750}\left[-1\ \ 0\ \ 1\ \ 0\right]\begin{Bmatrix}0\\0\\0.005357\\-0.019196\end{Bmatrix}=280\times0.005357=+1.500\ \mathrm{MPa}\ \ (\text{tension})$$"},
    old_steps[9],
    {"say": "Last step (optional): support reactions $\\{R\\}=[K]\\{U\\}-\\{F\\}$ at the supported DOF (rows 3 to 6 of the global system).",
     "latex": r"$$R_{2x}=-280000\,U_1=-1500\ \mathrm N,\quad R_{2y}=0,\quad R_{3x}=-201612\,U_1-134408\,V_1=+1500\ \mathrm N,\quad R_{3y}=-134408\,U_1-89605\,V_1=+1000\ \mathrm N$$"},
    {"say": "Equilibrium of the whole truss: horizontal $-1500+1500=0$, vertical $+1000-1000=0$, moment about node 3 is zero. So the reactions are consistent with the load."},
]
log("25-3b", "steps", "%d steps (2x2 only; det 2.5086e10)" % len(old_steps), "%d steps: element matrices, 6x6 assembly, struck-out reduction, solve (det 2.5089e10), full {U}, stresses, reactions" % len(new_steps))
e["steps"] = new_steps
e["checklist"] = e["checklist"][:3] + [
    "numeric $4\\times4$ element matrices in global coordinates with DOF labels",
    "$6\\times6$ global assembly with rows and columns of $U_2,V_2,U_3,V_3$ struck out",
] + e["checklist"][4:] + ["full displacement vector $\\{U\\}$", "optional: reactions $R=KU-F$"]
log("25-3b", "checklist", "7 items", "9 items (+ numeric element matrices, 6x6 assembly, {U}, reactions)")

# new check[] items (expected values computed here from the same closed forms)
G = {k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "atan", "pi", "log", "exp", "fabs")}
L = "sqrt(750**2+500**2)"
k2 = "1250*210000/" + L
lq = "(750/" + L + ")"
mq = "(500/" + L + ")"
A = "(1000*210000/750+" + k2 + "*" + lq + "**2)"
B = "(" + k2 + "*" + lq + "*" + mq + ")"
D = "(" + k2 + "*" + mq + "**2)"
DET = "(" + A + "*" + D + "-" + B + "**2)"
U1 = "(1000*" + B + "/" + DET + ")"
V1 = "(-1000*" + A + "/" + DET + ")"
newchecks = [
    ("det of reduced matrix / 1e10 (text 2.5089)", "(" + DET + ")/1e10", 2.5089, 1e-4),
    ("det from rounded entries 481612x89605-134408^2", "481612*89605-134408**2", 25089332796, 1),
    ("K11 element 2: AE/L l^2", k2 + "*" + lq + "**2", 201612.2, 0.5),
    ("K12 element 2: AE/L lm", k2 + "*" + lq + "*" + mq, 134408.1, 0.5),
    ("K22 element 2: AE/L m^2", k2 + "*" + mq + "**2", 89605.4, 0.5),
    ("K(1,1) assembled", A, 481612.2, 0.5),
    ("reaction R2x = -280000 U1 (N)", "-280000*" + U1, -1500.0, 0.01),
    ("reaction R3x (N)", "-" + k2 + "*" + lq + "**2*" + U1 + "-" + B + "*" + V1, 1500.0, 0.01),
    ("reaction R3y (N)", "-" + B + "*" + U1 + "-" + D + "*" + V1, 1000.0, 0.01),
]
for name, py, exp, tol in newchecks:
    val = eval(py, {"__builtins__": {}}, G)
    assert abs(val - exp) <= tol, (name, val, exp)
    e3["check"].append({"name": name, "py": py, "expect": exp, "tol": tol})
log("25-3b", "check[]", "6 items", "15 items (+ det, element-2 entries, K11, R2x, R3x, R3y)")

# the old 2.5086e10 must be gone everywhere in this entry
assert "2.5086" not in json.dumps(e3, ensure_ascii=False), "2.5086 still present"


# ---------------------------------------------------------------- u4
p4, u4 = load("u4")

# 4 25-4c
e = u4["25-4c"]["solution"]
st = e["steps"]
assert st[3]["say"].startswith("Mapping to the real element, with Jacobian")
setv(st[3], "say", "Mapping to the real element.", "25-4c", "steps[3].say")
st.append({"say": "Jacobian: it converts derivatives and areas between the parent square and the real element. Its entries are the derivatives of the mapping, summed over the nodes.",
           "latex": r"$$[J]=\begin{bmatrix}\dfrac{\partial x}{\partial\xi}&\dfrac{\partial y}{\partial\xi}\\[2mm]\dfrac{\partial x}{\partial\eta}&\dfrac{\partial y}{\partial\eta}\end{bmatrix},\qquad \frac{\partial x}{\partial\xi}=\sum_i\frac{\partial N_i}{\partial\xi}x_i\ \ \text{etc.}$$"})
st.append({"say": "Derivatives in $x,y$ follow from those in $\\xi,\\eta$, and the area element carries $\\det[J]$.",
           "latex": r"$$\begin{Bmatrix}\partial/\partial x\\\partial/\partial y\end{Bmatrix}=[J]^{-1}\begin{Bmatrix}\partial/\partial\xi\\\partial/\partial\eta\end{Bmatrix},\qquad dA=\det[J]\,d\xi\,d\eta$$"})
log("25-4c", "steps", "4 steps", "+ 2 steps: [J] written out, {d/dx,d/dy}=J^-1{d/dxi,d/deta}, dA=det J dxi deta")
setv(e, "figureHint", "Left: the real quadrilateral in x-y, mapped from the parent square on the right (xi-eta, nodes at (+-1,+-1)); arrow labelled mapping, and mark the Jacobian J on the arrow.", "25-4c", "figureHint")


# ---------------------------------------------------------------- u5
p5, u5 = load("u5")

# 6 25-5c
sub(u5["25-5c"]["solution"]["steps"][2], "say", "all nodes oscillate in phase at that frequency", "all points move synchronously (in phase or 180 degrees out of phase) at that frequency", "25-5c", "steps[2].say")


# ---------------------------------------------------------------- 15 repeat metadata for 25-1c (u1, re-open after fix_repeats)
new_rep = {"type": "concept", "of": "a1-20", "note": "Same method as A1 Q20 2026 (weak form only, variable source q(x))"}
old_rep = u1["25-1c"]["repeat"]
u1["25-1c"]["repeat"] = new_rep
log("25-1c", "repeat", json.dumps(old_rep), json.dumps(new_rep))


# ---------------------------------------------------------------- control-char scan
def scan(o, path, bad):
    if isinstance(o, str):
        for ch in o:
            if ord(ch) < 32:
                bad.append((path, repr(ch)))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            scan(v, path + "[%d]" % i, bad)
    elif isinstance(o, dict):
        for k, v in o.items():
            scan(k, path + "<key>", bad)
            scan(v, path + "/" + str(k), bad)


bad = []
for u, d in (("u1", u1), ("u2", u2), ("u3", u3), ("u4", u4), ("u5", u5)):
    scan(d, u, bad)
if bad:
    print("CONTROL CHARACTERS FOUND:", bad[:10])
    sys.exit(1)
for pth, d in ((p1, u1), (p2, u2), (p3, u3), (p4, u4), (p5, u5)):
    json.dump(d, open(pth, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("control-char scan: clean; files written")
print("\n".join(LOG))
