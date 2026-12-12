# gen_u3.py : writes packs/ME46051/units/u3/{unit.json, topic-1..4.json, pyq-solutions.json}
# Every number is computed here with Python; checks use plain closed-form arithmetic.
import json, os
from math import sqrt, pi, floor, log10

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units", "u3")
os.makedirs(OUT, exist_ok=True)


def g(x, n=4):
    """x rounded to n significant figures, plain decimal text"""
    if x == 0:
        return "0"
    d = n - 1 - floor(log10(abs(x)))
    r = round(x, d)
    s = format(r, "f") if d > 0 else format(int(round(r)), "d")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def S(say, latex=""):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


def ck(name, py, expect, tol=None):
    if tol is None:
        tol = max(abs(expect) * 1e-6, 1e-9)
    return {"name": name, "py": py, "expect": expect, "tol": tol}


def entry(topic, kind, rtype, of, note, sol, check=None):
    e = {"topic": topic, "kind": kind,
         "repeat": {"type": rtype, "of": of, "note": note}, "solution": sol}
    if check:
        e["check"] = check
    return e


def R(x):
    return repr(float(x))


def twodof(m1, m2, a, b, c, w_unit="rad/s", ratio_name="X_2/X_1"):
    """det([a-m1 L, c; c, b-m2 L])=0. Returns numbers, steps, checks."""
    A = m1 * m2
    B = m1 * b + m2 * a
    C = a * b - c * c
    D = B * B - 4 * A * C
    l1 = (B - sqrt(D)) / (2 * A)
    l2 = (B + sqrt(D)) / (2 * A)
    w1, w2 = sqrt(l1), sqrt(l2)
    f1, f2 = w1 / (2 * pi), w2 / (2 * pi)
    r1 = -(a - m1 * l1) / c
    r2 = -(a - m1 * l2) / c
    pa, pb, pc = R(A), R(B), R(C)
    chk = [
        ck("quadratic coefficient A=m1 m2", "%s*%s" % (R(m1), R(m2)), A),
        ck("coefficient B=m1 k22+m2 k11", "%s*%s+%s*%s" % (R(m1), R(b), R(m2), R(a)), B),
        ck("coefficient C=k11 k22-k12^2", "%s*%s-%s*%s" % (R(a), R(b), R(c), R(c)), C),
        ck("lambda1=omega1^2", "((%s)-sqrt((%s)**2-4*(%s)*(%s)))/(2*(%s))" % (pb, pb, pa, pc, pa), l1),
        ck("lambda2=omega2^2", "((%s)+sqrt((%s)**2-4*(%s)*(%s)))/(2*(%s))" % (pb, pb, pa, pc, pa), l2),
        ck("omega1", "sqrt(((%s)-sqrt((%s)**2-4*(%s)*(%s)))/(2*(%s)))" % (pb, pb, pa, pc, pa), w1),
        ck("omega2", "sqrt(((%s)+sqrt((%s)**2-4*(%s)*(%s)))/(2*(%s)))" % (pb, pb, pa, pc, pa), w2),
        ck("f1 = omega1/(2 pi)", "%s/(2*pi)" % R(w1), f1),
        ck("f2 = omega2/(2 pi)", "%s/(2*pi)" % R(w2), f2),
        ck("mode 1 ratio from row 1", "-(%s-%s*%s)/(%s)" % (R(a), R(m1), R(l1), R(c)), r1),
        ck("mode 2 ratio from row 1", "-(%s-%s*%s)/(%s)" % (R(a), R(m1), R(l2), R(c)), r2),
        ck("mode 1 satisfies row 2 (should be 0)", "(%s)+(%s-%s*%s)*(%s)" % (R(c), R(b), R(m2), R(l1), R(r1)), 0.0,
           max(1e-6 * abs(b), 1e-6)),
        ck("mode 2 satisfies row 2 (should be 0)", "(%s)+(%s-%s*%s)*(%s)" % (R(c), R(b), R(m2), R(l2), R(r2)), 0.0,
           max(1e-6 * abs(b), 1e-6)),
    ]
    return dict(A=A, B=B, C=C, l1=l1, l2=l2, w1=w1, w2=w2, f1=f1, f2=f2, r1=r1, r2=r2, chk=chk)


def freq_steps(t, a, b, c, m1, m2, kk="k_{11}", shape="X_2/X_1", start=3, unit_k="N/m"):
    """steps from the assumed solution down to mode shapes and CHECK"""
    st = []
    st.append(S("Step %d: Assume harmonic motion in both coordinates, $x_i=X_i\\sin(\\omega t+\\phi)$, so every acceleration is $-\\omega^2$ times the displacement. WHY: in a natural (free) mode both masses move together at one frequency, so the equations of motion become algebraic." % start,
                r"$$\left([K]-\omega^2[M]\right)\{X\}=\{0\}\ \Rightarrow\ \begin{bmatrix}%s-%s\omega^2 & %s\\ %s & %s-%s\omega^2\end{bmatrix}\begin{Bmatrix}X_1\\X_2\end{Bmatrix}=\begin{Bmatrix}0\\0\end{Bmatrix}$$" % (g(a), g(m1), g(c), g(c), g(b), g(m2))))
    st.append(S("Step %d: Frequency (characteristic) equation. WHY: the equations are homogeneous, so a non-zero $X$ exists only when the determinant is zero." % (start + 1),
                r"$$(%s-%s\lambda)(%s-%s\lambda)-(%s)^2=0,\quad \lambda=\omega^2$$" % (g(a), g(m1), g(b), g(m2), g(c))))
    st.append(S("Step %d: Expand to a quadratic in $\\lambda=\\omega^2$. WHY: a 2-DOF system has two natural frequencies, so the equation has two roots." % (start + 2),
                r"$$%s\lambda^2-%s\lambda+%s=0$$" % (g(t["A"]), g(t["B"]), g(t["C"]))))
    st.append(S("Step %d: Solve the quadratic, $\\lambda=\\dfrac{B\\mp\\sqrt{B^2-4AC}}{2A}$. WHY: standard quadratic formula, smaller root first." % (start + 3),
                r"$$\lambda_1=%s,\qquad \lambda_2=%s\ \ (\mathrm{rad/s})^2$$" % (g(t["l1"], 5), g(t["l2"], 5))))
    st.append(S("Step %d: Natural frequencies, $\\omega=\\sqrt{\\lambda}$ in rad/s and $f=\\omega/2\\pi$ in Hz. WHY: $\\lambda$ is the square of the angular frequency." % (start + 4),
                r"$$\omega_1=%s\ \mathrm{rad/s}\ (f_1=%s\ \mathrm{Hz}),\qquad \omega_2=%s\ \mathrm{rad/s}\ (f_2=%s\ \mathrm{Hz})$$" % (g(t["w1"]), g(t["f1"]), g(t["w2"]), g(t["f2"]))))
    st.append(S("Step %d: Mode shapes from the first row, $%s=-(k_{11}-m_1\\omega^2)/k_{12}$. WHY: only the ratio of amplitudes is fixed, not their size, so put $X_1=1$." % (start + 5, shape),
                r"$$\text{Mode 1: } %s=%s,\qquad \text{Mode 2: } %s=%s$$" % (shape, g(t["r1"]), shape, g(t["r2"]))))
    return st

P = {}
T_DOF = {"t": "DOF", "d": "Degree of freedom: the number of independent coordinates needed to fix the position of every mass. Two masses on a line = 2 DOF."}
T_MODE = {"t": "Normal mode", "d": "A way of vibrating in which every mass moves harmonically at the same frequency and the amplitude ratio stays fixed. A 2-DOF system has two."}
T_MAT = {"t": "[M], [K]", "d": "Mass matrix and stiffness matrix. The equations of motion are $[M]\\{\\ddot x\\}+[K]\\{x\\}=\\{0\\}$."}

# ---------------------------------------------------------------- 25-3c
w = sqrt(40 / 10)
P["25-3c"] = entry("u3-t1", "numerical", "none", None,
    "First appearance. A rigid link makes the two masses one body, so the 2-DOF figure collapses to 1 DOF.",
    {"asks": "Find the natural frequency of the system. The two masses are joined by a rigid link, so they cannot move relative to each other and the system has one DOF, not two.",
     "terms": [T_DOF, {"t": "Rigid link", "d": "A bar that does not stretch. Both ends move by the same amount."}],
     "given": [r"$k_1=20\ \mathrm{N/m},\ k_2=20\ \mathrm{N/m}$", r"$m_1=6\ \mathrm{kg},\ m_2=4\ \mathrm{kg}$"],
     "find": ["natural frequency $\\omega_n$ (rad/s) and $f_n$ (Hz)"],
     "formulas": [{"name": "SDOF natural frequency", "latex": r"$$\omega_n=\sqrt{\dfrac{k_{eq}}{m_{eq}}}$$", "where": "k_eq equivalent stiffness (N/m); m_eq equivalent mass (kg)"},
                  {"name": "Springs in parallel", "latex": r"$$k_{eq}=k_1+k_2$$", "where": "k_1, k_2 spring stiffness (N/m)"}],
     "why": "The link forces x1 = x2 = x. One coordinate is enough, so the system is a single mass on springs. Both springs are attached to the same moving body and stretch together, so they act in parallel and their stiffnesses add.",
     "steps": [
         S("Step I: Rigid link, so $x_1=x_2=x$. Only one coordinate is needed. WHY: a rigid bar cannot change length, so both masses move equally; the system has 1 DOF."),
         S("Step II: Equivalent mass = sum of the two masses. WHY: both masses accelerate together, so the inertia force is $(m_1+m_2)\\ddot x$.", r"$$m_{eq}=m_1+m_2=6+4=10\ \mathrm{kg}$$"),
         S("Step III: Equivalent stiffness. WHY: the left spring pulls on $m_1$ and the right spring on $m_2$, both with displacement $x$, so the restoring force is $(k_1+k_2)x$ (parallel).", r"$$k_{eq}=k_1+k_2=20+20=40\ \mathrm{N/m}$$"),
         S("Step IV: Equation of motion. WHY: Newton's second law on the combined body.", r"$$10\ddot x+40x=0$$"),
         S("Step V: Natural frequency.", r"$$\omega_n=\sqrt{\frac{40}{10}}=%s\ \mathrm{rad/s},\qquad f_n=\frac{\omega_n}{2\pi}=%s\ \mathrm{Hz}$$" % (g(w), g(w / 2 / pi))),
         S("CHECK: units are N/m divided by kg = (1/s)^2, so $\\omega_n$ is in rad/s. Springs side by side must give a stiffer system than one spring: $k_{eq}=40>20$. Recompute $\\sqrt{40/10}=2$.")],
     "answer": "omega_n = %s rad/s, f_n = %s Hz (one DOF system, m = 10 kg, k = 40 N/m)" % (g(w), g(w / 2 / pi)),
     "checklist": ["rigid link gives x1 = x2, so 1 DOF", "m_eq = 10 kg", "springs in parallel, k_eq = 40 N/m", "omega_n = sqrt(k/m) = 2 rad/s"],
     "assumptions": ["Both springs are attached to the combined mass, one on each outer side, and the surface is frictionless (as drawn)."],
     "explain": ["Two masses glued together behave like one heavier mass.", "Two springs pulling the same body add their stiffness."],
     "examTip": "Say 'rigid link, so 1 DOF' in the first line. Do not set up a 2x2 matrix: that wastes time and gives a wrong zero-frequency root.",
     "figureHint": "Wall, spring k1, mass m1, rigid link, mass m2, spring k2, wall; then the equivalent figure: mass 10 kg between two springs 20 N/m."},
    [ck("m_eq", "6+4", 10.0), ck("k_eq", "20+20", 40.0), ck("omega_n", "sqrt((20+20)/(6+4))", w), ck("f_n", "sqrt((20+20)/(6+4))/(2*pi)", w / 2 / pi)])

# ---------------------------------------------------------------- 25-3d torsion
G_ = 80e9
dd = [0.030, 0.025, 0.020]
LL = [0.8, 0.5, 0.4]
kt = [G_ * pi * d ** 4 / 32 / L for d, L in zip(dd, LL)]
J1, J2 = 0.15, 0.10
ta = twodof(J1, J2, kt[0] + kt[1], kt[1] + kt[2], -kt[1])
chk = [ck("k_t1 = G pi d^4/(32 L)", "80e9*pi*0.03**4/(32*0.8)", kt[0], kt[0] * 1e-6),
       ck("k_t2", "80e9*pi*0.025**4/(32*0.5)", kt[1], kt[1] * 1e-6),
       ck("k_t3", "80e9*pi*0.02**4/(32*0.4)", kt[2], kt[2] * 1e-6)] + ta["chk"]
P["25-3d"] = entry("u3-t1", "numerical", "none", None,
    "First appearance (Nov-Dec 2025). Torsional two-rotor system fixed at both ends, three shaft segments in series.",
    {"asks": "Find the two natural frequencies of two discs on a stepped shaft fixed at both ends. Each shaft segment is a torsional spring; the discs are the two inertias; so the system is the torsional version of the two-mass, three-spring chain.",
     "terms": [T_DOF, {"t": "Torsional stiffness", "d": "Torque needed for one radian of twist, $k_t=GJ/L$ (N m/rad)."}, {"t": "Polar moment J", "d": "$J=\\pi d^4/32$ for a solid round shaft (m^4)."}, T_MODE],
     "given": [r"$J_1=0.15,\ J_2=0.1\ \mathrm{kg\,m^2}$", r"$G=80\ \mathrm{GPa}$", r"$L_1=0.8,\ L_2=0.5,\ L_3=0.4\ \mathrm{m}$", r"$d_1=30,\ d_2=25,\ d_3=20\ \mathrm{mm}$"],
     "find": ["natural frequencies $\\omega_1$, $\\omega_2$ (rad/s) and $f_1$, $f_2$ (Hz)"],
     "formulas": [{"name": "Torsional stiffness of a segment", "latex": r"$$k_t=\dfrac{GJ}{L}=\dfrac{G\pi d^4}{32L}$$", "where": "G modulus of rigidity (Pa); d shaft diameter (m); L segment length (m)"},
                  {"name": "Torsional equations of motion", "latex": r"$$J_1\ddot\theta_1+(k_{t1}+k_{t2})\theta_1-k_{t2}\theta_2=0,\quad J_2\ddot\theta_2-k_{t2}\theta_1+(k_{t2}+k_{t3})\theta_2=0$$", "where": "J_i disc inertia (kg m^2); theta_i disc rotation (rad); k_ti segment stiffness (N m/rad)"},
                  {"name": "Frequency equation", "latex": r"$$J_1J_2\lambda^2-\left(J_1k_{22}+J_2k_{11}\right)\lambda+\left(k_{11}k_{22}-k_{12}^2\right)=0,\ \lambda=\omega^2$$", "where": "k_11 = k_t1 + k_t2; k_22 = k_t2 + k_t3; k_12 = -k_t2"}],
     "why": "A shaft segment between two discs twists like a spring. Disc 1 is held by segment 1 on the left and segment 2 on the right. Disc 2 is held by segment 2 and segment 3. Because both shaft ends are fixed there is no rigid-body rotation, so both frequencies are non-zero.",
     "steps": [
         S("Step I: Polar moment is not needed separately: use $k_t=G\\pi d^4/(32L)$ for each segment. WHY: twist angle $=TL/GJ$, so torque per radian is $GJ/L$ and $J=\\pi d^4/32$.",
           r"$$k_{t1}=\frac{80\times10^9\,\pi(0.03)^4}{32(0.8)}=%s,\quad k_{t2}=\frac{80\times10^9\,\pi(0.025)^4}{32(0.5)}=%s,\quad k_{t3}=\frac{80\times10^9\,\pi(0.02)^4}{32(0.4)}=%s\ \mathrm{N\,m/rad}$$" % (g(kt[0]), g(kt[1]), g(kt[2]))),
         S("Step II: Free body of each disc (torque = inertia x angular acceleration). WHY: segment 1 resists $\\theta_1$; segment 2 twists by $\\theta_1-\\theta_2$; segment 3 resists $\\theta_2$.",
           r"$$J_1\ddot\theta_1=-k_{t1}\theta_1-k_{t2}(\theta_1-\theta_2),\qquad J_2\ddot\theta_2=-k_{t2}(\theta_2-\theta_1)-k_{t3}\theta_2$$"),
         S("Step III: Matrix form. WHY: collect terms; the stiffness matrix is symmetric.",
           r"$$\begin{bmatrix}0.15&0\\0&0.1\end{bmatrix}\begin{Bmatrix}\ddot\theta_1\\\ddot\theta_2\end{Bmatrix}+\begin{bmatrix}%s&-%s\\-%s&%s\end{bmatrix}\begin{Bmatrix}\theta_1\\\theta_2\end{Bmatrix}=\{0\}$$" % (g(kt[0] + kt[1]), g(kt[1]), g(kt[1]), g(kt[1] + kt[2])))]
        + freq_steps(ta, kt[0] + kt[1], kt[1] + kt[2], -kt[1], J1, J2, shape=r"\theta_2/\theta_1", start=4, unit_k="N m/rad")
        + [S("CHECK: $\\omega=\\sqrt{\\lambda}$ in rad/s; the two mode shapes must have opposite sign in mode 2 (discs twist against each other): ratios %s and %s. Put mode 1 ratio back in row 2 to get 0." % (g(ta["r1"]), g(ta["r2"])))],
     "answer": "omega_1 = %s rad/s (f_1 = %s Hz); omega_2 = %s rad/s (f_2 = %s Hz). Mode shapes theta2/theta1 = %s and %s." % (g(ta["w1"]), g(ta["f1"]), g(ta["w2"]), g(ta["f2"]), g(ta["r1"]), g(ta["r2"])),
     "checklist": ["three k_t values with formula G pi d^4 / 32 L", "equations of motion for both discs", "frequency equation and quadratic in omega^2", "both omega values with units", "mode shapes with sign change in mode 2"],
     "assumptions": ["The unclear diameter d2 is read as 25 mm (as printed in the paper), not 95 mm.", "Disc 1 sits at the joint of segments 1 and 2, disc 2 at the joint of segments 2 and 3 (as in the figure: three segments in series).", "Shaft mass is neglected, discs are rigid."],
     "explain": ["Each shaft piece is a spring that twists.", "Fixed ends mean there are three springs in a row between two walls, with a disc between each pair.", "Thin shaft pieces are soft: $k_t$ goes as $d^4/L$."],
     "examTip": "Write the three $k_t$ values first, each with its formula. Keep full digits until the roots; round only the final omega and f.",
     "figureHint": "Fixed wall, shaft segment 1 (L1, d1), disc J1, segment 2 (L2, d2), disc J2, segment 3 (L3, d3), fixed wall; arrows for theta1 and theta2."},
    chk)

# ---------------------------------------------------------------- 24-3d vertical chain
t = twodof(1, 1, 9000, 6000, -6000)
P["24-3d"] = entry("u3-t1", "numerical", "none", None,
    "First appearance (Nov 2024). The standard series chain: base - k1 - m1 - k2 - m2 (one end free).",
    {"asks": "Write the equations of motion of the two-mass chain (base, spring k1, mass m1, spring k2, mass m2) and find its natural frequencies.",
     "terms": [T_DOF, T_MODE, T_MAT],
     "given": [r"$m_1=m_2=1\ \mathrm{kg}$", r"$k_1=3000\ \mathrm{N/m},\ k_2=6000\ \mathrm{N/m}$"],
     "find": ["equations of motion", "natural frequencies $\\omega_1$, $\\omega_2$"],
     "formulas": [{"name": "Equations of motion (chain)", "latex": r"$$m_1\ddot x_1+(k_1+k_2)x_1-k_2x_2=0,\quad m_2\ddot x_2-k_2x_1+k_2x_2=0$$", "where": "x_i displacement of mass i from static equilibrium (m); m_i mass (kg); k_i spring stiffness (N/m)"},
                  {"name": "Frequency equation", "latex": r"$$m_1m_2\lambda^2-(m_1k_{22}+m_2k_{11})\lambda+(k_{11}k_{22}-k_{12}^2)=0$$", "where": "lambda = omega^2; k_11 = k_1 + k_2; k_22 = k_2; k_12 = -k_2"}],
     "why": "Spring 1 is stretched by $x_1$. Spring 2 is stretched by the relative motion $x_2-x_1$. Newton's law on each mass gives two coupled equations. Gravity only shifts the equilibrium position, so measuring from static equilibrium removes it.",
     "steps": [
         S("Step I: Free body diagram. Spring 1 pulls $m_1$ with $k_1x_1$ and spring 2 with $k_2(x_2-x_1)$. Spring 2 pulls $m_2$ with $k_2(x_2-x_1)$. WHY: a spring force depends on its stretch, which for spring 2 is the difference of the two displacements."),
         S("Step II: Newton's second law for each mass. WHY: mass x acceleration = net spring force.", r"$$m_1\ddot x_1=-k_1x_1+k_2(x_2-x_1),\qquad m_2\ddot x_2=-k_2(x_2-x_1)$$"),
         S("Step III: Equations of motion with numbers. WHY: collect terms in $x_1$, $x_2$ to get the standard $[M]\\ddot x+[K]x=0$.",
           r"$$\ddot x_1+9000x_1-6000x_2=0,\qquad \ddot x_2-6000x_1+6000x_2=0$$"),
         S("Step IV: Matrix form. WHY: the matrices make the next steps mechanical.",
           r"$$\begin{bmatrix}1&0\\0&1\end{bmatrix}\begin{Bmatrix}\ddot x_1\\\ddot x_2\end{Bmatrix}+\begin{bmatrix}9000&-6000\\-6000&6000\end{bmatrix}\begin{Bmatrix}x_1\\x_2\end{Bmatrix}=\{0\}$$")]
        + freq_steps(t, 9000, 6000, -6000, 1, 1, start=5)
        + [S("CHECK: the lower frequency has both masses in phase (ratio positive), the higher has them in opposition (ratio negative). Sum of the roots = trace of $[K]/m$ = 9000+6000 = 15000: %s + %s = %s." % (g(t["l1"], 6), g(t["l2"], 6), g(t["l1"] + t["l2"], 6)))],
     "answer": "omega_1 = %s rad/s (%s Hz), omega_2 = %s rad/s (%s Hz); X2/X1 = %s and %s." % (g(t["w1"]), g(t["f1"]), g(t["w2"]), g(t["f2"]), g(t["r1"]), g(t["r2"])),
     "checklist": ["free body diagram", "two equations of motion", "matrix form", "determinant to quadratic in omega^2", "omega_1 and omega_2 with units"],
     "assumptions": ["The figure is cut off at the right edge; it is read as base - k1 - m1 - k2 - m2 with m2 free, as described.", "Displacements are measured from static equilibrium, so gravity drops out."],
     "explain": ["Mode 1: both masses swing the same way, mass 2 more than mass 1.", "Mode 2: they move against each other with mass 2 moving less than mass 1 in the opposite direction."],
     "examTip": "Write the free body diagram and the two equations before any matrix. The marks are in the equations of motion.",
     "figureHint": "Ceiling/base, spring k1, mass m1 (x1), spring k2, mass m2 (x2), with free body diagrams of both masses."},
    t["chk"] + [ck("trace check: l1 + l2 = k11/m1 + k22/m2", "9000/1+6000/1", 15000.0), ck("det check: l1*l2 = det K/(m1 m2)", "(9000*6000-6000*6000)/1", 18000000.0)])

# ---------------------------------------------------------------- m25b-1
mm = 1.0
t = twodof(1, 3, 2, 2, -1)  # in units of k = m = 1: lambda = omega^2 m / k
P["m25b-1"] = entry("u3-t1", "numerical", "concept", "24-3d", "Same method as 24-3d: wall-spring-mass-spring-mass-spring-wall chain, with m and 3m.",
    {"asks": "Find the two natural frequencies of two masses m and 3m joined by three equal springs k between two walls.",
     "terms": [T_DOF, T_MODE],
     "given": [r"$m_1=m,\ m_2=3m$", r"$k_1=k_2=k_3=k$"],
     "find": ["$\\omega_1$ and $\\omega_2$ in terms of $k/m$"],
     "formulas": [{"name": "Equations of motion", "latex": r"$$m\ddot x_1+2kx_1-kx_2=0,\quad 3m\ddot x_2-kx_1+2kx_2=0$$", "where": "x_1, x_2 displacements (m); k spring stiffness (N/m); m mass (kg)"},
                  {"name": "Frequency equation", "latex": r"$$(2k-m\omega^2)(2k-3m\omega^2)-k^2=0$$", "where": "omega natural frequency (rad/s)"}],
     "why": "Each mass has a spring on both sides, so its own stiffness is 2k, and the middle spring couples the two masses. With the springs and masses in the same unit family, the answer is a number times k/m.",
     "steps": [
         S("Step I: Free body diagram. Mass 1: left spring pulls back with $kx_1$, middle spring with $k(x_1-x_2)$. Mass 2: middle spring with $k(x_2-x_1)$, right spring with $kx_2$. WHY: each spring force equals stiffness times its own stretch."),
         S("Step II: Equations of motion. WHY: Newton's law for each mass.", r"$$m\ddot x_1=-kx_1-k(x_1-x_2),\qquad 3m\ddot x_2=-k(x_2-x_1)-kx_2$$"),
         S("Step III: Matrix form. WHY: standard $[M]\\ddot x+[K]x=0$.", r"$$\begin{bmatrix}m&0\\0&3m\end{bmatrix}\ddot{\{x\}}+\begin{bmatrix}2k&-k\\-k&2k\end{bmatrix}\{x\}=\{0\}$$"),
         S("Step IV: Assume $x_i=X_i\\sin\\omega t$ and set the determinant to zero. WHY: a non-zero vibration exists only if the determinant of $[K]-\\omega^2[M]$ vanishes.", r"$$\begin{vmatrix}2k-m\omega^2&-k\\-k&2k-3m\omega^2\end{vmatrix}=0$$"),
         S("Step V: Expand, with $\\lambda=m\\omega^2/k$. WHY: dividing by $k^2$ makes the equation dimensionless.", r"$$(2-\lambda)(2-3\lambda)-1=0\ \Rightarrow\ 3\lambda^2-8\lambda+3=0$$"),
         S("Step VI: Solve the quadratic. WHY: two roots give the two natural frequencies.", r"$$\lambda=\frac{8\mp\sqrt{64-36}}{6}=\frac{4\mp\sqrt7}{3}\ \Rightarrow\ \lambda_1=%s,\ \lambda_2=%s$$" % (g(t["l1"]), g(t["l2"]))),
         S("Step VII: Natural frequencies, $\\omega=\\sqrt{\\lambda\\,k/m}$.", r"$$\omega_1=%s\sqrt{\frac{k}{m}},\qquad \omega_2=%s\sqrt{\frac{k}{m}}$$" % (g(t["w1"]), g(t["w2"]))),
         S("Step VIII: Mode shapes from row 1, $X_2/X_1=(2-\\lambda)/1$. WHY: gives how the masses move relative to each other.", r"$$\text{Mode 1: }\frac{X_2}{X_1}=%s,\qquad \text{Mode 2: }\frac{X_2}{X_1}=%s$$" % (g(t["r1"]), g(t["r2"]))),
         S("CHECK: $\\omega\\propto\\sqrt{k/m}$ has unit rad/s. The two roots add to 8/3 = %s and multiply to 1 (3/3). Mode 1 same direction, mode 2 opposite." % g(t["l1"] + t["l2"]))],
     "answer": "omega_1 = %s sqrt(k/m), omega_2 = %s sqrt(k/m)" % (g(t["w1"]), g(t["w2"])),
     "checklist": ["free body diagram", "two equations of motion", "determinant", "3 lambda^2 - 8 lambda + 3 = 0", "both frequencies in terms of k/m"],
     "assumptions": ["Masses slide on rollers without friction; the springs are unstretched at x = 0."],
     "explain": ["Mass 3m is heavier, so the lowest mode is slower than a single mass-spring would be.", "Roots: product 1, sum 8/3."],
     "examTip": "Do not substitute numbers for k and m; no data are given, so leave the answer as a multiple of the square root of k/m.",
     "figureHint": "Wall, k, m (x1), k, 3m (x2), k, wall, on rollers."},
    [ck("lambda1 = (4-sqrt7)/3", "(4-sqrt(7))/3", t["l1"]), ck("lambda2 = (4+sqrt7)/3", "(4+sqrt(7))/3", t["l2"]),
     ck("omega1/sqrt(k/m)", "sqrt((4-sqrt(7))/3)", t["w1"]), ck("omega2/sqrt(k/m)", "sqrt((4+sqrt(7))/3)", t["w2"]),
     ck("sum of roots", "8/3", 8 / 3), ck("product of roots", "3/3", 1.0), ck("ratio mode 1", "2-(4-sqrt(7))/3", t["r1"]), ck("ratio mode 2", "2-(4+sqrt(7))/3", t["r2"]),
     ck("generic solver agrees: lambda1", "((8)-sqrt((8)**2-4*(3)*(3)))/(2*(3))", t["l1"])])

# ---------------------------------------------------------------- m24b-1
P["m24b-1"] = entry("u3-t1", "numerical", "concept", "24-3d", "Same chain method as 24-3d, here with three equal springs and equal masses (answers in k/m).",
    {"asks": "Find the first two natural frequencies and the mode shapes of two equal masses m between ceiling and ground with three equal springs k.",
     "terms": [T_DOF, T_MODE],
     "given": [r"$m_1=m_2=m$", r"$k_1=k_2=k_3=k$"],
     "find": ["$\\omega_1$, $\\omega_2$ and the mode shapes"],
     "formulas": [{"name": "Equations of motion", "latex": r"$$m\ddot x_1+2kx_1-kx_2=0,\quad m\ddot x_2-kx_1+2kx_2=0$$", "where": "x_i displacement of mass i from equilibrium (m)"},
                  {"name": "Frequency equation", "latex": r"$$(2k-m\omega^2)^2-k^2=0$$", "where": "omega natural frequency (rad/s)"}],
     "why": "The system is symmetric, so the two modes are the two obvious motions: both masses together (the middle spring is not stretched) and both against each other (the middle spring is stretched twice as much).",
     "steps": [
         S("Step I: Free body diagrams. Mass 1 feels $k_1x_1$ (up spring) and $k_2(x_1-x_2)$; mass 2 feels $k_2(x_2-x_1)$ and $k_3x_2$. WHY: spring force = stiffness x stretch."),
         S("Step II: Equations of motion. WHY: Newton's law.", r"$$m\ddot x_1=-kx_1-k(x_1-x_2),\qquad m\ddot x_2=-k(x_2-x_1)-kx_2$$"),
         S("Step III: Matrix form.", r"$$\begin{bmatrix}m&0\\0&m\end{bmatrix}\ddot{\{x\}}+\begin{bmatrix}2k&-k\\-k&2k\end{bmatrix}\{x\}=\{0\}$$"),
         S("Step IV: Determinant. WHY: non-trivial solution needs the determinant to vanish.", r"$$(2k-m\omega^2)^2-k^2=0\ \Rightarrow\ 2k-m\omega^2=\pm k$$"),
         S("Step V: Roots. WHY: take plus and minus.", r"$$\omega_1^2=\frac{k}{m},\qquad \omega_2^2=\frac{3k}{m}$$"),
         S("Step VI: Frequencies.", r"$$\omega_1=\sqrt{\frac{k}{m}},\qquad \omega_2=\sqrt{\frac{3k}{m}}=%s\sqrt{\frac{k}{m}}$$" % g(sqrt(3))),
         S("Step VII: Mode shapes from row 1, $X_2/X_1=(2k-m\\omega^2)/k$. WHY: the amplitude ratio follows from either row.", r"$$\text{Mode 1: }\frac{X_2}{X_1}=\frac{2k-k}{k}=+1,\qquad \text{Mode 2: }\frac{X_2}{X_1}=\frac{2k-3k}{k}=-1$$"),
         S("Step VIII: Describe. Mode 1: both masses move together, the middle spring stays unstretched. Mode 2: masses move in opposite directions with a node at the middle of spring 2."),
         S("CHECK: sum of roots 1 + 3 = 4 = trace of $[K]/m$ = (2+2); product 3 = det = 4 - 1. Mode 2 has opposite signs.")],
     "answer": "omega_1 = sqrt(k/m) with mode (1, 1); omega_2 = sqrt(3k/m) = 1.732 sqrt(k/m) with mode (1, -1).",
     "checklist": ["free body diagram and equations of motion", "determinant", "omega_1^2 = k/m and omega_2^2 = 3k/m", "mode shapes (1, 1) and (1, -1)"],
     "assumptions": ["Vertical chain: displacements measured from static equilibrium so gravity does not appear."],
     "explain": ["Symmetric system: the modes are symmetric (together) and antisymmetric (opposite)."],
     "examTip": "State modes as (1, 1) and (1, -1) and sketch them: the sketch earns the mode-shape mark.",
     "figureHint": "Chain ceiling-k1-m1-k2-m2-k3-ground and two small sketches: mode 1 both masses up together, mode 2 one up one down."},
    [ck("omega1^2 = (2-1)", "2-1", 1.0), ck("omega2^2 = (2+1)", "2+1", 3.0), ck("omega2/sqrt(k/m)", "sqrt(3)", sqrt(3)),
     ck("mode 1 ratio", "(2-1)/1", 1.0), ck("mode 2 ratio", "(2-3)/1", -1.0), ck("trace", "2+2", 4.0)])

# ---------------------------------------------------------------- m19b-2 pitch and bounce
m_, kg_, l1_, l2_, kf, kr = 1000.0, 0.9, 1.0, 1.5, 18000.0, 22000.0
J_ = m_ * kg_ ** 2
a_ = kf + kr
b_ = kf * l1_ ** 2 + kr * l2_ ** 2
c_ = kr * l2_ - kf * l1_
tp = twodof(m_, J_, a_, b_, c_)
th1 = -(a_ - m_ * tp["l1"]) / c_  # x/theta? no: theta/x from row1
# row 1: (a - m L) x + c theta = 0 -> theta/x = -(a - mL)/c  (this is what twodof returns as r)
cent1 = 1 / tp["r1"]
cent2 = 1 / tp["r2"]
P["m19b-2"] = entry("u3-t2", "numerical", "none", None,
    "First appearance in this pack (MST-2 Sep 2019): pitch and bounce of a vehicle with unequal front and rear stiffness. The 2018 to 2025 end-sems did not repeat it.",
    {"asks": "Find the pitch (rotation) and bounce (up-down) frequencies of a car body on two springs. Because the springs are not matched to the position of the centre of gravity, bounce and pitch are coupled and the two frequencies come from a 2 x 2 frequency equation.",
     "terms": [{"t": "Bounce", "d": "Up and down motion of the centre of gravity (C.G.) of the body."}, {"t": "Pitch", "d": "Rotation of the body about the lateral axis through the C.G., nose up and down."}, {"t": "Radius of gyration", "d": "$k_g$ such that the moment of inertia is $J=m k_g^2$ (m)."}, {"t": "Coupled", "d": "The equation of one coordinate contains the other, so the motions cannot be separated."}, T_DOF],
     "given": [r"$m=1000\ \mathrm{kg},\ k_g=0.9\ \mathrm{m}$", r"$l_1=1\ \mathrm{m}$ (front axle to C.G.), $l_2=1.5\ \mathrm{m}$ (rear axle to C.G.)", r"$k_f=18\ \mathrm{kN/m},\ k_r=22\ \mathrm{kN/m}$"],
     "find": ["bounce and pitch natural frequencies (coupled) in rad/s and Hz", "mode shapes"],
     "formulas": [{"name": "Moment of inertia", "latex": r"$$J=mk_g^2$$", "where": "m body mass (kg); k_g radius of gyration (m)"},
                  {"name": "Equations of motion", "latex": r"$$m\ddot x+(k_f+k_r)x+(k_rl_2-k_fl_1)\theta=0,\quad J\ddot\theta+(k_rl_2-k_fl_1)x+(k_fl_1^2+k_rl_2^2)\theta=0$$", "where": "x bounce of C.G. (m); theta pitch (rad); l_1, l_2 axle distances (m); k_f, k_r spring stiffness (N/m)"},
                  {"name": "Frequency equation", "latex": r"$$mJ\lambda^2-(mk_{22}+Jk_{11})\lambda+(k_{11}k_{22}-k_{12}^2)=0$$", "where": "k_11 = k_f + k_r; k_22 = k_f l_1^2 + k_r l_2^2; k_12 = k_r l_2 - k_f l_1; lambda = omega^2"}],
     "why": "Take the front axle displacement as $x-l_1\\theta$ and the rear as $x+l_2\\theta$ (small angles). The spring forces give a force on the body and a moment about the C.G. If $k_rl_2=k_fl_1$ the coupling term is zero and bounce and pitch would be separate; here it is not.",
     "steps": [
         S("Step I: Moment of inertia about the C.G. WHY: pitch is rotation, so the body needs its rotational inertia.", r"$$J=mk_g^2=1000(0.9)^2=%s\ \mathrm{kg\,m^2}$$" % g(J_)),
         S("Step II: Spring stretches (small angles). Front axle: $x-l_1\\theta$; rear axle: $x+l_2\\theta$. WHY: C.G. moves $x$ and a rotation $\\theta$ moves a point at distance $l$ by $l\\theta$."),
         S("Step III: Force balance and moment balance about the C.G. WHY: Newton's law for translation and for rotation.", r"$$m\ddot x=-k_f(x-l_1\theta)-k_r(x+l_2\theta),\qquad J\ddot\theta=k_fl_1(x-l_1\theta)-k_rl_2(x+l_2\theta)$$"),
         S("Step IV: Equations of motion with numbers. WHY: collect terms; the off-diagonal terms are the coupling.", r"$$1000\ddot x+%s\,x+%s\,\theta=0,\qquad 810\ddot\theta+%s\,x+%s\,\theta=0$$" % (g(a_), g(c_), g(c_), g(b_)))]
        + freq_steps(tp, a_, b_, c_, m_, J_, shape=r"\theta/x", start=5)
        + [S("Step XI: Position of the node (centre of oscillation) from the mode shape, $x/\\theta=1/(\\theta/x)$. WHY: shows which motion is mainly bounce and which mainly pitch.", r"$$\text{Mode 1: node at }%s\ \mathrm{m}\ \text{from C.G.},\quad \text{Mode 2: node at }%s\ \mathrm{m}$$" % (g(abs(cent1)), g(abs(cent2)))),
           S("CHECK: units rad/s. The roots sit on each side of the uncoupled values $\\sqrt{k_{11}/m}=%s$ and $\\sqrt{k_{22}/J}=%s$ rad/s: the lower coupled value %s is below both (the lower uncoupled is %s) and the upper coupled value %s is above both. Coupling pushes the two frequencies apart as it must." % (g(sqrt(a_ / m_)), g(sqrt(b_ / J_)), g(tp["w1"]), g(sqrt(a_ / m_)), g(tp["w2"])))],
     "answer": "Coupled frequencies: omega_1 = %s rad/s (f_1 = %s Hz, mainly bounce: node %s m from C.G.), omega_2 = %s rad/s (f_2 = %s Hz, mainly pitch: node %s m from C.G.). Uncoupled values (if coupling were ignored): bounce %s rad/s, pitch %s rad/s." % (g(tp["w1"]), g(tp["f1"]), g(abs(cent1)), g(tp["w2"]), g(tp["f2"]), g(abs(cent2)), g(sqrt(a_ / m_)), g(sqrt(b_ / J_))),
     "checklist": ["J = m kg^2 = 810", "equations of motion with the coupling term k_r l_2 - k_f l_1", "determinant to quadratic in omega^2", "both frequencies with units", "mode shapes or node positions"],
     "assumptions": ["The smudged symbol is read as the radius of gyration k_g = 0.9 m, so J = m k_g^2 = 810 kg m^2.", "Small angles; body rigid; tyre stiffness and damping ignored; l_2 = 1.5 m as given in the data."],
     "explain": ["A car on springs can move up and down and also nod nose up and down.", "If the front and rear springs 'balance' about the C.G. the two motions are independent. If not, one drags the other along.", "The answer is two frequencies, each a mix of bounce and pitch."],
     "examTip": "Sign convention first: say which way $x$ and $\\theta$ are positive. Do both equations from the same convention.",
     "figureHint": "Vehicle side view: C.G., front spring k_f at distance l_1, rear spring k_r at l_2, arrows for bounce x and pitch theta."},
    [ck("J = m kg^2", "1000*0.9**2", J_), ck("k11 = kf+kr", "18000+22000", a_), ck("k22 = kf l1^2 + kr l2^2", "18000*1**2+22000*1.5**2", b_), ck("k12 = kr l2 - kf l1", "22000*1.5-18000*1", c_)] + tp["chk"][3:] +
    [ck("uncoupled bounce", "sqrt(40000/1000)", sqrt(a_ / m_)), ck("uncoupled pitch", "sqrt(67500/810)", sqrt(b_ / J_))])

# ================================================================ ABSORBER NUMBERS
def dva_roots(mu):
    s = sqrt(mu * mu + 4 * mu)
    return (2 + mu - s) / 2, (2 + mu + s) / 2


Om = 3000 * 2 * pi / 60
m2_trial = 2.0
sumsq = (2500 / 3000) ** 2 + (3500 / 3000) ** 2
mu_t = sumsq - 2
m1_ = m2_trial / mu_t
r1sq_t = (2000 / 3000) ** 2
r2sq_t = 1 / r1sq_t
mu_n = r1sq_t + r2sq_t - 2
m2_n = mu_n * m1_
k2_n = m2_n * Om ** 2
ka_t = m2_trial * Om ** 2
rr1, rr2 = dva_roots(mu_n)
w1_new = 3000 * sqrt(rr1)
w2_new = 3000 * sqrt(rr2)
chk_abs = [
    ck("Omega = 3000 rpm in rad/s", "3000*2*pi/60", Om),
    ck("trial k2 = m2 Omega^2", "2*(3000*2*pi/60)**2", ka_t, ka_t * 1e-6),
    ck("sum of squared ratios", "(2500/3000)**2+(3500/3000)**2", sumsq),
    ck("mass ratio mu from trial", "(2500/3000)**2+(3500/3000)**2-2", mu_t),
    ck("main mass m1 = m2/mu", "2/((2500/3000)**2+(3500/3000)**2-2)", m1_, m1_ * 1e-6),
    ck("target r1^2 = (2000/3000)^2", "(2000/3000)**2", r1sq_t),
    ck("r2^2 = 1/r1^2 (tuned: product = 1)", "1/(2000/3000)**2", r2sq_t),
    ck("new mu = r1^2 + r2^2 - 2", "(2000/3000)**2+1/(2000/3000)**2-2", mu_n),
    ck("new absorber mass m2 = mu m1", "((2000/3000)**2+1/(2000/3000)**2-2)*2/((2500/3000)**2+(3500/3000)**2-2)", m2_n, 1e-4),
    ck("new absorber stiffness k2 = m2 Omega^2", "((2000/3000)**2+1/(2000/3000)**2-2)*2/((2500/3000)**2+(3500/3000)**2-2)*(3000*2*pi/60)**2", k2_n, k2_n * 1e-6),
    ck("verify: sum of roots of r^4-(2+mu)r^2+1", "(2000/3000)**2+1/(2000/3000)**2", 2 + mu_n),
    ck("new upper frequency in rpm", "3000/(2000/3000)", 3000 * sqrt(r2sq_t), 1e-6 * 4500),
]


def absorber_design(apps):
    steps = []
    if apps:
        steps.append(S("Applications of dynamic vibration absorbers (DVA): (i) reciprocating and rotating machines that run at one fixed speed, such as motors, pumps, compressors and generators; (ii) power transmission lines and cables (Stockbridge damper) and tall chimneys or towers against wind; (iii) engine crankshafts (torsional absorber, pendulum absorber) and helicopter rotors; (iv) building floors, bridges and tall buildings (tuned mass damper); (v) machine tools, gear boxes and ships. WHY: a DVA removes vibration at one troublesome forcing frequency without changing the main structure."))
    steps += [
        S("Step I: Convert speeds to rad/s. WHY: all frequency formulas use rad/s, and the machine problem speed is the forcing frequency.", r"$$\Omega=\frac{2\pi(3000)}{60}=%s\ \mathrm{rad/s}$$" % g(Om)),
        S("Step II: The trial absorber is tuned, $\\omega_a=\\sqrt{k_2/m_2}=\\Omega$. So $k_2=m_2\\Omega^2$ for the trial mass. WHY: tuning to the forcing frequency makes the main mass stand still at that speed.", r"$$k_{2,trial}=2(%s)^2=%s\ \mathrm{N/m}$$" % (g(Om), g(ka_t))),
        S("Step III: For a tuned absorber, $(\\omega/\\omega_a)^4-(2+\\mu)(\\omega/\\omega_a)^2+1=0$, $\\mu=m_2/m_1$. The two roots add to $2+\\mu$ and multiply to 1. WHY: this is the frequency equation of the 2-DOF system machine + absorber with $k_1/m_1=k_2/m_2$.",
          r"$$\left(\frac{\omega_1}{\omega_a}\right)^2+\left(\frac{\omega_2}{\omega_a}\right)^2=2+\mu$$"),
        S("Step IV: Use the trial data (2500 and 3500 rpm) to find the machine's equivalent mass. WHY: the sum relation involves only ratios of speeds, so rpm can be used directly.",
          r"$$\left(\tfrac{2500}{3000}\right)^2+\left(\tfrac{3500}{3000}\right)^2=%s\ \Rightarrow\ \mu=%s,\qquad m_1=\frac{m_2}{\mu}=\frac{2}{%s}=%s\ \mathrm{kg}$$" % (g(sumsq, 5), g(mu_t, 5), g(mu_t, 5), g(m1_))),
        S("Step V: Requirement: both natural speeds must lie outside 2000 to 4000 rpm. For a tuned absorber the roots multiply to 1, so $r_1^2r_2^2=1$. Choose the lower speed at the boundary, 2000 rpm. WHY: the smallest mass ratio that just clears the band is the cheapest absorber.",
          r"$$r_1^2=\left(\frac{2000}{3000}\right)^2=%s,\qquad r_2^2=\frac{1}{r_1^2}=%s\ \Rightarrow\ \omega_2=3000\sqrt{%s}=%s\ \mathrm{rpm}>4000$$" % (g(r1sq_t), g(r2sq_t), g(r2sq_t), g(3000 * sqrt(r2sq_t)))),
        S("Step VI: Required mass ratio from the sum relation.", r"$$\mu=r_1^2+r_2^2-2=%s+%s-2=%s$$" % (g(r1sq_t), g(r2sq_t), g(mu_n))),
        S("Step VII: Absorber mass and stiffness. WHY: $m_2=\\mu m_1$ and tuning $k_2=m_2\\Omega^2$.", r"$$m_2=\mu m_1=%s(%s)=%s\ \mathrm{kg},\qquad k_2=m_2\Omega^2=%s(%s)^2=%s\ \mathrm{N/m}$$" % (g(mu_n, 5), g(m1_), g(m2_n), g(m2_n), g(Om), g(k2_n))),
        S("CHECK: with $\\mu=%s$ the quadratic $r^4-%s\\,r^2+1=0$ gives $r^2=%s$ and $%s$, i.e. %s rpm and %s rpm: the lower one sits exactly on the 2000 rpm edge and the upper one is above 4000 rpm. For a safety margin choose a slightly larger absorber (mass ratio a little above %s), which pushes the lower speed below 2000 rpm." % (g(mu_n, 5), g(2 + mu_n, 5), g(rr1, 5), g(rr2, 5), g(w1_new), g(w2_new), g(mu_n, 4)))]
    return steps


def absorber_entry(rtype, of, note, apps):
    return entry("u3-t3", "numerical" if not apps else "mixed", rtype, of, note,
        {"asks": ("Name the applications of dynamic vibration absorbers, and then " if apps else "") + "design a tuned absorber (mass and stiffness) for a motor-generator set that vibrates violently at 3000 rpm, so that both natural speeds of the combined system fall outside the operating range 2000 to 4000 rpm. The 2 kg trial absorber with its two measured natural speeds (2500 and 3500 rpm) is used to find the mass of the machine.",
         "terms": [{"t": "DVA", "d": "Dynamic vibration absorber: an auxiliary spring-mass attached to a vibrating machine, tuned to the forcing frequency, so that the main mass stays still."},
                   {"t": "Tuned", "d": "The absorber's own natural frequency $\\sqrt{k_2/m_2}$ equals the forcing frequency."},
                   {"t": "Mass ratio", "d": "$\\mu=m_2/m_1$, absorber mass over main mass."}],
         "given": [r"operating range 2000 to 4000 rpm, problem speed $\Omega=3000$ rpm", r"trial absorber $m_2=2$ kg tuned to 3000 rpm", r"resulting natural speeds 2500 rpm and 3500 rpm"],
         "find": ["mass $m_2$ and stiffness $k_2$ of the new absorber", "machine mass $m_1$"],
         "formulas": [{"name": "Frequency equation, tuned absorber", "latex": r"$$r^4-(2+\mu)r^2+1=0,\quad r=\frac{\omega}{\omega_a}$$", "where": "omega natural frequency of the combined system (rad/s); omega_a = sqrt(k_2/m_2) absorber frequency (rad/s); mu = m_2/m_1"},
                      {"name": "Sum and product of roots", "latex": r"$$r_1^2+r_2^2=2+\mu,\qquad r_1^2r_2^2=1$$", "where": "r_1, r_2 the two frequency ratios"},
                      {"name": "Tuning", "latex": r"$$k_2=m_2\Omega^2$$", "where": "Omega forcing (problem) frequency (rad/s); m_2 absorber mass (kg); k_2 absorber stiffness (N/m)"}],
         "why": "Tuning makes the main mass motion zero at 3000 rpm, but it replaces one resonance by two, one below and one above 3000 rpm. A heavier absorber spreads the two resonances further apart, so the mass ratio is chosen to push them outside the running range.",
         "steps": absorber_design(apps),
         "answer": "m_1 = %s kg (machine); new absorber m_2 = %s kg, k_2 = %s N/m (mu = %s); new natural speeds %s rpm and %s rpm." % (g(m1_), g(m2_n), g(k2_n), g(mu_n, 4), g(w1_new), g(w2_new)),
         "checklist": ["applications (for the 14-mark version)", "tuned absorber: k_2 = m_2 Omega^2", "sum of squared ratios gives mu and then m_1", "product of roots = 1, boundary 2000 rpm gives 4500 rpm", "m_2 = mu m_1 and k_2 with units"],
         "assumptions": ["The absorber stays tuned to 3000 rpm (k_2/m_2 = Omega^2).", "The sum relation is used for the trial data (product of the trial speeds is 0.945, not exactly 1, because the quoted speeds are rounded); this is the standard textbook route.", "The new natural speeds are placed at the edge of the range (2000 rpm and 4500 rpm), so any larger mass ratio also works.", "m_1 is the effective mass of the vibrating machine."],
         "explain": ["The absorber kills vibration only at its tuned frequency.", "It adds two new resonances close to the tuned one. A bigger absorber pushes them further apart.", "So we need an absorber heavy enough that 3000 rpm becomes a safe 'valley' between two resonances that are both outside the 2000 to 4000 rpm range."],
         "examTip": "Do the trial part first (it gives the machine mass). Then state the design condition in one line: roots product 1, lower root at the range limit.",
         "figureHint": "Machine mass m_1 on spring k_1 with absorber m_2 on spring k_2 attached; then the amplitude vs frequency sketch showing the two peaks either side of 3000 rpm and the shaded operating range 2000 to 4000."},
        chk_abs)


P["19-3b"] = absorber_entry("none", None, "First appearance in the end-sems (Nov 2019) with the applications part; the MST-2 2019 paper set the same data at 10 marks.", True)
P["m19b-3"] = absorber_entry("exact", "19-3b", "Same motor-generator absorber problem (same data) as the Nov 2019 end-sem; this version has no applications part.", False)

# ================================================================ DOUBLE PENDULUM
gv, mp, Lp, ap, kp = 9.81, 1.0, 1.0, 0.5, 100.0
lam1p = gv / Lp
lam2p = gv / Lp + 2 * kp * ap ** 2 / (mp * Lp ** 2)


def pendulum(rtype, of, note, orth):
    steps = [
        S("Step I: Coordinates and assumptions. Two equal pendulums (mass $m$ on a light rod of length $L$), joined by a spring $k$ at distance $a$ from the supports. Small angles, so $\\sin\\theta\\approx\\theta$ and the spring stretch is $a(\\theta_1-\\theta_2)$. WHY: small angles make the equations linear."),
        S("Step II: Moment equation about the support of pendulum 1. Forces: weight $mg$ (restoring moment $mgL\\theta_1$), spring force $ka(\\theta_1-\\theta_2)$ at distance $a$. WHY: rotation about the support, torque = $J\\ddot\\theta$ with $J=mL^2$.", r"$$mL^2\ddot\theta_1=-mgL\theta_1-ka^2(\theta_1-\theta_2)$$"),
        S("Step III: Same for pendulum 2. WHY: the spring pulls it with the equal and opposite force.", r"$$mL^2\ddot\theta_2=-mgL\theta_2+ka^2(\theta_1-\theta_2)$$"),
        S("Step IV: Equations of motion in matrix form. WHY: standard $[M]\\ddot\\theta+[K]\\theta=0$.", r"$$\begin{bmatrix}mL^2&0\\0&mL^2\end{bmatrix}\begin{Bmatrix}\ddot\theta_1\\\ddot\theta_2\end{Bmatrix}+\begin{bmatrix}mgL+ka^2&-ka^2\\-ka^2&mgL+ka^2\end{bmatrix}\begin{Bmatrix}\theta_1\\\theta_2\end{Bmatrix}=\{0\}$$"),
        S("Step V: Frequency equation with $\\theta_i=\\Theta_i\\sin\\omega t$. WHY: non-zero amplitudes need a zero determinant.", r"$$(mgL+ka^2-mL^2\omega^2)^2-(ka^2)^2=0\ \Rightarrow\ mgL+ka^2-mL^2\omega^2=\pm ka^2$$"),
        S("Step VI: Natural frequencies. WHY: take the minus sign for the lower root, plus for the higher.", r"$$\omega_1^2=\frac{g}{L},\qquad \omega_2^2=\frac{g}{L}+\frac{2ka^2}{mL^2}$$"),
        S("Step VII: Amplitude ratios from row 1, $\\Theta_2/\\Theta_1=(mgL+ka^2-mL^2\\omega^2)/ka^2$. WHY: ratio of amplitudes in each mode.", r"$$\text{Mode 1 }(\omega_1):\ \frac{\Theta_2}{\Theta_1}=\frac{ka^2}{ka^2}=+1,\qquad \text{Mode 2 }(\omega_2):\ \frac{\Theta_2}{\Theta_1}=\frac{-ka^2}{ka^2}=-1$$"),
        S("Step VIII: Meaning. Mode 1: the pendulums swing together, the spring stays unstretched, so the frequency is that of a single pendulum $\\sqrt{g/L}$. Mode 2: they swing in opposition and the spring adds stiffness. WHY: physical reading of the ratios."),
    ]
    if orth:
        steps += [
            S("Step IX: Orthogonality. Mode vectors $\\{\\phi_1\\}=\\{1,1\\}^T$, $\\{\\phi_2\\}=\\{1,-1\\}^T$. Mass condition: WHY: for $i\\neq j$ the products $\\{\\phi_i\\}^T[M]\\{\\phi_j\\}$ and $\\{\\phi_i\\}^T[K]\\{\\phi_j\\}$ must vanish.", r"$$\{\phi_1\}^T[M]\{\phi_2\}=mL^2(1)(1)+mL^2(1)(-1)=0$$"),
            S("Step X: Stiffness condition. First $[K]\\{\\phi_2\\}$, then the product with $\\{\\phi_1\\}^T$.", r"$$[K]\{\phi_2\}=\begin{Bmatrix}(mgL+ka^2)+ka^2\\-ka^2-(mgL+ka^2)\end{Bmatrix}=(mgL+2ka^2)\begin{Bmatrix}1\\-1\end{Bmatrix},\quad \{\phi_1\}^T[K]\{\phi_2\}=(mgL+2ka^2)(1-1)=0$$"),
            S("Step XI: Both conditions hold, so the two mode shapes are orthogonal with respect to $[M]$ and $[K]$. WHY: this is what allows modal decoupling.")]
    steps.append(S("CHECK: when $k=0$ the second frequency falls to $\\omega_1=\\sqrt{g/L}$ (two free pendulums). $\\omega_2>\\omega_1$ always. With sample numbers $m=1$, $L=1$ m, $a=0.5$ m, $k=100$ N/m, $g=9.81$: $\\omega_1^2=%s$, $\\omega_2^2=%s\\ (\\mathrm{rad/s})^2$." % (g(lam1p), g(lam2p))))
    chk = [ck("sample omega1^2 = g/L", "9.81/1", lam1p), ck("sample omega2^2 = g/L + 2 k a^2/(m L^2)", "9.81/1+2*100*0.5**2/(1*1**2)", lam2p),
           ck("sample det root: (mgL+ka^2) - mL^2 w2^2 = -k a^2", "(1*9.81*1+100*0.5**2)-1*1**2*(9.81+2*100*0.5**2/1)", -kp * ap ** 2),
           ck("mass orthogonality 1*1 + 1*(-1)", "1*1+1*(-1)", 0.0, 1e-9)]
    if orth:
        chk.append(ck("stiffness orthogonality: (K phi2)=(mgL+2ka^2)(1,-1), dot (1,1)", "(1*9.81*1+100*0.5**2+100*0.5**2)*(1-1)", 0.0, 1e-9))
    cl = ["small-angle moment equations for both pendulums", "matrix form with M and K", "omega_1^2 = g/L and omega_2^2 = g/L + 2 k a^2/(m L^2)", "amplitude ratios +1 and -1"]
    if orth:
        cl.append("orthogonality shown for M and for K")
    return entry("u3-t1", "mixed", rtype, of, note,
        {"asks": "Derive the equations of motion of the two pendulums coupled by a spring, then get the two natural frequencies and the amplitude ratio in each mode" + (", and show that the two mode shapes are orthogonal." if orth else "."),
         "terms": [T_DOF, T_MODE, T_MAT, {"t": "Orthogonal", "d": "Two mode vectors are orthogonal with respect to [M] and [K] when the products $\\phi_i^T M\\phi_j$ and $\\phi_i^T K\\phi_j$ are zero for $i\\ne j$."}],
         "given": [r"two equal pendulums: mass $m$, length $L$", r"spring $k$ at distance $a$ from the supports", r"angles $\theta_1$, $\theta_2$ from the vertical, gravity $g$"],
         "find": ["equations of motion", "natural frequencies $\\omega_1$, $\\omega_2$", "amplitude ratios" + (", orthogonality" if orth else "")],
         "formulas": [{"name": "Moment equation", "latex": r"$$mL^2\ddot\theta_1+(mgL+ka^2)\theta_1-ka^2\theta_2=0$$", "where": "m mass (kg); L rod length (m); a spring position (m); k spring stiffness (N/m); g gravity (m/s^2)"},
                      {"name": "Natural frequencies", "latex": r"$$\omega_1^2=\frac gL,\quad \omega_2^2=\frac gL+\frac{2ka^2}{mL^2}$$", "where": "same symbols"},
                      {"name": "Orthogonality", "latex": r"$$\{\phi_i\}^T[M]\{\phi_j\}=0,\ \ \{\phi_i\}^T[K]\{\phi_j\}=0\ (i\ne j)$$", "where": "phi_i mode vector of mode i"}],
         "why": "Gravity gives each pendulum its own restoring moment. The spring couples them: it only acts when the two angles differ. Swinging together does not stretch the spring (so the frequency is $\\sqrt{g/L}$); swinging opposite stretches it by $2a\\theta$ (so the frequency is higher).",
         "steps": steps,
         "answer": "omega_1 = sqrt(g/L) with amplitude ratio Theta2/Theta1 = +1; omega_2 = sqrt(g/L + 2 k a^2/(m L^2)) with ratio -1" + ("; mode shapes are orthogonal." if orth else "."),
         "checklist": cl,
         "assumptions": ["Small oscillations, rods massless, spring horizontal at rest and unstretched when both angles are zero.", "No numerical data in the paper; the check line uses sample values (m=1 kg, L=1 m, a=0.5 m, k=100 N/m, g=9.81) only to test the formulas."],
         "explain": ["Two equal swings: if both swing together the spring is idle.", "If they swing against each other the spring is squeezed and stretched, giving a faster frequency.", "Because the two pendulums are equal, the modes are simply (1, 1) and (1, -1)."],
         "examTip": "State small-angle assumption, draw the free body diagram with the spring force $ka(\\theta_1-\\theta_2)$, then write both equations before the matrix.",
         "figureHint": "Two pendulums of length L and mass m, angles theta_1 and theta_2, spring k at distance a from each support, with the free-body diagram of pendulum 1 showing mg, spring force and the moment arm a."},
        chk)


P["23-3d"] = pendulum("none", None, "First appearance in the list (Dec 2023, as the OR choice of Q3). Same figure as 2019.", False)
P["19-3a"] = pendulum("exact", "23-3d", "Same double pendulum as Dec 2023; the 2019 version also asks to show orthogonality of the mode shapes.", True)

# ================================================================ THEORY ENTRIES
def th(topic, marks_note, rtype, of, note, asks, why, steps, answer, checklist, tip, fig=None, terms=None, expl=None, check=None, assumptions=None):
    sol = {"asks": asks, "terms": terms or [], "why": why, "steps": steps, "answer": answer, "checklist": checklist,
           "assumptions": assumptions or ["Standard textbook treatment (Rao, Thomson, Grover); no faculty notes exist for this course on file."],
           "explain": expl or [], "examTip": tip}
    if fig:
        sol["figureHint"] = fig
    return entry(topic, "theory", rtype, of, note, sol, check)


# ---- 25-3a orthogonality
P["25-3a"] = th("u3-t4", 2, "none", None, "First appearance (Nov-Dec 2025).",
    "Write the orthogonality conditions of the mode shapes with respect to the mass matrix [M] and the stiffness matrix [K].",
    "The natural modes of an undamped system do not exchange energy. This is written as zero cross products, and it lets the equations of motion be split into independent one-DOF equations.",
    [S("Let $\\{\\phi_i\\}$ and $\\{\\phi_j\\}$ be the mode shapes of two different natural frequencies $\\omega_i\\neq\\omega_j$ of $[M]\\{\\ddot x\\}+[K]\\{x\\}=0$. WHY: each mode satisfies $[K]\\{\\phi_i\\}=\\omega_i^2[M]\\{\\phi_i\\}$."),
     S("Orthogonality with respect to the mass matrix: WHY: kinetic energy of mode $i$ does not flow into mode $j$.", r"$$\{\phi_i\}^T[M]\{\phi_j\}=0\qquad (i\neq j)$$"),
     S("Orthogonality with respect to the stiffness matrix: WHY: no strain energy exchange between different modes.", r"$$\{\phi_i\}^T[K]\{\phi_j\}=0\qquad (i\neq j)$$"),
     S("For $i=j$ the products are non-zero and define the modal mass $M_i$ and modal stiffness $K_i$; their ratio is the squared natural frequency.", r"$$\{\phi_i\}^T[M]\{\phi_i\}=M_i,\quad \{\phi_i\}^T[K]\{\phi_i\}=K_i,\quad \omega_i^2=\frac{K_i}{M_i}$$"),
     S("Proof in one line: premultiply $[K]\\phi_i=\\omega_i^2[M]\\phi_i$ by $\\phi_j^T$, and $[K]\\phi_j=\\omega_j^2[M]\\phi_j$ by $\\phi_i^T$, subtract (using symmetry of $[M]$, $[K]$) to get $(\\omega_i^2-\\omega_j^2)\\,\\phi_j^T[M]\\phi_i=0$."),
     S("CHECK: for the 2-DOF chain with $m_1=m_2$, $\\phi_1=\\{1,1\\}^T$, $\\phi_2=\\{1,-1\\}^T$: $\\phi_1^T[M]\\phi_2=m(1-1)=0$.")],
    "phi_i^T [M] phi_j = 0 and phi_i^T [K] phi_j = 0 for i not equal to j; for i = j they give M_i and K_i, with omega_i^2 = K_i / M_i.",
    ["both conditions written (M and K)", "condition i not equal to j stated", "i = j gives modal mass and stiffness", "relation omega_i^2 = K_i/M_i"],
    "Write both equations with the words 'for i not equal to j'. Two marks: one per matrix.",
    terms=[T_MAT, {"t": "Mode shape", "d": "The vector of amplitude ratios in one normal mode."}],
    expl=["Different modes are independent of each other: no energy moves between them.", "This is why we can solve each mode as a separate single-DOF problem."])

# ---- FRF family
FRF_STEPS_SHORT = [
    S("Frequency Response Function (FRF) $H(\\omega)$: the ratio of the response (displacement, velocity or acceleration) to the applied harmonic force, as a function of frequency; a complex number with magnitude and phase.", r"$$H_{ij}(\omega)=\frac{X_i(\omega)}{F_j(\omega)}$$"),
    S("Point (driving-point) FRF: the response is measured at the same point and in the same direction as the force is applied, so $i=j$, $H_{ii}$."),
    S("Cross (transfer) FRF: the response is measured at a different point from the force, so $i\\neq j$, $H_{ij}$."),
    S("Point FRF has a peak (resonance) followed by an anti-resonance (dip) between every pair of neighbouring modes. A cross FRF need not show the dips, and its peaks carry the signs of the mode shape. WHY: in a point FRF all modal contributions have the same sign; in a cross FRF they can differ."),
    S("By reciprocity (Maxwell) $H_{ij}=H_{ji}$ for a linear system, so one row or column of the FRF matrix is enough to get the mode shapes.")]

P["25-3b"] = th("u3-t4", 2, "none", None, "First appearance in the list (Nov-Dec 2025, 2 marks); the 5-mark Dec 2023 version and the 2026 and 2025 MST repeats follow.",
    "Differentiate between a point FRF and a cross FRF.",
    "A frequency response function links output to input. Whether input and output are at the same point or at two points decides its shape.",
    [FRF_STEPS_SHORT[1], FRF_STEPS_SHORT[2],
     S("Shape: the point FRF $H_{ii}$ shows alternating resonance peaks and anti-resonance dips; the cross FRF $H_{ij}$ need not have a dip between every pair of peaks. WHY: modal terms add with the same sign in $H_{ii}$ but with the sign of $\\phi_i\\phi_j$ in $H_{ij}$."),
     S("CHECK: point FRF: hammer and accelerometer at the same point; cross FRF: at different points; $H_{ij}=H_{ji}$.")],
    "Point FRF: input and output at the same point (H_ii), peaks alternate with anti-resonances. Cross FRF: input and output at different points (H_ij), no necessary anti-resonance; H_ij = H_ji.",
    ["definition of point FRF (i = j)", "definition of cross FRF (i not equal j)", "one difference in shape (anti-resonance)"],
    "Two lines each with the indices i = j and i not equal j. A small diagram of hammer and sensor positions earns the second mark.",
    terms=[{"t": "FRF", "d": "Frequency response function, output over input in the frequency domain."}],
    fig="Beam with points 1, 2, 3: hammer at 1 and accelerometer at 1 (point FRF), hammer at 1 and accelerometer at 2 (cross FRF).")

P["23-3b"] = th("u3-t4", 5, "concept", "25-3b", "Same topic as 25-3b at 5 marks (Dec 2023): define FRF and differentiate point and cross FRF with diagrams.",
    "Define the frequency response function and differentiate point FRF from cross FRF using diagrams.",
    "The FRF is the basic measurement of experimental modal analysis; the two types differ by where the force and the sensor are placed.",
    FRF_STEPS_SHORT + [
        S("Diagram 1 (point FRF): a structure with a hammer and an accelerometer at point 1. Diagram 2 (cross FRF): hammer at point 1, accelerometer at point 2. WHY: the diagrams show the difference in one look."),
        S("Table: point FRF: same location; peak then dip; imaginary part keeps one sign. Cross FRF: different location; no dip needed; sign follows the mode shape, which is how the mode shape is extracted."),
        S("CHECK: $H_{11}$ is a point FRF, $H_{21}=H_{12}$ is a cross FRF; for $n$ points the FRF matrix is $n\\times n$ and symmetric.")],
    "FRF = response/force vs frequency. Point FRF H_ii (force and response at the same point, alternating peaks and dips); cross FRF H_ij (different points, H_ij = H_ji).",
    ["definition of FRF", "point FRF with i = j", "cross FRF with i not equal j", "two diagrams", "reciprocity H_ij = H_ji"],
    "Draw the two diagrams side by side and mark the hammer with an arrow and the accelerometer with a small box.",
    terms=[{"t": "Receptance, mobility, accelerance", "d": "FRF when the response is displacement, velocity or acceleration."}],
    fig="Two sketches of a beam: hammer and accelerometer at one point; hammer at one point and accelerometer at another.")

P["m26b-3b"] = th("u3-t4", 5, "exact", "25-3b", "Same words as 25-3b with 5 marks (MST-2 Oct 2026).",
    "Differentiate between point and cross frequency response functions (5 marks: give definitions, shape, use).",
    "The two FRF types answer different questions: point FRF finds natural frequencies, cross FRF finds mode shapes.",
    FRF_STEPS_SHORT + [S("Use: point FRF gives the natural frequencies and damping; cross FRFs give the mode-shape signs and relative amplitudes. WHY: the peak heights at different points compare the amplitudes of the mode."),
                       S("CHECK: point FRF $i=j$, cross FRF $i\\neq j$.")],
    "Point FRF: same point for force and response (H_ii). Cross FRF: different points (H_ij). Point FRF has anti-resonances, cross FRF carries mode-shape sign; H_ij = H_ji.",
    ["both definitions with indices", "difference in shape", "difference in use", "reciprocity"],
    "Five marks: write definitions, two differences and one use.",
    terms=[{"t": "FRF", "d": "Frequency response function."}])

P["m25b-1or"] = th("u3-t4", 10, "none", None, "First appearance (MST-2 Oct 2025): five short definitions.",
    "Define five terms of experimental modal testing: FRF, cross FRF, accelerometer sensitivity (with unit), impact hammer sensitivity (with unit) and modal analysis. Two marks each.",
    "These are the basic words used when a structure is tested with a hammer and an accelerometer.",
    [S("(i) Frequency response function (FRF): ratio of the response (displacement, velocity or acceleration) to the applied force in the frequency domain, $H(\\omega)=X(\\omega)/F(\\omega)$; complex, with magnitude and phase."),
     S("(ii) Cross FRF: FRF $H_{ij}$ with the response measured at point $i$ and the force applied at a different point $j$ ($i\\neq j$); $H_{ij}=H_{ji}$."),
     S("(iii) Accelerometer sensitivity: electrical output per unit acceleration. Unit: mV per m/s$^2$ (or mV/g; for a charge type, pC per m/s$^2$). WHY: it converts the voltage on the analyser back to acceleration.", r"$$S_a=\frac{\text{output voltage (mV)}}{\text{acceleration (m/s}^2)}\ \ \mathrm{mV/(m/s^2)}$$"),
     S("(iv) Impact hammer sensitivity: electrical output of its force sensor per unit force. Unit: mV per N (mV/N, or mV/lbf). WHY: it converts the voltage into the force that excited the structure.", r"$$S_h=\frac{\text{output voltage (mV)}}{\text{force (N)}}\ \ \mathrm{mV/N}$$"),
     S("(v) Modal analysis: the process of determining the modal parameters of a structure (natural frequencies, damping ratios and mode shapes), either analytically from $[M]$ and $[K]$ or experimentally by measuring FRFs and curve fitting."),
     S("CHECK: five definitions, two units: mV/(m/s$^2$) for the accelerometer and mV/N for the hammer.")],
    "FRF = X/F; cross FRF = response and force at different points; accelerometer sensitivity mV/(m/s^2) (or mV/g); hammer sensitivity mV/N; modal analysis = finding natural frequencies, damping and mode shapes.",
    ["five definitions", "units mV/(m/s^2) and mV/N", "modal parameters named"],
    "Two lines per part; write the unit in brackets at once. Accelerometer: per acceleration. Hammer: per force.",
    terms=[{"t": "Modal parameters", "d": "Natural frequency, damping ratio and mode shape."}])

# ---- semi-definite
P["24-3b"] = th("u3-t1", 2, "none", None, "First appearance (Nov 2024).",
    "What is a semi-definite (unrestrained, degenerate) vibration system?",
    "A system with no fixed support can move as a whole without any spring being stretched; this motion has zero frequency.",
    [S("Definition: a system that is not tied to a fixed support, so it can move as a rigid body, is called semi-definite (unrestrained or degenerate)."),
     S("One of its natural frequencies is zero (the rigid-body mode), so the stiffness matrix is singular, $|[K]|=0$. WHY: moving the whole system stretches no spring, so there is no restoring force.", r"$$\omega_1=0,\qquad |[K]|=0$$"),
     S("Examples: two rotors on a free shaft (a turbine and generator), two railway coaches joined by a coupling, an aircraft in flight, a ship. For an $n$-DOF system the other $n-1$ frequencies are non-zero."),
     S("CHECK: 2-DOF free system $\\omega^2\\{0,\\ (1/J_1+1/J_2)k\\}$: one zero root, and the rigid-body mode has equal amplitudes.")],
    "A semi-definite system is unrestrained: it can move as a rigid body, one natural frequency is zero and the stiffness matrix is singular. Example: two rotors on a free shaft.",
    ["definition", "zero frequency / singular K", "an example"],
    "Mention 'zero natural frequency' and 'rigid-body motion': those two phrases carry the marks.",
    terms=[{"t": "Rigid-body mode", "d": "Motion of the whole system with no deformation; frequency zero."}])

# ================================================================ DVA THEORY
MUS = [0.05, 0.1, 0.2, 0.5, 1.0]
rows = []
for mu_ in MUS:
    a1, a2 = dva_roots(mu_)
    rows.append((mu_, sqrt(a1), sqrt(a2)))
tab = r"$$\begin{array}{c|ccc}\mu & \omega_1/\omega_a & \omega_2/\omega_a & \text{band width}\\\hline " + r"\\ ".join("%s & %s & %s & %s" % (g(m_, 3), g(a, 4), g(b, 4), g(b - a, 4)) for m_, a, b in rows) + r"\end{array}$$"
mu_c = 0.2
c1, c2 = dva_roots(mu_c)
dva_chk = [ck("mu=0.2 lower root r1^2", "((2+0.2)-sqrt(0.2**2+4*0.2))/2", c1), ck("mu=0.2 upper root r2^2", "((2+0.2)+sqrt(0.2**2+4*0.2))/2", c2),
           ck("product of roots = 1", "(((2+0.2)-sqrt(0.2**2+4*0.2))/2)*(((2+0.2)+sqrt(0.2**2+4*0.2))/2)", 1.0),
           ck("sum of roots = 2+mu", "((2+0.2)-sqrt(0.2**2+4*0.2))/2+((2+0.2)+sqrt(0.2**2+4*0.2))/2", 2.2),
           ck("mu=1: omega1/omega_a", "sqrt(((2+1)-sqrt(1+4))/2)", rows[-1][1]), ck("mu=1: omega2/omega_a", "sqrt(((2+1)+sqrt(1+4))/2)", rows[-1][2])]

D1 = S("Definition: a dynamic vibration absorber (DVA) is an auxiliary spring-mass system $(m_2,k_2)$ attached to a vibrating main system $(m_1,k_1)$ so that the main mass has zero (or very small) vibration at one chosen forcing frequency. The undamped DVA is effective only at that frequency.")
D2 = S("Model and equations of motion for a force $F_0\\sin\\omega t$ on the main mass. WHY: Newton's law on each mass; the absorber spring is stretched by $x_2-x_1$.",
       r"$$m_1\ddot x_1+(k_1+k_2)x_1-k_2x_2=F_0\sin\omega t,\qquad m_2\ddot x_2+k_2(x_2-x_1)=0$$")
D3 = S("Steady-state amplitudes with $x_i=X_i\\sin\\omega t$. WHY: after the transient dies out the masses move at the forcing frequency.",
       r"$$X_1=\frac{(k_2-m_2\omega^2)F_0}{\Delta},\quad X_2=\frac{k_2F_0}{\Delta},\quad \Delta=(k_1+k_2-m_1\omega^2)(k_2-m_2\omega^2)-k_2^2$$")
D4 = S("Absorber action: if $\\omega^2=k_2/m_2$ then $X_1=0$ and $X_2=-F_0/k_2$. The absorber spring force $k_2X_2=-F_0$ exactly cancels the applied force. WHY: this is the whole principle: the absorber pushes back on the main mass with an equal and opposite force.")
D5 = S("Non-dimensional form for a tuned absorber ($\\omega_a=\\sqrt{k_2/m_2}=\\omega_1=\\sqrt{k_1/m_1}$), $\\mu=m_2/m_1$, $r=\\omega/\\omega_1$, $\\delta_{st}=F_0/k_1$. WHY: one set of curves covers every size of system.",
       r"$$\frac{X_1}{\delta_{st}}=\frac{1-r^2}{(1+\mu-r^2)(1-r^2)-\mu},\qquad \frac{X_2}{\delta_{st}}=\frac{1}{(1+\mu-r^2)(1-r^2)-\mu}$$")
D6 = S("Plot of $X_1/\\delta_{st}$ and $X_2/\\delta_{st}$ against $r$: the main-mass curve starts at 1 at $r=0$, rises to a resonance peak at $r_1<1$, falls to ZERO at $r=1$ (the anti-resonance, the working point), rises to a second peak at $r_2>1$, and then decays. The absorber-mass curve has the same two peaks, no zero, and at $r=1$ its amplitude is $\\delta_{st}/\\mu$ in opposite phase. WHY: two peaks appear because the absorber turns the 1-DOF system into a 2-DOF system with two resonances.")
D7 = S("Natural frequencies of the combined system: the denominator zero gives the frequency equation. WHY: these are the new resonances the absorber creates.",
       r"$$r^4-(2+\mu)r^2+1=0\ \Rightarrow\ r_{1,2}^2=\left(1+\frac\mu2\right)\mp\sqrt{\mu+\frac{\mu^2}{4}}$$")
D8 = S("Effect of mass ratio $\\mu$ on the two natural frequencies (computed): as $\\mu$ grows, $\\omega_1$ moves down and $\\omega_2$ moves up, the gap between them widens. WHY: a heavier absorber couples more strongly to the main mass. At $\\mu=0$ both frequencies coincide at $\\omega_a$.", tab)
D9 = S("Plot: $\\omega_1/\\omega_a$ and $\\omega_2/\\omega_a$ against $\\mu$: two curves starting together at 1 for $\\mu=0$ and diverging, the lower falling and the upper rising; the product of the squares always equals 1.")
D10 = S("Limitations: effective only in a narrow band around the tuned frequency; if the machine speed varies, it can hit one of the two new resonances, and an undamped absorber then gives infinite amplitude. Remedy: a damped absorber, a larger $\\mu$ (typically 0.05 to 0.25) and operation between $r_1$ and $r_2$.")
D11 = S("CHECK: at $r=1$ the numerator $1-r^2$ is zero so $X_1=0$; the roots multiply to 1 and add to $2+\\mu$ (for $\\mu=0.2$: $r_1^2=%s$, $r_2^2=%s$)." % (g(c1, 4), g(c2, 4)))

DFIG = "Left: sketch of the two-mass model (m_1, k_1 with m_2, k_2 hanging on it, force F_0 sin(omega t)). Right: amplitude ratio vs r with two peaks on either side of r = 1 and a zero for the main mass at r = 1; absorber curve above it. A second small graph of omega_1/omega_a and omega_2/omega_a against mu."
DTERMS = [{"t": "DVA", "d": "Dynamic vibration absorber (a tuned auxiliary spring-mass)."}, {"t": "Mass ratio", "d": "$\\mu=m_2/m_1$."}, {"t": "Tuned", "d": "Absorber natural frequency equals the forcing frequency."}]
DEXP = ["Think of a child on a swing who is pushed at the wrong time: a second mass on a spring pushes back at exactly the right time and cancels the push.", "At the tuned speed the main mass stands still and the small mass moves for it.", "The price: two new resonances, so the absorber works only in a narrow speed band."]

P["25-3e"] = th("u3-t3", 7, "none", None, "First appearance (Nov-Dec 2025, OR part): the 7-mark note with both plots and the mass-ratio effect.",
    "Write a note on the undamped dynamic vibration absorber: give the principle, the amplitude plots of main and auxiliary mass against frequency ratio, and the effect of mass ratio on the two natural frequencies.",
    "The DVA is the standard cure for one troublesome forcing frequency. The note must show why it works (force balance), what the plots look like and what price is paid (two new resonances).",
    [D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11],
    "Undamped DVA: main mass amplitude is zero at omega = sqrt(k_2/m_2) because the absorber force cancels F_0; two new resonances r_1 < 1 < r_2 appear from r^4 - (2+mu) r^2 + 1 = 0; increasing mu widens the gap between them.",
    ["definition and principle (X_1 = 0)", "equations of motion and amplitudes", "plot of X_1 and X_2 vs frequency ratio with labels", "frequency equation and two roots", "effect of mu with plot or table", "limitation"],
    "Draw the response graph first and label the zero at r = 1 and the two peaks. Then the mass-ratio plot. These two figures carry most of the 7 marks.",
    fig=DFIG, terms=DTERMS, expl=DEXP, check=dva_chk)

P["24-3e"] = th("u3-t3", 7, "concept", "25-3e", "Same plots as 25-3e (Nov 2024, OR part), without the mass-ratio part.",
    "Plot the response of the main mass and the auxiliary mass of an undamped DVA against frequency ratio and explain the plots.",
    "The two curves tell the whole story: zero motion of the main mass at the tuned frequency and two resonance peaks.",
    [D1, D5, D6, D4, D7, D10, S("CHECK: the main-mass curve crosses zero at $r=1$ and the absorber curve at $r=1$ equals $\\delta_{st}/\\mu$; roots multiply to 1.")],
    "Main mass: zero at r = 1, peaks at r_1 < 1 and r_2 > 1. Absorber mass: same peaks, amplitude delta_st/mu at r = 1 in opposite phase.",
    ["both curves drawn and labelled", "zero amplitude of main mass at r = 1", "two resonance peaks", "absorber amplitude at r = 1 equals delta_st/mu", "explanation of the force balance"],
    "Plot both curves on one axis, mark the zero, the two peaks and r = 1 on the x-axis.",
    fig=DFIG, terms=DTERMS, expl=DEXP, check=dva_chk[:4])

P["23-3c"] = th("u3-t3", 5, "concept", "25-3e", "Same plot question (Dec 2023, 5 marks).",
    "Plot the amplitude ratio of the main mass and the auxiliary mass against frequency ratio and explain them.",
    "The same two curves as the 7-mark note, with fewer points for 5 marks.",
    [D1, D5, D6, D4, S("CHECK: $X_1=0$ at $r=1$ and $X_2=-\\delta_{st}/\\mu$ there.")],
    "Main mass curve falls to zero at r = 1 between two peaks; absorber curve has the same peaks and equals delta_st/mu at r = 1.",
    ["definition", "two curves labelled", "zero amplitude at r = 1", "two resonance peaks"],
    "Draw the graph with r on the x-axis and amplitude ratio on the y-axis, both curves, labelled.",
    fig=DFIG, terms=DTERMS, expl=DEXP, check=dva_chk[:4])

P["18-3b"] = th("u3-t3", 7, "concept", "25-3e", "Oldest appearance (Nov 2018): note on the undamped DVA with frequency response plots.",
    "Write a note on the undamped dynamic vibration absorber using suitable frequency response plots.",
    "Same content as the 2025 note: principle, equations, plots, natural frequencies, limitations.",
    [D1, D2, D3, D4, D5, D6, D7, D10, D11],
    "Undamped DVA: X_1 = 0 at omega = sqrt(k_2/m_2), two new resonances, effective only in a narrow band.",
    ["principle", "equations and amplitudes", "frequency response plots", "frequency equation", "limitation"],
    "Open with the one-line definition, then the equations, then the plot. Keep the five formulas in order.",
    fig=DFIG, terms=DTERMS, expl=DEXP, check=dva_chk[:4])

# ---- sensors
P["m26b-3a"] = th("u3-t4", 5, "none", None, "First appearance (MST-2 Oct 2026).",
    "Write about the different response sensors and excitation sensors used in experimental modal testing of structures and machinery.",
    "An FRF needs two measurements: the force that goes in (excitation) and the motion that comes out (response). Each has its own sensor.",
    [S("Experimental modal testing: excite the structure (hammer or shaker), measure the force and the response, and compute the FRF with an FFT (Fast Fourier Transform) analyser. Two groups of sensors are used."),
     S("Response sensors: (i) accelerometer: piezoelectric (ICP/IEPE or charge type) or MEMS, the most common; output in mV per m/s$^2$; light, wide frequency range. (ii) Velocity transducer (moving coil) for low frequency. (iii) Displacement sensors: eddy-current proximity probe and LVDT (linear variable differential transformer) for low frequency and shafts. (iv) Non-contact laser Doppler vibrometer for light or rotating parts. (v) Strain gauges for strain."),
     S("Excitation (force) sensors: (i) force transducer (piezoelectric quartz) mounted between the shaker and the structure; (ii) impact hammer with a built-in force sensor and interchangeable tips (rubber, plastic, steel) that set the frequency range; (iii) impedance head: force sensor plus accelerometer at the driving point; (iv) load cell for low-frequency static or slow loads. Output mV per N."),
     S("Excitation devices: electro-dynamic shaker for sine, random or sweep excitation; impact hammer for quick tests."),
     S("Signal chain: sensor, charge amplifier or signal conditioner, anti-aliasing filter, ADC (analogue to digital converter), FFT analyser, modal software. WHY: the weak sensor signal needs conditioning before it is digitised."),
     S("CHECK: two groups named (response and excitation), each with named sensors and units (mV/(m/s$^2$), mV/N).")],
    "Response sensors: accelerometer, velocity transducer, proximity probe and LVDT, laser vibrometer, strain gauge. Excitation sensors: force transducer, impact hammer with force sensor, impedance head, load cell (with shaker or hammer as exciters).",
    ["response sensors named with one line each", "excitation sensors named", "units of sensitivity", "signal chain"],
    "Make two headings, response and excitation, and put 3 named sensors under each.",
    fig="Block diagram: exciter (hammer or shaker) with force sensor, structure, accelerometer, signal conditioner, FFT analyser, computer.",
    terms=[{"t": "FFT", "d": "Fast Fourier Transform: converts a time signal to the frequency domain."}, {"t": "LVDT", "d": "Linear variable differential transformer: a displacement sensor."}])

# ================================================================ TOPICS
def F(id_, name, latex, syms, when, cond, mist):
    return {"id": id_, "name": name, "latex": latex, "symbols": [{"sym": a, "meaning": b, "unit": c} for a, b, c in syms], "when": when, "conditions": cond, "mistakes": mist}


def MCQ(id_, q, opts, ans, why):
    return {"id": id_, "marks": 1, "q": q, "options": opts, "answer": ans, "why": why}


def SH(id_, marks, q, a):
    return {"id": id_, "marks": marks, "q": q, "a": a}


def EX(id_, level, question, given, find, why, steps, answer, check, source="practice example"):
    return {"id": id_, "level": level, "question": question, "given": [{"sym": a, "val": b, "unit": c} for a, b, c in given], "find": find, "why": why,
            "steps": steps, "answer": {"text": answer}, "check": check, "source": source}


def SVG(body, w=520, h=180):
    return "<svg viewBox='0 0 %d %d' role='img'><g stroke='currentColor' fill='none' stroke-width='2'>%s</g></svg>" % (w, h, body)


def zig(x1, x2, y, n=5, amp=10):
    pts = ["%d,%d" % (x1, y)]
    seg = (x2 - x1 - 20) / n
    x = x1 + 10
    pts.append("%d,%d" % (x, y))
    for i in range(n):
        pts.append("%d,%d" % (x + seg * (i + 0.5), y + (amp if i % 2 == 0 else -amp)))
        x += seg
    pts.append("%d,%d" % (x, y))
    pts.append("%d,%d" % (x2, y))
    return "<polyline points='%s'/>" % " ".join(pts)


# ---- figures
fig_chain = SVG("<line x1='20' y1='40' x2='20' y2='120'/>" + zig(20, 130, 80) + "<rect x='130' y='55' width='60' height='50'/>" + zig(190, 300, 80) +
                "<rect x='300' y='55' width='60' height='50'/>" + zig(360, 470, 80) + "<line x1='470' y1='40' x2='470' y2='120'/>"
                "<line x1='130' y1='125' x2='470' y2='125' stroke-dasharray='4 3' stroke-width='1'/>" +
                "<text x='160' y='85' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>m1</text><text x='330' y='85' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>m2</text>"
                "<text x='75' y='60' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>k1</text><text x='245' y='60' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>k2</text><text x='415' y='60' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>k3</text>"
                "<text x='160' y='145' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>x1</text><text x='330' y='145' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>x2</text>", 490, 160)
fig_car = SVG("<rect x='110' y='50' width='300' height='50' rx='8'/><circle cx='260' cy='75' r='5' fill='currentColor'/>" +
              "<line x1='150' y1='100' x2='150' y2='150'/><line x1='370' y1='100' x2='370' y2='150'/><line x1='120' y1='150' x2='400' y2='150'/>"
              "<line x1='150' y1='158' x2='260' y2='158' stroke-width='1'/><line x1='260' y1='158' x2='370' y2='158' stroke-width='1'/>"
              "<text x='150' y='125' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>kf</text><text x='370' y='125' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>kr</text>"
              "<text x='205' y='173' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>l1</text><text x='315' y='173' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>l2</text>"
              "<text x='260' y='40' font-size='14' fill='currentColor' stroke='none' text-anchor='middle'>C.G.: bounce x, pitch theta</text>", 520, 185)


def curve_svg(mu_):
    W, H, x0, y0 = 480, 220, 40, 190
    xs = [i / 100 for i in range(0, 201)]
    p1, p2 = [], []
    for r in xs:
        den = (1 + mu_ - r * r) * (1 - r * r) - mu_
        if abs(den) < 1e-9:
            den = 1e-9
        a1 = abs((1 - r * r) / den)
        a2 = abs(1 / den)
        for lst, a in ((p1, a1), (p2, a2)):
            a = min(a, 5)
            lst.append("%.1f,%.1f" % (x0 + r / 2 * (W - x0 - 10), y0 - a / 5 * (y0 - 15)))
    body = ("<line x1='%d' y1='%d' x2='%d' y2='%d'/><line x1='%d' y1='%d' x2='%d' y2='15'/>" % (x0, y0, W - 10, y0, x0, y0, x0) +
            "<polyline points='%s'/>" % " ".join(p1) + "<polyline points='%s' stroke-dasharray='6 4'/>" % " ".join(p2) +
            "<line x1='%.1f' y1='%d' x2='%.1f' y2='%d' stroke-width='1' stroke-dasharray='2 3'/>" % (x0 + (W - x0 - 10) / 2, y0, x0 + (W - x0 - 10) / 2, 15) +
            "<text x='%d' y='212' font-size='13' fill='currentColor' stroke='none'>0</text><text x='%.1f' y='212' font-size='13' fill='currentColor' stroke='none'>1</text><text x='%d' y='212' font-size='13' fill='currentColor' stroke='none'>2  r = omega/omega_1</text>" % (x0, x0 + (W - x0 - 10) / 2, W - 120) +
            "<text x='60' y='30' font-size='13' fill='currentColor' stroke='none'>solid: main mass |X1|/dst   dashed: absorber |X2|/dst  (mu = %s)</text>" % g(mu_))
    return SVG(body, W, 225)


def mu_svg():
    W, H, x0, y0 = 480, 220, 40, 200
    p1, p2 = [], []
    for i in range(0, 101):
        mu_ = i / 100 * 1.0
        a, b = dva_roots(mu_)
        for lst, v in ((p1, sqrt(a)), (p2, sqrt(b))):
            lst.append("%.1f,%.1f" % (x0 + mu_ * (W - x0 - 10), y0 - (v - 0.4) / 1.4 * (y0 - 15)))
    body = ("<line x1='%d' y1='%d' x2='%d' y2='%d'/><line x1='%d' y1='%d' x2='%d' y2='15'/>" % (x0, y0, W - 10, y0, x0, y0, x0) +
            "<polyline points='%s'/><polyline points='%s'/>" % (" ".join(p1), " ".join(p2)) +
            "<text x='200' y='60' font-size='13' fill='currentColor' stroke='none'>omega_2 / omega_a (rises)</text><text x='200' y='170' font-size='13' fill='currentColor' stroke='none'>omega_1 / omega_a (falls)</text>"
            "<text x='%d' y='218' font-size='13' fill='currentColor' stroke='none'>mu = m2/m1 from 0 to 1</text>" % x0)
    return SVG(body, W, 225)


def topic_base(id_, order, title, prio, intro, beginner, fig, defs, formulas, examples, exam, short, mcq, takeaways, onemin, refs):
    return {"id": id_, "unit": "u3", "order": order, "title": title, "priority": prio, "intro": intro, "beginner": beginner, "figures": fig,
            "definitions": defs, "formulas": formulas, "examples": examples, "exam": exam,
            "recall": {"short": short, "mcq": mcq}, "summary": {"takeaways": takeaways, "oneMinute": onemin}, "pyqRefs": refs}


def BL(h, *body):
    return {"h": h, "body": list(body)}


# ---------------- numbers for examples
ex_t = twodof(2, 2, 1600, 1600, -800)
Jx1, Jx2, kx = 0.2, 0.1, 500.0
wx = sqrt(kx * (1 / Jx1 + 1 / Jx2))
m_c, kf_c, kr_c, l_c = 1200.0, 20000.0, 20000.0, 1.2
Jc = m_c * 1.0 ** 2
wb = sqrt((kf_c + kr_c) / m_c)
wp = sqrt((kf_c * l_c ** 2 + kr_c * l_c ** 2) / Jc)
m1d, m2d, wad = 100.0, 10.0, 50.0
k2d = m2d * wad ** 2
mud = m2d / m1d
k1d = m1d * wad ** 2
rd1, rd2 = dva_roots(mud)
F0d = 100.0
X2d = F0d / k2d

# ================================================================ TOPIC 1
T1 = topic_base("u3-t1", 1, "Undamped two-DOF free vibration: equations, frequencies, mode shapes, torsional and degenerate systems", "high",
    {"what": "A two-DOF (degree of freedom) system has two masses, so two coordinates, two equations of motion, two natural frequencies and two mode shapes. You write Newton's law for each mass, assume harmonic motion, set the determinant to zero and solve a quadratic in omega squared.",
     "why": "Eight of the 21 u3 questions in the papers are this method (25-3c, 25-3d, 24-3d, m25b-1, m24b-1 and the double pendulum 23-3d and 19-3a) and the 7-mark long part of Q3 is most often a numerical of this kind. It is the biggest block of marks in the unit.",
     "learn": ["draw the free body diagram and write the two equations", "put them in matrix form [M] x'' + [K] x = 0", "expand the determinant to a quadratic in omega^2 and solve", "get mode shapes from row 1 and write them with signs", "recognise a torsional two-rotor system and a rigid link", "know semi-definite systems have a zero frequency"]},
    [BL("What two DOF means", "Each mass can move independently, so you need two coordinates $x_1$ and $x_2$. The springs couple them: the force on mass 1 depends on where mass 2 is.", "The system has two natural frequencies. In each, both masses move at the same frequency with a fixed ratio of amplitudes. That pattern is a normal mode."),
     BL("The recipe, always the same", "Step 1: free body diagram, one per mass, with spring force = stiffness times stretch. Step 2: Newton's law $m\\ddot x=\\sum F$ for each mass. Step 3: matrix form. Step 4: put $x_i=X_i\\sin\\omega t$ and the determinant of $[K]-\\omega^2[M]$ equals zero. Step 5: solve the quadratic in $\\lambda=\\omega^2$. Step 6: mode shape $X_2/X_1=-(k_{11}-m_1\\omega^2)/k_{12}$.", "Do not skip the free body diagram: the equations of motion are what the examiner marks."),
     BL("Torsional systems", "Replace mass by rotor inertia $J$, displacement by angle $\\theta$ and spring by shaft stiffness $k_t=GJ_p/L=G\\pi d^4/(32L)$. Everything else is the same. For a shaft fixed at both ends with two discs you have three shaft springs in series (as in 25-3d).", "If the shaft is free at both ends (two rotors on one shaft) it is semi-definite: one root is zero, the rigid-body rotation. The other root is $k_t(1/J_1+1/J_2)$."),
     BL("Rigid link or glued masses", "If two masses are joined by a rigid link they move together: 1 DOF, add masses and add (parallel) springs (this is 25-3c).", "Always ask: how many independent coordinates are there?"),
     BL("Mode shapes", "Mode 1 (lower frequency): masses move in the same direction (ratio positive). Mode 2: they move against each other (ratio negative). A point with zero motion is a node.", "For a symmetric system with equal masses the modes are exactly (1, 1) and (1, -1).")],
    [{"id": "u3-t1-f1", "kind": "svg", "svg": fig_chain, "alt": "Wall, spring k1, mass m1, spring k2, mass m2, spring k3, wall with coordinates x1 and x2", "caption": "Standard two-DOF chain: three springs, two masses between two walls.", "explain": ["x1 and x2 are measured from the static equilibrium positions.", "The middle spring k2 is stretched by x2 - x1 and couples the two masses.", "Remove k3 (or k1) to get the chains of 24-3d."]}],
    {"dense": "Undamped 2-DOF free vibration: $[M]\\ddot x+[K]x=0$; assume $x=X\\sin\\omega t$; $\\det([K]-\\omega^2[M])=0$ gives a quadratic in $\\omega^2$ with two natural frequencies; each root gives a mode shape $X_2/X_1$.",
     "book": "For the system $m_1\\ddot x_1+(k_1+k_2)x_1-k_2x_2=0$, $m_2\\ddot x_2-k_2x_1+(k_2+k_3)x_2=0$ the frequency equation is $m_1m_2\\omega^4-[(k_1+k_2)m_2+(k_2+k_3)m_1]\\omega^2+[(k_1+k_2)(k_2+k_3)-k_2^2]=0$.",
     "simple": "Two masses, two equations, two frequencies. Solve a quadratic. Each frequency has its own pattern of motion.",
     "real": "Two railway coaches joined by springy couplers: they can rock together or against each other."},
    [F("u3-t1-F1", "Equations of motion (chain)", r"$$m_1\ddot x_1+(k_1+k_2)x_1-k_2x_2=0,\quad m_2\ddot x_2-k_2x_1+(k_2+k_3)x_2=0$$", [("$m_i$", "mass", "kg"), ("$k_i$", "spring stiffness", "N/m"), ("$x_i$", "displacement from equilibrium", "m")], "Any 2-DOF mass-spring chain.", "Linear springs, no damping, small motion.", ["forgetting that spring 2 is stretched by x2 - x1", "wrong sign on the coupling term"]),
     F("u3-t1-F2", "Frequency equation", r"$$m_1m_2\lambda^2-(m_1k_{22}+m_2k_{11})\lambda+(k_{11}k_{22}-k_{12}^2)=0,\ \lambda=\omega^2$$", [("$\\lambda$", "omega squared", "(rad/s)^2"), ("$k_{11},k_{22},k_{12}$", "stiffness matrix entries", "N/m")], "After the matrix form is written.", "Undamped.", ["taking root of lambda but forgetting the second root", "not dividing correctly in the quadratic formula"]),
     F("u3-t1-F3", "Mode shape ratio", r"$$\frac{X_2}{X_1}=-\frac{k_{11}-m_1\omega^2}{k_{12}}$$", [("$X_2/X_1$", "amplitude ratio", "-")], "After each frequency.", "Use either row of $[K]-\\omega^2[M]$.", ["using omega instead of omega squared"]),
     F("u3-t1-F4", "Torsional stiffness", r"$$k_t=\frac{GJ_p}{L}=\frac{G\pi d^4}{32L}$$", [("$G$", "modulus of rigidity", "Pa"), ("$d$", "shaft diameter", "m"), ("$L$", "segment length", "m")], "Shaft segments as torsion springs.", "Solid circular shaft.", ["using mm for d with G in Pa"])],
    [EX("u3-t1-e1", "easy", "Two equal masses 2 kg joined to walls and each other by three equal springs of 800 N/m. Find the natural frequencies. (Practice numbers, not from a paper.)",
        [("$m_1=m_2$", "2", "kg"), ("$k$", "800", "N/m")], "omega_1, omega_2",
        "Same recipe as m24b-1 with numbers: the roots are k/m and 3k/m.",
        [S("Matrices.", r"$$[M]=\begin{bmatrix}2&0\\0&2\end{bmatrix},\ [K]=\begin{bmatrix}1600&-800\\-800&1600\end{bmatrix}$$"),
         S("Frequency equation.", r"$$(1600-2\lambda)^2-800^2=0\Rightarrow 1600-2\lambda=\pm800$$"),
         S("Roots.", r"$$\lambda_1=400,\ \lambda_2=1200\Rightarrow\omega_1=%s,\ \omega_2=%s\ \mathrm{rad/s}$$" % (g(ex_t["w1"]), g(ex_t["w2"])))],
        "omega_1 = %s rad/s, omega_2 = %s rad/s" % (g(ex_t["w1"]), g(ex_t["w2"])),
        [ck("lambda1", "(1600-800)/2", 400.0), ck("lambda2", "(1600+800)/2", 1200.0), ck("omega1", "sqrt(400)", ex_t["w1"]), ck("omega2", "sqrt(1200)", ex_t["w2"])]),
     EX("u3-t1-e2", "easy", "Two rotors J1 = 0.2 and J2 = 0.1 kg m^2 on a free shaft of torsional stiffness 500 N m/rad. Find the non-zero natural frequency. (Practice numbers.)",
        [("$J_1$", "0.2", "kg m^2"), ("$J_2$", "0.1", "kg m^2"), ("$k_t$", "500", "N m/rad")], "omega_2",
        "Shows the semi-definite case: one root is zero.",
        [S("Equations.", r"$$J_1\ddot\theta_1+k_t(\theta_1-\theta_2)=0,\ J_2\ddot\theta_2-k_t(\theta_1-\theta_2)=0$$"),
         S("Frequency equation: $\\lambda(J_1J_2\\lambda-k_t(J_1+J_2))=0$.", r"$$\lambda_1=0,\quad\lambda_2=k_t\left(\frac1{J_1}+\frac1{J_2}\right)=500(5+10)=7500$$"),
         S("Frequency.", r"$$\omega_2=%s\ \mathrm{rad/s}$$" % g(wx))],
        "omega_1 = 0 (rigid-body rotation), omega_2 = %s rad/s" % g(wx),
        [ck("lambda2", "500*(1/0.2+1/0.1)", wx ** 2, 1e-3), ck("omega2", "sqrt(500*(1/0.2+1/0.1))", wx), ck("det K = 0", "500*500-500*500", 0.0, 1e-9)])],
    {"two": "State the equations of motion of one chain; define a semi-definite system (zero frequency); one line on mode shapes.", "three": "Find the natural frequency of a system with a rigid link between masses (25-3c): 1 DOF, add masses and springs.", "seven": "Free body diagrams, equations of motion, matrix form, determinant, quadratic, two frequencies, mode shapes with a sketch. For the double pendulum also derive the moment equations with small angles and show orthogonality.", "mistakes": ["not drawing the free body diagram", "forgetting that the spring between the masses is stretched by x2 - x1", "stopping after one root", "quoting omega^2 as omega", "writing mode shapes without sign"]},
    [SH("u3-t1-s1", 2, "What is a semi-definite system?", "A system free to move as a rigid body (no fixed support): one natural frequency is zero and |K| = 0, for example two rotors on a free shaft."),
     SH("u3-t1-s2", 2, "How many natural frequencies and mode shapes does a 2-DOF system have?", "Two natural frequencies and two mode shapes, from the two roots of the quadratic in omega squared."),
     SH("u3-t1-s3", 3, "Two masses joined by a rigid link between two springs: DOF and omega?", "1 DOF: m_eq = m1 + m2, k_eq = k1 + k2, omega = sqrt(k_eq/m_eq).")],
    [MCQ("u3-t1-m1", "The frequency equation of a 2-DOF system is a quadratic in", ["omega", "omega squared", "f", "x"], 1, ["It is quadratic in omega squared, not in omega.", "Correct: determinant gives a quadratic in lambda = omega^2.", "f is in Hz, not the variable used.", "x is the displacement."]),
     MCQ("u3-t1-m2", "In mode 2 of two equal masses on three equal springs the masses move", ["together", "in opposite directions", "not at all", "with different frequencies"], 1, ["That is mode 1.", "Correct: ratio X2/X1 = -1.", "Both move.", "Both masses move at the same frequency in any mode."]),
     MCQ("u3-t1-m3", "For a system with zero natural frequency the stiffness matrix is", ["identity", "diagonal", "singular", "negative"], 2, ["No.", "No.", "Correct: |K| = 0 for a semi-definite system.", "Stiffness entries are not negative here."])],
    ["A 2-DOF system gives two equations, two frequencies and two mode shapes.", "Recipe: free body diagram, equations, matrix, determinant, quadratic in omega squared, mode shapes.", "Torsional systems use J, theta and k_t = G pi d^4/(32 L).", "A rigid link makes it a 1-DOF system; free shafts are semi-definite with a zero frequency.", "Always write the sign of the mode shapes and finish with a CHECK line."],
    "Free body diagram per mass, matrix form, determinant of K minus omega squared M equals zero, quadratic in omega squared, two roots, mode shapes from row 1 with signs.",
    ["25-3c", "25-3d", "24-3b", "24-3d", "23-3d", "19-3a", "m25b-1", "m24b-1"])

# ================================================================ TOPIC 2
T2 = topic_base("u3-t2", 2, "Coupled vibration: pitch and bounce of a vehicle", "medium",
    {"what": "A car body on front and rear springs can bounce (go up and down) and pitch (nod). If the springs are not balanced about the centre of gravity (C.G.) the two motions are coupled, and you solve a 2 x 2 frequency equation with the coupling term $k_rl_2-k_fl_1$.",
     "why": "MST-2 Sep 2019 asked this at 10 marks (m19b-2). It is the only coupled-vibration question in the papers, so it is a likely 'fresh' numerical.",
     "learn": ["write the force and moment equations about the C.G.", "find J = m k_g^2", "build the 2 x 2 matrix with the coupling term", "solve the quadratic and describe the modes"]},
    [BL("Bounce and pitch", "Bounce is the C.G. moving up and down by $x$. Pitch is a small rotation $\\theta$ of the body about the C.G. The front axle moves $x-l_1\\theta$ and the rear $x+l_2\\theta$ (small angles).", "Each spring force acts on the body: a force on the C.G. and a moment about it."),
     BL("Why they are coupled", "The coupling term is $k_rl_2-k_fl_1$. If front and rear springs balance (this term is zero) a force at the C.G. makes pure bounce and a moment makes pure pitch, and the frequencies are $\\sqrt{(k_f+k_r)/m}$ and $\\sqrt{(k_fl_1^2+k_rl_2^2)/J}$.", "If it is not zero (as in m19b-2) every mode is a mix, and the two frequencies are pushed apart compared with the uncoupled values."),
     BL("Reading the modes", "The mode shape $\\theta/x$ tells where the body pivots: $x/\\theta$ is the distance of the node from the C.G. The mode with the node far from the C.G. is mainly bounce; with the node near the C.G. it is mainly pitch.")],
    [{"id": "u3-t2-f1", "kind": "svg", "svg": fig_car, "alt": "Car body with C.G. and springs kf and kr at distances l1 and l2", "caption": "Vehicle model: bounce x and pitch theta of the C.G.", "explain": ["l1 is front axle to C.G. and l2 is rear axle to C.G.", "Small angles: front axle moves x - l1 theta, rear moves x + l2 theta.", "J = m k_g^2 with k_g the radius of gyration."]}],
    {"dense": "Pitch and bounce: $m\\ddot x+(k_f+k_r)x+(k_rl_2-k_fl_1)\\theta=0$, $J\\ddot\\theta+(k_rl_2-k_fl_1)x+(k_fl_1^2+k_rl_2^2)\\theta=0$, solved as a 2-DOF system.",
     "book": "A vehicle with front and rear suspension stiffness; if $k_fl_1=k_rl_2$ the equations are uncoupled.",
     "simple": "A car body can go up and down and nod; if the springs are lopsided the two motions mix.",
     "real": "A car going over a bump bounces and then nods nose down and up."},
    [F("u3-t2-F1", "Pitch and bounce equations", r"$$m\ddot x+(k_f+k_r)x+(k_rl_2-k_fl_1)\theta=0,\ J\ddot\theta+(k_rl_2-k_fl_1)x+(k_fl_1^2+k_rl_2^2)\theta=0$$", [("$x$", "bounce of C.G.", "m"), ("$\\theta$", "pitch angle", "rad"), ("$J$", "moment of inertia $=mk_g^2$", "kg m^2")], "Vehicle on two springs.", "Small angles, rigid body.", ["wrong sign of l1 and l2 terms", "using the radius of gyration as J"]),
     F("u3-t2-F2", "Uncoupled frequencies", r"$$\omega_b=\sqrt{\frac{k_f+k_r}{m}},\ \omega_p=\sqrt{\frac{k_fl_1^2+k_rl_2^2}{J}}$$", [("$\\omega_b$", "bounce frequency", "rad/s"), ("$\\omega_p$", "pitch frequency", "rad/s")], "Only when $k_fl_1=k_rl_2$.", "Coupling term zero.", ["using these when the springs are not balanced"])],
    [EX("u3-t2-e1", "exam", "A vehicle m = 1200 kg, radius of gyration 1.0 m, equal springs 20 kN/m front and rear, l1 = l2 = 1.2 m. Find the bounce and pitch frequencies. (Practice numbers.)",
        [("$m$", "1200", "kg"), ("$k_f=k_r$", "20000", "N/m"), ("$l_1=l_2$", "1.2", "m"), ("$k_g$", "1.0", "m")], "omega_b, omega_p",
        "Coupling term k_r l2 - k_f l1 is zero, so the two motions separate.",
        [S("Coupling term is zero: $20000(1.2)-20000(1.2)=0$, so uncoupled."), S("Bounce.", r"$$\omega_b=\sqrt{\frac{40000}{1200}}=%s\ \mathrm{rad/s}$$" % g(wb)), S("Pitch with $J=1200(1)^2=1200$.", r"$$\omega_p=\sqrt{\frac{2(20000)(1.44)}{1200}}=%s\ \mathrm{rad/s}$$" % g(wp))],
        "omega_b = %s rad/s, omega_p = %s rad/s" % (g(wb), g(wp)),
        [ck("coupling term", "20000*1.2-20000*1.2", 0.0, 1e-9), ck("omega_b", "sqrt(40000/1200)", wb), ck("omega_p", "sqrt((20000*1.2**2+20000*1.2**2)/1200)", wp)])],
    {"two": "Define pitch and bounce; state when they are uncoupled.", "three": "Write the equations of motion of the vehicle for pitch and bounce.", "seven": "Equations of motion with the coupling term, matrix form, frequency equation, two roots, mode shapes, and the position of the nodes.", "mistakes": ["using the uncoupled formulas when coupling is non-zero", "taking J = k_g instead of m k_g^2", "mixing the sign of l1 and l2"]},
    [SH("u3-t2-s1", 2, "What are pitch and bounce?", "Bounce: up-down motion of the C.G.; pitch: rotation of the body about the lateral axis through the C.G."),
     SH("u3-t2-s2", 2, "When are pitch and bounce uncoupled?", "When k_f l_1 = k_r l_2, so the coupling term in both equations is zero."),
     SH("u3-t2-s3", 3, "Write J for a body of mass m and radius of gyration k_g.", "J = m k_g^2 (kg m^2).")],
    [MCQ("u3-t2-m1", "The coupling term in the pitch-bounce equations is", ["k_f + k_r", "k_r l_2 - k_f l_1", "k_f l_1^2", "m k_g^2"], 1, ["That is the bounce stiffness.", "Correct.", "That is part of the pitch stiffness.", "That is the moment of inertia."]),
     MCQ("u3-t2-m2", "Moment of inertia from the radius of gyration is", ["m k_g", "m k_g^2", "k_g^2/m", "m^2 k_g"], 1, ["Dimensions are wrong.", "Correct: J = m k_g^2.", "Dimensions are wrong.", "Dimensions are wrong."]),
     MCQ("u3-t2-m3", "Coupling between pitch and bounce pushes the two frequencies", ["together", "apart", "to zero", "to infinity"], 1, ["Coupling does the opposite.", "Correct: one goes below and one above the uncoupled values.", "No.", "No."])],
    ["Bounce is up-down of the C.G.; pitch is rotation about it.", "Equations: force and moment balance with front axle x - l1 theta and rear x + l2 theta.", "Coupling term k_r l_2 - k_f l_1; zero means uncoupled.", "J = m k_g^2.", "Solve the 2 x 2 quadratic and describe each mode by its node position."],
    "Bounce x, pitch theta, equations with coupling kr l2 minus kf l1, J = m kg squared, determinant gives two frequencies.",
    ["m19b-2"])

# ================================================================ TOPIC 3
T3 = topic_base("u3-t3", 3, "Vibration absorbers: undamped dynamic vibration absorber, design, centrifugal pendulum and friction damper", "high",
    {"what": "An undamped dynamic vibration absorber (DVA) is a small spring-mass system added to a machine that vibrates at a fixed forcing frequency. If its own natural frequency equals the forcing frequency, the main mass stops moving and the absorber moves instead.",
     "why": "The DVA is the most repeated topic in the unit: 25-3e, 24-3e, 23-3c, 18-3b (theory with plots) and 19-3b, m19b-3 (the motor-generator design). Almost every paper has it.",
     "learn": ["explain the principle: absorber force cancels the applied force", "write the equations and the two amplitudes", "draw both amplitude curves against frequency ratio", "write the frequency equation and the effect of mass ratio", "design an absorber for given limits (19-3b)"]},
    [BL("The idea", "A machine with mass $m_1$ on spring $k_1$ is forced by $F_0\\sin\\omega t$ at a speed that sits on its resonance. Add a small mass $m_2$ on spring $k_2$ with $k_2/m_2=\\omega^2$. The small mass moves so that its spring pulls back on the main mass with a force exactly $-F_0$. The main mass stays at rest.", "Think of a pendulum clock in a moving train: you add a second small swing to cancel the sway."),
     BL("The price", "Adding a second mass gives a 2-DOF system, so there are two new resonances, one below and one above the tuned frequency. The absorber works only in a narrow band around the tuned frequency. An undamped absorber has infinite amplitude at the two resonances, so the machine must not run there.", "A larger mass ratio $\\mu=m_2/m_1$ moves the two resonances further apart, giving a wider safe band."),
     BL("Design problem (19-3b)", "Given a trial absorber and the two resulting natural speeds, find the machine mass from the sum of squared ratios $=2+\\mu$. Then pick $\\mu$ so that the lower resonance is below the operating range and the upper is above it, using that the roots multiply to 1. Finally $m_2=\\mu m_1$ and $k_2=m_2\\Omega^2$."),
     BL("Other absorbers (syllabus)", "Centrifugal pendulum absorber: a pendulum on a rotating shaft whose natural frequency is proportional to the speed (an order of the speed), so it works at all speeds for torsional vibration of engines. Friction (Lanchester) damper: a flywheel that slips on the shaft through friction; it dissipates energy by friction. These are 2-mark definitions only; no paper has asked them yet.")],
    [{"id": "u3-t3-f1", "kind": "svg", "svg": curve_svg(0.2), "alt": "Amplitude of main mass and absorber against frequency ratio for mass ratio 0.2", "caption": "Undamped DVA: the main mass amplitude falls to zero at r = 1, between two resonance peaks.", "explain": ["Solid line: main mass; it is zero at r = 1.", "Dashed line: absorber mass; it is large at r = 1 and has the same two peaks.", "The peaks are the two new natural frequencies of the 2-DOF system."]},
     {"id": "u3-t3-f2", "kind": "svg", "svg": mu_svg(), "alt": "Two natural frequency ratios of the DVA system against mass ratio", "caption": "Natural frequencies against mass ratio: they start together at mu = 0 and spread out as mu grows.", "explain": ["The lower curve falls, the upper rises.", "Their squares always multiply to 1.", "A bigger mass ratio gives a wider safe band."]}],
    {"dense": "Undamped DVA: $m_2$-$k_2$ attached to the main system; with $k_2/m_2=\\omega^2$, $X_1=0$ and $X_2=-F_0/k_2$; the combined system has two resonances from $r^4-(2+\\mu)r^2+1=0$.",
     "book": "Tuned absorber of Den Hartog: $\\omega_a=\\omega_1$; main mass amplitude is zero at $\\omega=\\omega_a$; natural frequencies $r_{1,2}^2=(1+\\mu/2)\\mp\\sqrt{\\mu+\\mu^2/4}$.",
     "simple": "A small spring-mass that pushes back exactly as hard as the machine is pushed, so the machine stands still.",
     "real": "The tuned mass damper in a tall building, or the Stockbridge damper on a power line."},
    [F("u3-t3-F1", "Amplitudes", r"$$X_1=\frac{(k_2-m_2\omega^2)F_0}{\Delta},\ X_2=\frac{k_2F_0}{\Delta},\ \Delta=(k_1+k_2-m_1\omega^2)(k_2-m_2\omega^2)-k_2^2$$", [("$X_i$", "amplitudes", "m"), ("$F_0$", "force amplitude", "N")], "Steady-state response of the main system with absorber.", "Undamped.", ["wrong sign of the k_2^2 term"]),
     F("u3-t3-F2", "Absorber tuning and force balance", r"$$\omega^2=\frac{k_2}{m_2}\Rightarrow X_1=0,\ X_2=-\frac{F_0}{k_2}$$", [("$k_2$", "absorber stiffness", "N/m"), ("$m_2$", "absorber mass", "kg")], "To eliminate main-mass vibration.", "Only at one frequency.", ["tuning to k_1/m_1 instead of the forcing frequency"]),
     F("u3-t3-F3", "Natural frequencies", r"$$r^4-(2+\mu)r^2+1=0,\ r_{1,2}^2=\left(1+\tfrac\mu2\right)\mp\sqrt{\mu+\tfrac{\mu^2}4}$$", [("$\\mu$", "mass ratio $m_2/m_1$", "-"), ("$r$", "$\\omega/\\omega_a$", "-")], "Tuned absorber.", "Tuned ($\\omega_a=\\omega_1$).", ["forgetting that the product of the roots is 1"])],
    [EX("u3-t3-e1", "exam", "A machine of 100 kg is forced at 50 rad/s by a force of 100 N. A 10 kg absorber is tuned to 50 rad/s. Find the absorber stiffness, the absorber amplitude and the two new natural frequencies. (Practice numbers.)",
        [("$m_1$", "100", "kg"), ("$m_2$", "10", "kg"), ("$\\Omega$", "50", "rad/s"), ("$F_0$", "100", "N")], "k_2, X_2, omega_1, omega_2",
        "Shows tuning, force balance and the effect of mu = 0.1.",
        [S("Stiffness: $k_2=m_2\\Omega^2$.", r"$$k_2=10(50)^2=%s\ \mathrm{N/m}$$" % g(k2d)), S("Absorber amplitude: $|X_2|=F_0/k_2$.", r"$$|X_2|=\frac{100}{%s}=%s\ \mathrm{m}$$" % (g(k2d), g(X2d))), S("Mass ratio and roots (main system also tuned at 50 rad/s).", r"$$\mu=0.1,\ r_{1,2}^2=%s,\ %s\Rightarrow\omega_1=%s,\ \omega_2=%s\ \mathrm{rad/s}$$" % (g(rd1, 4), g(rd2, 4), g(50 * sqrt(rd1)), g(50 * sqrt(rd2))))],
        "k_2 = %s N/m, |X_2| = %s m, omega_1 = %s rad/s, omega_2 = %s rad/s" % (g(k2d), g(X2d), g(50 * sqrt(rd1)), g(50 * sqrt(rd2))),
        [ck("k2", "10*50**2", k2d), ck("X2", "100/(10*50**2)", X2d), ck("lower root", "((2+0.1)-sqrt(0.1**2+4*0.1))/2", rd1), ck("upper root", "((2+0.1)+sqrt(0.1**2+4*0.1))/2", rd2), ck("omega1", "50*sqrt(((2+0.1)-sqrt(0.1**2+4*0.1))/2)", 50 * sqrt(rd1)), ck("omega2", "50*sqrt(((2+0.1)+sqrt(0.1**2+4*0.1))/2)", 50 * sqrt(rd2))])],
    {"two": "State the principle of an undamped DVA in one line; or define the mass ratio.", "three": "Write the condition X_1 = 0 and the absorber amplitude -F_0/k_2.", "seven": "Note on the undamped DVA with the two amplitude curves, the frequency equation and the effect of the mass ratio on the two natural frequencies; or the design problem.", "mistakes": ["not labelling r = 1 and the two peaks on the plot", "claiming the absorber works at all speeds", "tuning k_2/m_2 to the wrong frequency", "forgetting the two new resonances"]},
    [SH("u3-t3-s1", 2, "What is a dynamic vibration absorber?", "An auxiliary spring-mass attached to a machine and tuned to the forcing frequency so that the main mass stays at rest."),
     SH("u3-t3-s2", 2, "Condition for the absorber to work?", "k_2/m_2 = omega^2 (absorber natural frequency equals the forcing frequency); then X_1 = 0 and X_2 = -F_0/k_2."),
     SH("u3-t3-s3", 3, "Effect of mass ratio on the natural frequencies?", "As mu increases omega_1 falls and omega_2 rises, so the band between them widens; the squares multiply to 1.")],
    [MCQ("u3-t3-m1", "At the tuned frequency the main mass amplitude is", ["maximum", "zero", "infinite", "F_0/k_1"], 1, ["That is the unabsorbed resonance.", "Correct.", "That happens at the new resonances.", "That is the static deflection."]),
     MCQ("u3-t3-m2", "An undamped absorber adds how many new resonances?", ["none", "one", "two", "three"], 2, ["It always adds some.", "A 2-DOF system has two.", "Correct: one below and one above.", "No."]),
     MCQ("u3-t3-m3", "Increasing the mass ratio mu", ["narrows the band", "widens the band between the resonances", "removes resonances", "has no effect"], 1, ["It does the opposite.", "Correct.", "Resonances remain.", "It changes both."])],
    ["DVA: small k_2-m_2 tuned to the forcing frequency; X_1 = 0 and X_2 = -F_0/k_2.", "Combined system has two resonances: r^4 - (2 + mu) r^2 + 1 = 0.", "Roots multiply to 1 and add to 2 + mu.", "Bigger mu widens the safe band.", "Design: mu from the trial data, then m_2 = mu m_1 and k_2 = m_2 Omega^2."],
    "Tuned absorber cancels the force: main mass zero at r = 1, two new resonances, wider with bigger mass ratio; design with sum and product of roots.",
    ["25-3e", "24-3e", "23-3c", "19-3b", "18-3b", "m19b-3"])

# ================================================================ TOPIC 4
T4 = topic_base("u3-t4", 4, "Modal analysis: orthogonality, decoupling, FRF and experimental modal analysis", "high",
    {"what": "Modal analysis writes the motion of a multi-DOF system as a sum of its normal modes. The mode shapes are orthogonal with respect to [M] and [K], so the equations split into independent one-DOF equations, one per mode. In testing, a hammer and an accelerometer give the frequency response function (FRF), from which frequencies, damping and mode shapes are found.",
     "why": "This topic produced the most short questions: 25-3a, 25-3b, 23-3b, m26b-3a, m26b-3b and m25b-1or are all definitions of orthogonality, FRF (point and cross), sensors and sensitivities.",
     "learn": ["write the two orthogonality conditions", "define modal mass and stiffness", "state how decoupling works", "define FRF, point FRF and cross FRF", "name the sensors and write the units of sensitivity", "describe the steps of experimental modal analysis"]},
    [BL("Orthogonality", "Different mode shapes satisfy $\\phi_i^T[M]\\phi_j=0$ and $\\phi_i^T[K]\\phi_j=0$ for $i\\neq j$. For $i=j$ you get the modal mass $M_i$ and modal stiffness $K_i$, and $\\omega_i^2=K_i/M_i$.", "Physical meaning: energy in one mode never flows into another mode."),
     BL("Decoupling", "Write the displacement as a sum of modes, $\\{x\\}=[\\Phi]\\{q\\}$. Premultiply the equation by $[\\Phi]^T$: the matrices $[\\Phi]^T[M][\\Phi]$ and $[\\Phi]^T[K][\\Phi]$ become diagonal, so each modal coordinate $q_i$ obeys its own equation $M_i\\ddot q_i+K_iq_i=\\phi_i^TF$. Solve as 1-DOF and sum the modes (normal mode summation).", "Mass normalisation: scale $\\phi_i$ so that $M_i=1$; then $K_i=\\omega_i^2$."),
     BL("FRF", "The frequency response function is the response over the force in the frequency domain, $H_{ij}(\\omega)=X_i/F_j$. Point FRF: $i=j$. Cross FRF: $i\\neq j$, with $H_{ij}=H_{ji}$. It is measured with a hammer (force) and an accelerometer (response) and an FFT analyser.", "It is complex: magnitude and phase. Peaks give natural frequencies; the half-power width gives damping; cross FRF peak signs give mode shapes."),
     BL("Experimental modal analysis", "Steps: (1) divide the structure into measurement points; (2) excite with a hammer or shaker and measure force and response at each point; (3) FFT gives the FRFs; (4) curve fitting gives frequency, damping and mode shape; (5) animate or validate against the model. Sensors: accelerometer (sensitivity mV per m/s^2), force transducer or impact hammer (mV per N)."),
     BL("Units to remember", "Accelerometer sensitivity: mV/(m/s^2) or mV/g, pC/(m/s^2) for charge type. Impact hammer sensitivity: mV/N. FRF unit depends on the response: m/N (receptance), m/s per N (mobility), m/s^2 per N (accelerance).")],
    [],
    {"dense": "Modal analysis: modal parameters from $[M]$, $[K]$ (analytical) or from measured FRFs (experimental); orthogonality gives modal mass and stiffness, decoupling gives independent 1-DOF equations.",
     "book": "$\\{\\phi_i\\}^T[M]\\{\\phi_j\\}=0$ and $\\{\\phi_i\\}^T[K]\\{\\phi_j\\}=0$ for $i\\neq j$; $H_{ij}(\\omega)=\\sum_r \\frac{\\phi_{ir}\\phi_{jr}}{M_r(\\omega_r^2-\\omega^2+2j\\zeta_r\\omega_r\\omega)}$.",
     "simple": "Any motion is a mix of the natural modes, and each mode can be treated alone.",
     "real": "Tapping a bell with a hammer and listening to its tones: the tones are the modal frequencies."},
    [F("u3-t4-F1", "Orthogonality", r"$$\phi_i^T[M]\phi_j=0,\ \phi_i^T[K]\phi_j=0\ (i\ne j)$$", [("$\\phi_i$", "mode vector", "-")], "Decoupling.", "Symmetric [M], [K], distinct frequencies.", ["writing the condition for i = j"]),
     F("u3-t4-F2", "Modal mass, stiffness, frequency", r"$$M_i=\phi_i^T[M]\phi_i,\ K_i=\phi_i^T[K]\phi_i,\ \omega_i^2=\frac{K_i}{M_i}$$", [("$M_i,K_i$", "modal mass, modal stiffness", "kg, N/m")], "Any mode.", "-", ["forgetting to square omega"]),
     F("u3-t4-F3", "FRF", r"$$H_{ij}(\omega)=\frac{X_i(\omega)}{F_j(\omega)}$$", [("$X_i$", "response at point i", "m"), ("$F_j$", "force at point j", "N")], "Experimental modal analysis.", "Linear system.", ["mixing the indices"])],
    [EX("u3-t4-e1", "exam", "For M = diag(2, 2) kg and K = [[1600, -800], [-800, 1600]] N/m with mode shapes (1, 1) and (1, -1), find the modal masses, modal stiffnesses and check orthogonality. (Practice numbers.)",
        [("$M$", "diag(2, 2)", "kg"), ("$K$", "[[1600,-800],[-800,1600]]", "N/m")], "M_1, M_2, K_1, K_2, cross products",
        "Shows the numbers behind the orthogonality formulas.",
        [S("Modal masses.", r"$$M_1=(1,1)\,M\,(1,1)^T=4,\quad M_2=(1,-1)\,M\,(1,-1)^T=4$$"), S("Modal stiffnesses: $K\\phi_1=(800,800)$ so $K_1=1600$; $K\\phi_2=(2400,-2400)$ so $K_2=4800$.", r"$$\omega_1^2=\frac{1600}{4}=400,\quad \omega_2^2=\frac{4800}{4}=1200$$"), S("Cross product.", r"$$\phi_1^TK\phi_2=(1,1)\cdot(2400,-2400)=0,\quad \phi_1^TM\phi_2=2-2=0$$")],
        "M_1 = M_2 = 4 kg, K_1 = 1600, K_2 = 4800 N/m, omega_1^2 = 400, omega_2^2 = 1200; orthogonal",
        [ck("M1", "2*1*1+2*1*1", 4.0), ck("M2", "2*1*1+2*(-1)*(-1)", 4.0), ck("K1", "1*(1600*1-800*1)+1*(-800*1+1600*1)", 1600.0), ck("K2", "1*(1600*1-800*(-1))+(-1)*(-800*1+1600*(-1))", 4800.0), ck("cross K", "1*(1600*1-800*(-1))+1*(-800*1+1600*(-1))", 0.0, 1e-9), ck("omega2^2", "4800/4", 1200.0)])],
    {"two": "Write the orthogonality conditions; differentiate point and cross FRF; define accelerometer or hammer sensitivity (with unit).", "three": "Define FRF and name three response sensors and two excitation sensors.", "seven": "Experimental modal analysis: the steps, sensors, the FRF, point and cross FRF with diagram, and how modal parameters are extracted.", "mistakes": ["writing the unit of accelerometer sensitivity as mV/N", "calling a cross FRF the same as a point FRF", "omitting 'for i not equal to j' in orthogonality"]},
    [SH("u3-t4-s1", 2, "State the orthogonality conditions.", "phi_i^T M phi_j = 0 and phi_i^T K phi_j = 0 for i not equal to j."),
     SH("u3-t4-s2", 2, "Unit of accelerometer sensitivity?", "mV per m/s^2 (or mV/g)."),
     SH("u3-t4-s3", 2, "Unit of impact hammer sensitivity?", "mV per N.")],
    [MCQ("u3-t4-m1", "A point FRF has the response measured", ["at a different point", "at the same point as the force", "only at resonance", "in time domain"], 1, ["That is the cross FRF.", "Correct: H_ii.", "FRF exists at all frequencies.", "It is a frequency-domain function."]),
     MCQ("u3-t4-m2", "Modal stiffness over modal mass equals", ["omega", "omega squared", "1/omega", "zeta"], 1, ["Not omega.", "Correct.", "No.", "No."]),
     MCQ("u3-t4-m3", "An impact hammer measures", ["acceleration", "displacement", "force", "strain only"], 2, ["That is the accelerometer.", "No.", "Correct: sensitivity mV/N.", "No."])],
    ["Mode shapes are orthogonal with respect to [M] and [K] for i not equal to j.", "Modal mass M_i, modal stiffness K_i and omega_i^2 = K_i/M_i.", "Decoupling gives one 1-DOF equation per mode; normal mode summation adds them.", "FRF = X/F; point FRF i = j, cross FRF i not equal j, H_ij = H_ji.", "Units: accelerometer mV/(m/s^2), hammer mV/N."],
    "Orthogonality gives modal mass and stiffness; decoupling gives independent modes; FRF from hammer and accelerometer gives frequency, damping and mode shapes.",
    ["25-3a", "25-3b", "23-3b", "m26b-3a", "m26b-3b", "m25b-1or"])

# ================================================================ UNIT
UNIT = {
    "id": "u3", "no": 3, "title": "Two-DOF systems and modal analysis",
    "syllabus": "Two-DOF and torsional systems, degenerate systems, coupled pitch-bounce, vehicle suspension, dynamic vibration absorber, modal analysis, orthogonality",
    "blurb": "Two masses, two equations, two frequencies: write the equations of motion, solve a quadratic in omega squared, get the mode shapes. Then add an absorber to cancel a vibration, and learn the modal words (orthogonality, FRF, sensors).",
    "weight": "Q3 slot: 14 marks (2 + 2 + 3 + a 7-mark long part with OR in 2023-2025 papers)",
    "topicOrder": ["u3-t1", "u3-t2", "u3-t3", "u3-t4"],
    "numericalTypes": [
        {"id": "N1", "name": "Two-DOF mass-spring chain (free vibration)", "formula": r"$m_1m_2\lambda^2-(m_1k_{22}+m_2k_{11})\lambda+(k_{11}k_{22}-k_{12}^2)=0,\ \lambda=\omega^2$",
         "asked": ["24-3d", "m25b-1", "m24b-1", "25-3c"], "how": "Free body diagrams, two equations, matrix, determinant to a quadratic in omega squared, two roots, mode shapes with sign, CHECK (sum of roots = trace). A rigid link (25-3c) makes it 1 DOF."},
        {"id": "N2", "name": "Torsional two-rotor system", "formula": r"$k_t=\dfrac{G\pi d^4}{32L},\ J_1\ddot\theta_1+(k_{t1}+k_{t2})\theta_1-k_{t2}\theta_2=0$",
         "asked": ["25-3d"], "how": "Compute each shaft segment stiffness first, then the same 2 x 2 method with J instead of m. A free shaft has a zero root."},
        {"id": "N3", "name": "Double pendulum with a coupling spring", "formula": r"$\omega_1^2=\dfrac gL,\ \omega_2^2=\dfrac gL+\dfrac{2ka^2}{mL^2},\ \Theta_2/\Theta_1=\pm1$",
         "asked": ["23-3d", "19-3a"], "how": "Small-angle moment equations, matrix, determinant, two frequencies, ratios +1 and -1; for 19-3a also show phi_1^T M phi_2 = 0 and phi_1^T K phi_2 = 0."},
        {"id": "N4", "name": "Pitch and bounce of a vehicle", "formula": r"$m\ddot x+(k_f+k_r)x+(k_rl_2-k_fl_1)\theta=0,\ J=mk_g^2$",
         "asked": ["m19b-2"], "how": "J = m k_g^2, coupling term k_r l_2 - k_f l_1, 2 x 2 determinant, quadratic, two frequencies and node positions."},
        {"id": "N5", "name": "Design of an undamped absorber", "formula": r"$r_1^2+r_2^2=2+\mu,\ r_1^2r_2^2=1,\ k_2=m_2\Omega^2$",
         "asked": ["19-3b", "m19b-3"], "how": "Trial data gives mu and then m_1. Choose r_1 at the limit of the running range, get mu, then m_2 = mu m_1 and k_2 = m_2 Omega^2."}],
    "revision": {
        "formulas": [
            {"name": "Frequency equation (2-DOF)", "latex": r"$m_1m_2\lambda^2-(m_1k_{22}+m_2k_{11})\lambda+(k_{11}k_{22}-k_{12}^2)=0$", "symbols": "lambda = omega squared; k_ij stiffness matrix entries"},
            {"name": "Mode shape", "latex": r"$\dfrac{X_2}{X_1}=-\dfrac{k_{11}-m_1\omega^2}{k_{12}}$", "symbols": "use either row"},
            {"name": "Torsional stiffness", "latex": r"$k_t=\dfrac{G\pi d^4}{32L}$", "symbols": "G Pa, d m, L m"},
            {"name": "Double pendulum frequencies", "latex": r"$\omega_1^2=\dfrac gL,\ \omega_2^2=\dfrac gL+\dfrac{2ka^2}{mL^2}$", "symbols": "k spring, a spring distance, L length"},
            {"name": "Pitch-bounce coupling", "latex": r"$k_rl_2-k_fl_1$", "symbols": "J = m k_g^2"},
            {"name": "Absorber tuning and roots", "latex": r"$k_2=m_2\Omega^2,\ r^4-(2+\mu)r^2+1=0$", "symbols": "mu = m_2/m_1; roots multiply to 1"},
            {"name": "Orthogonality", "latex": r"$\phi_i^T[M]\phi_j=0,\ \phi_i^T[K]\phi_j=0\ (i\ne j)$", "symbols": "modal mass M_i, stiffness K_i, omega_i^2 = K_i/M_i"}],
        "definitions": [
            {"term": "Degree of freedom (DOF)", "def": "Number of independent coordinates needed to fix the position of every mass."},
            {"term": "Normal mode", "def": "A motion in which all masses move harmonically at one frequency with a fixed amplitude ratio."},
            {"term": "Semi-definite system", "def": "An unrestrained (free) system that can move as a rigid body; one natural frequency is zero and |K| = 0."},
            {"term": "Dynamic vibration absorber", "def": "An auxiliary spring-mass tuned to the forcing frequency so that the main mass stays at rest."},
            {"term": "Frequency response function", "def": "Response over force in the frequency domain, H = X/F; point FRF i = j, cross FRF i not equal j."},
            {"term": "Modal analysis", "def": "Finding natural frequencies, damping ratios and mode shapes, analytically or from measured FRFs."}],
        "mustDraw": [
            {"title": "Two-DOF chain with free body diagrams", "hint": "wall, k1, m1, k2, m2, k3, wall; arrows x1, x2; forces on each mass"},
            {"title": "Amplitude vs frequency ratio for the absorber", "hint": "main mass zero at r = 1, two peaks, absorber curve above; label r_1 and r_2"},
            {"title": "Point and cross FRF set-ups", "hint": "structure with hammer and accelerometer at the same point and at two points"}],
        "twoMarkers": [
            {"q": "State the orthogonality conditions.", "a": "phi_i^T M phi_j = 0 and phi_i^T K phi_j = 0 for i not equal to j."},
            {"q": "Differentiate point FRF and cross FRF.", "a": "Point: force and response at the same point (H_ii). Cross: different points (H_ij), H_ij = H_ji."},
            {"q": "What is a semi-definite system?", "a": "A free system that can move as a rigid body: one zero natural frequency and a singular K."},
            {"q": "Unit of accelerometer sensitivity.", "a": "mV per m/s^2 (or mV/g)."},
            {"q": "Condition for the DVA to cancel vibration.", "a": "k_2/m_2 = omega^2 (tuned): X_1 = 0, X_2 = -F_0/k_2."}],
        "sevenMarkers": [
            {"title": "Two-DOF numerical (chain, torsional, pendulum)", "steps": ["free body diagrams", "equations of motion", "matrix form", "determinant to a quadratic in omega^2", "two frequencies in rad/s and Hz", "mode shapes with sign", "CHECK line"], "keywords": ["free body diagram", "[M], [K]", "omega^2", "mode shape", "sign change"]},
            {"title": "Undamped dynamic vibration absorber", "steps": ["definition and principle", "equations of motion", "X_1 and X_2", "X_1 = 0 at tuned frequency", "plot of both amplitudes", "r^4 - (2+mu) r^2 + 1 = 0", "effect of mass ratio", "limitation"], "keywords": ["tuned", "two resonances", "mass ratio", "force balance"]},
            {"title": "Experimental modal analysis and FRF", "steps": ["define FRF", "point and cross FRF", "sensors", "FFT analyser", "curve fit", "modal parameters"], "keywords": ["hammer", "accelerometer", "FRF", "mode shape"]}],
        "checklist": ["Draw the free body diagram before the equations of motion", "Write the matrix form [M] x'' + [K] x = 0", "Show the determinant and the quadratic in omega squared", "Give omega in rad/s and f in Hz", "Write the mode shapes with sign and one CHECK line", "For the absorber draw both curves and label r = 1", "Write units of sensitivities: mV/(m/s^2) and mV/N"]},
    "map": [
        {"h": "Two-DOF chain numericals: 4 times (24-3d, m25b-1, m24b-1, 25-3c)", "sub": ["24-3d: base k1 m1 k2 m2, k = 3000 and 6000", "m25b-1: m and 3m with three springs k", "m24b-1: equal masses, three springs, modes (1, 1) and (1, -1)", "25-3c: rigid link, 1 DOF, 2 rad/s"]},
        {"h": "Torsional and double pendulum: 3 times (25-3d, 23-3d, 19-3a)", "sub": ["25-3d: fixed-fixed stepped shaft with two discs, 3 segments", "23-3d and 19-3a: coupled double pendulum, frequencies and orthogonality"]},
        {"h": "Dynamic vibration absorber: 6 times (25-3e, 24-3e, 23-3c, 18-3b, 19-3b, m19b-3)", "sub": ["Theory with plots 4 times", "Design of absorber (motor-generator) 2 times"]},
        {"h": "Modal analysis words: 8 times (25-3a, 25-3b, 24-3b, 23-3b, m26b-3a, m26b-3b, m25b-1or, m19b-2 pitch-bounce)", "sub": ["orthogonality, FRF, sensors and sensitivities, semi-definite system", "m19b-2 pitch and bounce (numerical)"]}]
}

# ================================================================ WRITE
def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    dump("unit.json", UNIT)
    for i, T in enumerate([T1, T2, T3, T4], 1):
        dump("topic-%d.json" % i, T)
    dump("pyq-solutions.json", P)
    print("wrote", len(P), "pyq entries")
