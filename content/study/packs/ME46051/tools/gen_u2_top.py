"""ME46051 u2: unit.json and topic files. Numbers are computed here."""
import math
from math import sqrt, pi

g = 9.81
NS = {k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "atan", "asin", "acos", "radians", "degrees", "pi", "log", "log10", "exp", "atan2", "fabs")}
NS.update(abs=abs, min=min, max=max, round=round, pow=pow)


def ck(name, expr, tol=None):
    v = eval(expr, {"__builtins__": {}}, NS)
    return {"name": name, "py": expr, "expect": v, "tol": tol if tol else max(abs(v) * 2e-3, 1e-9)}


def sy(sym, meaning, unit=""):
    return {"sym": sym, "meaning": meaning, "unit": unit}


def mcq(i, q, opts, ans, whys):
    return {"id": i, "marks": 1, "q": q, "options": opts, "answer": ans, "why": whys}


def sh(i, marks, q, a):
    return {"id": i, "marks": marks, "q": q, "a": a}


def formula(i, name, latex, symbols, when, cond, mistakes):
    return {"id": i, "name": name, "latex": latex, "symbols": symbols, "when": when, "conditions": cond, "mistakes": mistakes}


def example(i, level, q, given, find, why, steps, ans, check, source="practice example (not from a paper)"):
    return {"id": i, "level": level, "question": q, "given": given, "find": find, "why": why, "steps": steps,
            "answer": {"text": ans}, "check": check, "source": source}


def curve_svg(curves, xmax, ymax, w=520, h=300, vline=None, xlabel="r", ylabel="", labels=()):
    ox, oy, pw, ph = 55, h - 40, w - 80, h - 70
    def X(x): return ox + pw * x / xmax
    def Y(y): return oy - ph * min(y, ymax) / ymax
    s = [f"<svg viewBox='0 0 {w} {h}' role='img'><g stroke='currentColor' fill='none' stroke-width='1.5'>",
         f"<line x1='{ox}' y1='{oy}' x2='{ox+pw}' y2='{oy}'/><line x1='{ox}' y1='{oy}' x2='{ox}' y2='{oy-ph}'/>"]
    if vline is not None:
        s.append(f"<line x1='{X(vline):.1f}' y1='{oy}' x2='{X(vline):.1f}' y2='{oy-ph}' stroke-dasharray='3 3'/>")
    dash = ["", "6 3", "2 3", "8 3 2 3"]
    for ci, (fn, lab) in enumerate(curves):
        pts = " ".join(f"{X(i*xmax/200):.1f},{Y(fn(i*xmax/200)):.1f}" for i in range(0, 201))
        s.append(f"<polyline points='{pts}' stroke-width='2' stroke-dasharray='{dash[ci % 4]}'/>")
    s.append("</g><g fill='currentColor' font-size='13'>")
    for t in range(0, int(xmax) + 1):
        s.append(f"<text x='{X(t):.1f}' y='{oy+16}' text-anchor='middle'>{t}</text>")
    s.append(f"<text x='{ox+pw/2}' y='{h-6}' text-anchor='middle'>{xlabel}</text>")
    s.append(f"<text x='8' y='{oy-ph/2}' transform='rotate(-90 8 {oy-ph/2})' text-anchor='middle'>{ylabel}</text>")
    for k_, (lx, ly, txt) in enumerate(labels):
        s.append(f"<text x='{lx}' y='{ly}'>{txt}</text>")
    s.append("</g></svg>")
    return "".join(s)


def Mf(z):
    return lambda r: 1 / sqrt((1 - r * r) ** 2 + (2 * z * r) ** 2)


def Tf(z):
    return lambda r: sqrt(1 + (2 * z * r) ** 2) / sqrt((1 - r * r) ** 2 + (2 * z * r) ** 2)


def Zf(z):
    return lambda r: r * r / sqrt((1 - r * r) ** 2 + (2 * z * r) ** 2)


F_M = r"$$M=\frac{X}{F_0/k}=\frac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$"
TOPICS = []

# =============================================================== t1
fig1 = {"id": "u2-t1-f1", "kind": "svg", "svg": curve_svg([(Mf(0.1), "0.1"), (Mf(0.3), "0.3"), (Mf(0.7), "0.7")], 3, 5.5, vline=1, xlabel="frequency ratio r = omega / omega_n", ylabel="magnification factor M",
        labels=[(200, 40, "zeta = 0.1 (solid)"), (200, 58, "zeta = 0.3 (dashed)"), (200, 76, "zeta = 0.7 (dotted)")]),
        "alt": "Magnification factor against frequency ratio for three damping ratios, peak near r = 1", "caption": "Magnification factor M against r for zeta = 0.1, 0.3 and 0.7. The peak falls and moves left as damping grows.",
        "explain": ["At r = 0 every curve starts at M = 1 (static deflection).", "Near r = 1 a light damping gives a tall narrow peak of about 1/(2 zeta).", "For r above 1.4 the curves fall below 1 and merge."]}
z1 = 0.2; r1 = 0.5
M1 = 1 / sqrt((1 - r1 ** 2) ** 2 + (2 * z1 * r1) ** 2)
ph1 = math.degrees(math.atan(2 * z1 * r1 / (1 - r1 ** 2)))
k1 = 20000.0; F01 = 100.0
X1 = F01 / k1 * M1
ex1a = example("u2-t1-e1", "easy", "A spring-mass-damper has k = 20000 N/m, zeta = 0.2 and is driven by F0 = 100 N at r = 0.5. Find the steady-state amplitude and phase.",
    [{"sym": r"$k$", "val": "20000", "unit": "N/m"}, {"sym": r"$\zeta$", "val": "0.2", "unit": ""}, {"sym": r"$r$", "val": "0.5", "unit": ""}, {"sym": r"$F_0$", "val": "100", "unit": "N"}],
    "X and phi", "Shows the three steps: static deflection, magnification factor, phase.",
    [{"say": "Static deflection (the amplitude when r = 0). WHY: the response is this times M.", "latex": rf"$$\delta_{{st}}=\frac{{F_0}}{{k}}=\frac{{100}}{{20000}}={F01/k1:.4g}\ \mathrm{{m}}$$"},
     {"say": "Magnification factor. WHY: formula for a damped system.", "latex": rf"$$M=\frac{{1}}{{\sqrt{{(1-0.25)^2+(0.2)^2}}}}={M1:.4g}$$"},
     {"say": "Amplitude.", "latex": rf"$$X=\delta_{{st}}M={X1:.4g}\ \mathrm{{m}}={X1*1e3:.4g}\ \mathrm{{mm}}$$"},
     {"say": "Phase lag. WHY: tan phi = 2 zeta r/(1 - r^2).", "latex": rf"$$\phi=\tan^{{-1}}\frac{{0.2}}{{0.75}}={ph1:.4g}^\circ$$"}],
    f"X = {X1*1e3:.4g} mm, phi = {ph1:.4g} degrees",
    [ck("M", "1/sqrt((1-0.5**2)**2+(2*0.2*0.5)**2)"), ck("X", "100/20000/sqrt((1-0.5**2)**2+(2*0.2*0.5)**2)"), ck("phi", "degrees(atan(2*0.2*0.5/(1-0.5**2)))")])
Q2 = 8.0
zq2 = 1 / (2 * Q2)
ex1b = example("u2-t1-e2", "exam", "A system has a measured peak amplitude of 16 mm at resonance and a static deflection of 2 mm. Find the quality factor and the damping ratio. Then find the damping constant if m = 50 kg and k = 8000 N/m.",
    [{"sym": r"$X_{res}$", "val": "16", "unit": "mm"}, {"sym": r"$\delta_{st}$", "val": "2", "unit": "mm"}, {"sym": r"$m,\ k$", "val": "50 kg, 8000 N/m", "unit": ""}],
    "Q, zeta and c", "Uses Q = 1/(2 zeta) and c = zeta times the critical damping.",
    [{"say": "Quality factor. WHY: peak amplification.", "latex": r"$$Q=\frac{X_{res}}{\delta_{st}}=\frac{16}{2}=8$$"},
     {"say": "Damping ratio. WHY: Q = 1/(2 zeta).", "latex": rf"$$\zeta=\frac{{1}}{{2Q}}={zq2:.4g}$$"},
     {"say": "Critical damping. WHY: c_c = 2 sqrt(km).", "latex": rf"$$c_c=2\sqrt{{(8000)(50)}}={2*sqrt(8000*50):.4g}\ \mathrm{{N\,s/m}}$$"},
     {"say": "Damping constant.", "latex": rf"$$c=\zeta c_c={zq2*2*sqrt(8000*50):.4g}\ \mathrm{{N\,s/m}}$$"}],
    f"Q = 8, zeta = {zq2:.4g}, c = {zq2*2*sqrt(8000*50):.4g} N s/m",
    [ck("Q", "16/2"), ck("zeta", "1/(2*(16/2))"), ck("c", "(1/(2*(16/2)))*2*sqrt(8000*50)")])
TOPICS.append({
    "id": "u2-t1", "unit": "u2", "order": 1, "title": "Forced vibration of a single degree of freedom system", "priority": "high",
    "intro": {"what": "A spring-mass-damper pushed by a harmonic force F0 sin(omega t). After the start-up dies out, the mass vibrates at the force frequency with a steady amplitude X and a phase lag phi behind the force.",
              "why": "Question 2 of the paper almost always has a numerical on this: amplitude, resonance, damping ratio from two amplitudes, peak frequency. It is 5 of the 14 marks in the 2 + 2 + 3 + 7 pattern and the same formulas are used in every other topic of this unit.",
              "learn": ["write m x'' + c x' + k x = F0 sin(omega t) and its steady-state solution", "magnification factor M, phase phi, resonance and the peak position", "undamped case and the sign of the response above resonance", "quality factor and the half-power method", "equivalent viscous damping (energy method)"]},
    "beginner": [
        {"h": "What forced vibration is", "body": ["Free vibration happens when you pluck a system once and let go. Forced vibration happens when something keeps pushing it, like a washing machine drum spinning or an engine running. The push has a frequency omega that you choose or that the machine sets.",
                                                  "After a short start-up the system settles to vibrate at exactly the frequency of the push, not at its own natural frequency. How big the vibration is depends on how close omega is to the natural frequency omega_n."]},
        {"h": "The two ratios to know", "body": ["Frequency ratio r = omega / omega_n tells how fast you push compared with how fast the system likes to swing. Damping ratio zeta = c / c_c tells how much damping there is compared with the critical value.",
                                                "Static deflection F0/k is how far the spring stretches under a steady force F0. The amplitude is always this multiplied by the magnification factor M."]},
        {"h": "The result you must learn", "body": ["M = 1 / sqrt((1 - r^2)^2 + (2 zeta r)^2) and tan phi = 2 zeta r / (1 - r^2). At r = 0 M = 1. At r = 1 (resonance) M = 1/(2 zeta). For r much more than 1, M falls towards 0.",
                                                    "Phase: 0 degrees below resonance, 90 degrees at resonance, towards 180 degrees above it. For zeta = 0 the jump from 0 to 180 degrees is sudden and the amplitude at r = 1 is infinite."]},
        {"h": "The peak is not exactly at r = 1", "body": ["With damping the largest amplitude occurs at r = sqrt(1 - 2 zeta^2), a little below 1, and its size is (F0/k)/(2 zeta sqrt(1 - zeta^2)). For zeta above 0.707 there is no peak at all. The damped natural frequency omega_d = omega_n sqrt(1 - zeta^2) is a third, different number."]},
        {"h": "Quality factor and half-power points", "body": ["Q = 1/(2 zeta) is the peak amplification. The two frequencies at which the amplitude is Q/sqrt(2) times the static deflection are the half-power points. Their gap is 2 zeta omega_n, so a test gives zeta without knowing c."]}],
    "figures": [fig1],
    "definitions": {"dense": "Forced vibration is the steady response of m x'' + c x' + k x = F0 sin(omega t): X = (F0/k)/sqrt((1 - r^2)^2 + (2 zeta r)^2), phase tan phi = 2 zeta r/(1 - r^2), r = omega/omega_n, zeta = c/(2 sqrt(km)). Resonance is r = 1; the amplitude peaks at r = sqrt(1 - 2 zeta^2).",
                    "book": "Rao, Mechanical Vibrations, ch. 3: the particular solution x_p = X sin(omega t - phi) with X = F0/sqrt((k - m omega^2)^2 + (c omega)^2); magnification factor M = kX/F0.",
                    "simple": "Keep pushing a swing. After a while it swings at your rhythm, and the swing is biggest when your rhythm matches its own.",
                    "real": "A washing machine drum shakes violently as it spins up through a certain speed (resonance) and then quietens at full speed."},
    "formulas": [
        formula("u2-t1-F1", "Magnification factor", F_M, [sy(r"$X$", "steady amplitude", "m"), sy(r"$F_0$", "force amplitude", "N"), sy(r"$k$", "stiffness", "N/m"), sy(r"$r$", "omega / omega_n", "-"), sy(r"$\zeta$", "damping ratio", "-")], "Any forced numerical.", "Harmonic force on the mass, viscous damping.", ["forgetting the square on (1 - r^2)", "using Hz instead of rad/s in r"]),
        formula("u2-t1-F2", "Phase angle", r"$$\tan\phi=\frac{2\zeta r}{1-r^2}$$", [sy(r"$\phi$", "lag of displacement behind the force", "rad")], "Phase at resonance, below and above.", "For r above 1 take phi between 90 and 180 degrees.", ["getting a negative angle above resonance; add 180 degrees"]),
        formula("u2-t1-F3", "Peak frequency and amplitude", r"$$r_p=\sqrt{1-2\zeta^2},\quad X_{max}=\frac{F_0/k}{2\zeta\sqrt{1-\zeta^2}}$$", [sy(r"$r_p$", "frequency ratio at peak", "-")], "Peak amplitude questions.", "zeta below 0.707.", ["using r = 1 for the peak"]),
        formula("u2-t1-F4", "Undamped amplitude", r"$$X=\frac{F_0}{|k-m\omega^2|}$$", [sy(r"$\omega$", "forcing frequency", "rad/s")], "No damping given.", "Negative value of the bracket means 180 degrees phase.", ["not converting Hz to rad/s"]),
        formula("u2-t1-F5", "Quality factor", r"$$Q=\frac{1}{2\zeta}=\frac{\omega_n}{\omega_2-\omega_1}$$", [sy(r"$\omega_1,\omega_2$", "half-power frequencies", "rad/s")], "Damping from a measured curve.", "Small damping.", ["swapping Q and zeta"]),
        formula("u2-t1-F6", "Equivalent viscous damping (energy method)", r"$$c_{eq}=\frac{W_d}{\pi\omega X^2}$$", [sy(r"$W_d$", "energy lost per cycle", "J"), sy(r"$X$", "amplitude", "m")], "Coulomb or structural damping in a forced vibration.", "Harmonic motion.", ["forgetting the omega in the denominator"]),
    ],
    "examples": [ex1a, ex1b],
    "exam": {"two": "Phase angle before, at and after resonance (0, 90, 180 degrees); define Q factor; write the magnification factor.",
             "three": "Mass or amplitude from F0, k and X (undamped); damping ratio from two amplitudes; write steps with the sign of (k - m omega^2).",
             "seven": "Derive the frequency ratio and the value of the peak amplitude (24-2d); engine on springs (25-2d); damping ratio from two amplitudes (18-2b, 24-2e); five-part resonance question (23-2d); torsional forced response (18-2c).",
             "mistakes": ["using Hz in the formulas", "forgetting that stiffness of parallel springs adds", "taking resonance as the peak for a damped system without saying so", "dropping the minus sign above resonance"]},
    "recall": {"short": [sh("u2-t1-s1", 2, "Phase angle of the undamped response before, at and after resonance?", "0, 90 and 180 degrees. The sign of (k - m omega^2) is positive, zero, negative."),
                         sh("u2-t1-s2", 2, "Define the quality factor.", "Q = peak amplitude / static deflection = 1/(2 zeta) = omega_n/(omega_2 - omega_1)."),
                         sh("u2-t1-s3", 3, "At what frequency ratio does a damped system have its maximum amplitude, and what is it?", "r = sqrt(1 - 2 zeta^2); X_max = (F0/k)/(2 zeta sqrt(1 - zeta^2)), valid for zeta below 0.707."),
                         sh("u2-t1-s4", 2, "What is the magnification factor at r = 1?", "M = 1/(2 zeta).")],
               "mcq": [mcq("u2-t1-m1", "The phase angle of the damped response at r = 1 is", ["0 degrees", "90 degrees", "180 degrees", "45 degrees"], 1,
                           ["That is below resonance.", "Correct: tan phi tends to infinity at r = 1.", "That is above resonance.", "No: 45 degrees needs 2 zeta r = 1 - r^2."]),
                       mcq("u2-t1-m2", "For zeta = 0.2, the magnification factor at resonance is", ["0.4", "2.5", "5", "1"], 1,
                           ["That is 2 zeta.", "Correct: 1/(2 x 0.2) = 2.5.", "That would be zeta = 0.1.", "That is the value at r = 0."]),
                       mcq("u2-t1-m3", "Above resonance an undamped system moves", ["in phase with the force", "90 degrees behind the force", "opposite to the force", "with an infinite amplitude"], 2,
                           ["That is below resonance.", "That is only at resonance with damping.", "Correct: k - m omega^2 is negative.", "Infinite amplitude is only at r = 1."]),
                       mcq("u2-t1-m4", "A damped system has no peak amplitude if zeta is", ["below 0.1", "below 0.5", "above 0.707", "equal to 0"], 2,
                           ["Light damping gives a tall peak.", "At 0.5 the peak is still there.", "Correct: 1 - 2 zeta^2 is negative.", "Zero damping gives an infinite peak."])]},
    "summary": {"takeaways": ["Forced response X = (F0/k) M with M = 1/sqrt((1 - r^2)^2 + (2 zeta r)^2).", "Phase: 0, 90, 180 degrees below, at and above resonance.", "At r = 1, M = 1/(2 zeta) = Q.", "The damped peak is at r = sqrt(1 - 2 zeta^2), not at r = 1.", "Always convert Hz and rpm to rad/s, and kgf to N, before using the formulas."],
                "oneMinute": "X = (F0/k)/sqrt((1 - r^2)^2 + (2 zeta r)^2); tan phi = 2 zeta r/(1 - r^2); resonance r = 1 gives 1/(2 zeta); peak at sqrt(1 - 2 zeta^2); Q = 1/(2 zeta); undamped X = F0/|k - m omega^2|."},
    "pyqRefs": ["25-2a", "25-2b", "25-2d", "24-2c", "24-2d", "24-2e", "23-2d", "19-2a", "18-2b", "18-2c", "m26a-2a", "m25a-3", "m19b-1", "m18b-2"]})

# =============================================================== t2
fig2 = {"id": "u2-t2-f1", "kind": "svg", "svg": curve_svg([(Tf(0.1), "0.1"), (Tf(0.5), "0.5")], 4, 5, vline=sqrt(2), xlabel="frequency ratio r = omega / omega_n", ylabel="transmissibility TR",
        labels=[(150, 40, "zeta = 0.1 (solid)"), (150, 58, "zeta = 0.5 (dashed)"), (190, 262, "r = 1.414")]),
        "alt": "Transmissibility against frequency ratio for zeta = 0.1 and 0.5 with the vertical line at r = 1.414", "caption": "Transmissibility TR against r. All curves cross TR = 1 at r = sqrt(2). Isolation (TR < 1) needs r above 1.414; more damping helps near resonance but hurts above 1.414.",
        "explain": ["Below r = 1.414 the isolator makes things worse or equal.", "Above r = 1.414 the force transmitted is less than the force applied.", "Light damping is best for isolation at high r."]}
rr2 = 3.0; zz2 = 0.1
TR2 = sqrt(1 + (2 * zz2 * rr2) ** 2) / sqrt((1 - rr2 ** 2) ** 2 + (2 * zz2 * rr2) ** 2)
ex2a = example("u2-t2-e1", "easy", "Find the transmissibility for r = 3 and zeta = 0.1.", [{"sym": r"$r$", "val": "3", "unit": ""}, {"sym": r"$\zeta$", "val": "0.1", "unit": ""}], "TR",
    "Plug into the transmissibility formula.",
    [{"say": "Damping term. WHY: 2 zeta r is in numerator and denominator.", "latex": r"$$2\zeta r=0.6$$"},
     {"say": "Transmissibility.", "latex": rf"$$TR=\frac{{\sqrt{{1+0.36}}}}{{\sqrt{{(1-9)^2+0.36}}}}={TR2:.4g}$$"}],
    f"TR = {TR2:.4g}", [ck("TR", "sqrt(1+0.6**2)/sqrt((1-9)**2+0.6**2)")])
mm_ = 100.0; N2 = 1200.0; TRd = 0.2
w2 = 2 * pi * N2 / 60; r2 = sqrt(1 + 1 / TRd); wn2 = w2 / r2; k2 = mm_ * wn2 ** 2; dst2 = mm_ * g / k2
ex2b = example("u2-t2-e2", "exam", "A 100 kg machine runs at 1200 rpm. Choose an undamped isolator so that only 20 percent of the force is transmitted. Find the stiffness and the static deflection.",
    [{"sym": r"$m$", "val": "100", "unit": "kg"}, {"sym": r"$N$", "val": "1200", "unit": "rpm"}, {"sym": r"$TR$", "val": "0.2", "unit": ""}], "k and the static deflection",
    "Design use of the undamped transmissibility TR = 1/(r^2 - 1).",
    [{"say": "Speed in rad/s.", "latex": rf"$$\omega=\frac{{2\pi(1200)}}{{60}}={w2:.4g}\ \mathrm{{rad/s}}$$"},
     {"say": "Required r. WHY: for c = 0, TR = 1/(r^2 - 1) above r = sqrt 2.", "latex": rf"$$r^2=1+\frac{{1}}{{TR}}=6,\quad r={r2:.4g}$$"},
     {"say": "Natural frequency and stiffness.", "latex": rf"$$\omega_n=\frac{{\omega}}{{r}}={wn2:.4g}\ \mathrm{{rad/s}},\quad k=m\omega_n^2={k2:.4g}\ \mathrm{{N/m}}$$"},
     {"say": "Static deflection of the isolator.", "latex": rf"$$\delta_{{st}}=\frac{{mg}}{{k}}={dst2*1e3:.4g}\ \mathrm{{mm}}$$"}],
    f"k = {k2:.4g} N/m, static deflection = {dst2*1e3:.4g} mm", [ck("r", "sqrt(1+1/0.2)"), ck("k", "100*(2*pi*1200/60/sqrt(1+1/0.2))**2"), ck("dst", "100*9.81/(100*(2*pi*1200/60/sqrt(1+1/0.2))**2)*1000")])
TOPICS.append({
    "id": "u2-t2", "unit": "u2", "order": 2, "title": "Rotating unbalance, support motion, transmissibility and isolation", "priority": "high",
    "intro": {"what": "Three related cases: (1) a rotating unbalance (an off-centre mass m0 at eccentricity e) shakes the machine with force m0 e omega^2; (2) the support (road, floor) moves up and down; (3) transmissibility, the fraction of force or motion that gets through an isolator.",
              "why": "Vehicle-on-road numericals (23-2e, 19-2b, 18-3a, m18b-1), the base motion question 18-2a and the force transmissibility 25-2c, 23-2b are in nearly every paper.",
              "learn": ["force transmissibility and motion transmissibility formulas", "vehicle on a wavy road: omega = 2 pi v / lambda and critical speed", "rotating unbalance response M r^2 form", "why isolation needs r above 1.414", "commercial isolators"]},
    "beginner": [
        {"h": "Support (base) motion", "body": ["Think of a car body on its springs and damper. The road moves the wheel up and down by y = Y sin(omega t). The body motion is x. The spring and damper see only the relative motion z = x - y.",
                                               "The ratio of body amplitude to road amplitude is the displacement transmissibility X/Y = sqrt(1 + (2 zeta r)^2) / sqrt((1 - r^2)^2 + (2 zeta r)^2). The relative amplitude is Z/Y = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2)."]},
        {"h": "Vehicle on a wavy road", "body": ["A wavy road with wavelength lambda passed at speed v gives a forcing frequency omega = 2 pi v / lambda. Critical speed is when this equals omega_n, so v_c = omega_n lambda / (2 pi).",
                                              "Convert km/h to m/s by dividing by 3.6, and kgf/cm to N/m by multiplying by 9.81 x 100."]},
        {"h": "Force transmissibility", "body": ["A machine shakes with force F0. The force that reaches the floor is the spring force plus the damper force, 90 degrees apart, so F_T = X sqrt(k^2 + (c omega)^2). Dividing by F0 gives the same formula as the displacement transmissibility.",
                                                "TR is below 1 only when r is above sqrt(2) = 1.414. Below that the isolator amplifies. At r = sqrt(2) TR = 1 for every damping."]},
        {"h": "Rotating unbalance", "body": ["The unbalance force is m0 e omega^2, which grows with speed. The response is M X / (m0 e / m) = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2) (a curve starting at 0, peaking near r = 1 and going to 1 at high speed)."]},
        {"h": "Isolators in practice", "body": ["Commercial isolators: steel coil springs (low damping), rubber or neoprene pads and mounts (some damping), cork, felt, air springs, wire-rope isolators. For high r, light damping gives the best isolation, but some damping is needed to pass through resonance safely."]}],
    "figures": [fig2],
    "definitions": {"dense": "Transmissibility TR = sqrt(1 + (2 zeta r)^2) / sqrt((1 - r^2)^2 + (2 zeta r)^2): the ratio of transmitted force to applied force (or of body to base amplitude). Isolation exists only for r > sqrt(2).",
                    "book": "Rao 3.6 and 3.7: force transmitted to the foundation F_T = kX sqrt(1 + (2 zeta r)^2) and the base motion response x = Y sqrt(...) sin(omega t - phi_1).",
                    "simple": "An isolator is a soft cushion: it only protects when the shaking is much faster than its own bounce.",
                    "real": "A car passes over speed bumps: slow and fast bumps feel different, and the worst is at one speed (critical speed)."},
    "formulas": [
        formula("u2-t2-F1", "Transmissibility", r"$$TR=\frac{\sqrt{1+(2\zeta r)^2}}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", [sy(r"$TR$", "force or motion transmissibility", "-")], "Force on foundation or body on a moving base.", "Viscous damping.", ["forgetting the 1 in the numerator"]),
        formula("u2-t2-F2", "Relative motion", r"$$\frac{Z}{Y}=\frac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", [sy(r"$Z$", "relative amplitude x - y", "m")], "Spring deflection due to base motion.", "", ["using the absolute formula"]),
        formula("u2-t2-F3", "Road frequency and critical speed", r"$$\omega=\frac{2\pi v}{\lambda},\quad v_c=\frac{\omega_n\lambda}{2\pi}$$", [sy(r"$v$", "speed", "m/s"), sy(r"$\lambda$", "wavelength", "m")], "Vehicle problems.", "", ["leaving v in km/h"]),
        formula("u2-t2-F4", "Rotating unbalance", r"$$\frac{MX}{m_0e}=\frac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", [sy(r"$M$", "total mass", "kg"), sy(r"$m_0e$", "unbalance", "kg m")], "Machine with an unbalanced rotor.", "", ["using F0/k as the static deflection"]),
        formula("u2-t2-F5", "Undamped isolation design", r"$$TR=\frac{1}{r^2-1},\quad \text{isolation efficiency}=1-TR$$", [sy(r"$TR$", "required transmissibility", "-")], "Choose k for a given isolation.", "r above sqrt 2.", ["using TR in percent"]),
    ],
    "examples": [ex2a, ex2b],
    "exam": {"two": "Write TR in terms of r and zeta (23-2b); state why isolation needs r above 1.414.",
             "three": "Force transmissibility numerical (25-2c); magnification, relative and absolute ratio formulas with phase angles (m25a-4).",
             "seven": "Vehicle on a sine road: critical speed and amplitudes (23-2e, 19-2b, 18-3a, m18b-1); machine on a moving base (18-2a).",
             "mistakes": ["not converting km/h or kgf/cm", "using the relative-motion formula for absolute motion", "taking r as the ratio of Hz to rad/s", "claiming isolation for r below 1.414"]},
    "recall": {"short": [sh("u2-t2-s1", 2, "Give the force transmissibility.", "TR = sqrt(1 + (2 zeta r)^2) / sqrt((1 - r^2)^2 + (2 zeta r)^2)."),
                         sh("u2-t2-s2", 2, "At which r is TR equal to 1 for every damping?", "r = sqrt(2) = 1.414."),
                         sh("u2-t2-s3", 3, "How do you find the critical speed of a vehicle on a sine road?", "Road frequency 2 pi v / lambda = omega_n, so v_c = omega_n lambda / (2 pi); convert to km/h by x 3.6.")],
               "mcq": [mcq("u2-t2-m1", "An isolator reduces the transmitted force only if", ["r < 1", "r = 1", "r > sqrt 2", "zeta = 0"], 2,
                           ["Below resonance TR is above 1.", "At resonance TR is largest.", "Correct.", "Zero damping alone does not decide it."]),
                       mcq("u2-t2-m2", "The vehicle critical speed depends on", ["omega_n and wavelength", "damping only", "amplitude of road", "mass only"], 0,
                           ["Correct: v_c = omega_n lambda/(2 pi).", "Damping does not move the critical speed.", "Amplitude does not change the frequency.", "Mass enters through omega_n only."]),
                       mcq("u2-t2-m3", "For a road amplitude Y, the body amplitude at r = 1 and zeta = 0.5 is", ["Y", "sqrt(2) Y", "2 Y", "0.5 Y"], 1,
                           ["That is the value at r = sqrt 2.", "Correct: sqrt(1 + 1)/1.", "That would need zeta = 0.25.", "Not at resonance."]),
                       mcq("u2-t2-m4", "Force and damper force add as a vector sum because they are", ["in phase", "90 degrees apart", "180 degrees apart", "equal in size"], 1,
                           ["They are not in phase.", "Correct: spring force is with displacement, damper force with velocity.", "That would subtract them.", "They are not equal in general."])]},
    "summary": {"takeaways": ["TR = sqrt(1 + (2 zeta r)^2) / sqrt((1 - r^2)^2 + (2 zeta r)^2) for force and for absolute base motion.", "All curves meet at r = sqrt(2); isolation needs r above that.", "Vehicle: omega = 2 pi v / lambda, critical speed v_c = omega_n lambda / (2 pi).", "Relative motion Z/Y = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2).", "Convert units first: km/h to m/s, kgf to N, rpm to rad/s."],
                "oneMinute": "Base motion gives X/Y = TR. Vehicle: omega = 2 pi v / lambda, critical when equal to omega_n. Isolation only above 1.414. Undamped design: TR = 1/(r^2 - 1)."},
    "pyqRefs": ["25-2c", "23-2b", "23-2e", "19-2b", "18-2a", "18-3a", "m18b-1", "m25a-4"]})

# =============================================================== t3
fig3 = {"id": "u2-t3-f1", "kind": "svg", "svg": "<svg viewBox='0 0 520 240' role='img'><g stroke='currentColor' fill='none' stroke-width='2'><circle cx='140' cy='120' r='85' stroke-dasharray='4 3'/><circle cx='190' cy='120' r='6' fill='currentColor'/><circle cx='140' cy='120' r='5' fill='currentColor'/><circle cx='222' cy='120' r='5' fill='currentColor'/><line x1='140' y1='120' x2='190' y2='120'/><line x1='190' y1='120' x2='222' y2='120' stroke-dasharray='3 2'/></g><g stroke='currentColor' fill='none' stroke-width='1.5'><line x1='330' y1='170' x2='500' y2='170'/><line x1='330' y1='170' x2='330' y2='50'/><path d='M330 170 L380 168 L415 150 L440 90 L460 70 L480 66 L500 64' stroke-width='2'/><line x1='330' y1='135' x2='500' y2='135' stroke-dasharray='3 3'/></g><g fill='currentColor' font-size='13'><text x='122' y='145'>O</text><text x='185' y='145'>S</text><text x='218' y='145'>G</text><text x='95' y='225'>O bearing axis, S shaft centre, G centre of gravity</text><text x='160' y='100'>y</text><text x='200' y='108'>e</text><text x='395' y='190'>r = omega / omega_n</text><text x='345' y='62'>y / e</text><text x='336' y='130'>1</text></g></svg>",
        "alt": "Left: whirling disc with bearing axis O, shaft centre S and centre of gravity G in a line. Right: y/e against r curve rising to a peak at r = 1 and settling at 1.", "caption": "Whirling shaft: O, S, G and the amplitude ratio y/e. Below r = 1 G is outside S; above r = 1 G is between O and S.",
        "explain": ["Left: S moves on a circle of radius y around O; G sits e beyond S (below critical speed).", "Right: y/e rises to a peak at r = 1 and settles to 1 at high speed: the shaft centre falls back towards O (self-centring).", "The sketch is the one to draw for the 7-mark derivation."]}
dst3 = 0.002; wc3 = sqrt(g / dst3); Nc3 = wc3 * 60 / (2 * pi)
ex3a = example("u2-t3-e1", "easy", "A shaft with a central disc deflects 2 mm under the weight of the disc. Find its critical speed in rpm (massless shaft, no damping).", [{"sym": r"$\delta_{st}$", "val": "2", "unit": "mm"}], "Critical speed in rpm",
    "The critical speed is the bending natural frequency sqrt(g/delta_st).",
    [{"say": "Natural frequency. WHY: k = mg/delta_st so k/m = g/delta_st.", "latex": rf"$$\omega_c=\sqrt{{\frac{{g}}{{\delta_{{st}}}}}}=\sqrt{{\frac{{9.81}}{{0.002}}}}={wc3:.4g}\ \mathrm{{rad/s}}$$"},
     {"say": "In rpm.", "latex": rf"$$N_c=\frac{{60\omega_c}}{{2\pi}}={Nc3:.4g}\ \mathrm{{rpm}}$$"}],
    f"N_c = {Nc3:.4g} rpm", [ck("omega_c", "sqrt(9.81/0.002)"), ck("N_c", "60*sqrt(9.81/0.002)/(2*pi)")])
yz = 4 / (1 - 4)
ex3b = example("u2-t3-e2", "exam", "A shaft with eccentricity e = 1 mm runs at r = 2 times its critical speed without damping. Find y and say where G lies.", [{"sym": r"$e$", "val": "1", "unit": "mm"}, {"sym": r"$r$", "val": "2", "unit": ""}], "y",
    "Undamped whirl amplitude and its sign.",
    [{"say": "Formula. WHY: y/e = r^2/(1 - r^2).", "latex": rf"$$\frac{{y}}{{e}}=\frac{{4}}{{1-4}}={yz:.4g}$$"},
     {"say": "Amplitude and position. WHY: the minus sign means G is between O and S (phase reversal).", "latex": rf"$$y={yz:.4g}\ \mathrm{{mm}}\ \Rightarrow\ |y|={abs(yz):.4g}\ \mathrm{{mm}}$$"}],
    f"y = {yz:.4g} mm: whirl radius {abs(yz):.4g} mm with G between O and S", [ck("y/e", "4/(1-4)")])
TOPICS.append({
    "id": "u2-t3", "unit": "u2", "order": 3, "title": "Whirling of shafts and critical speed", "priority": "high",
    "intro": {"what": "A rotating shaft with a disc can bend and the bent shaft rotates about the bearing axis. This is whirling. At a particular speed, the critical speed, the whirl amplitude becomes very large.",
              "why": "Every paper has one whirling question: theory (phase reversal 23-2a; derivation with damping 19-2c) or a numerical (25-2e, m25a-2, 18-3c).",
              "learn": ["critical speed = bending natural frequency", "O, S, G definitions and the equation of motion", "y/e = r^2/(1 - r^2) and with damping", "phase reversal and self-centring", "Dunkerley and Rayleigh for several discs"]},
    "beginner": [
        {"h": "What whirling is", "body": ["The shaft is slightly bent because the centre of gravity G of the disc is not exactly on the shaft centre S: the distance SG is the eccentricity e. The shaft turns about the bearing axis O with the bend.", "The deflection y = OS grows near the critical speed, where the rotation speed equals the natural frequency of the shaft and disc."]},
        {"h": "Critical speed", "body": ["Treat the shaft as a spring k carrying a mass m. Then omega_c = sqrt(k/m) = sqrt(g/delta_st). Convert to rpm with N = 60 omega / (2 pi).", "Stiffness for the usual cases: simply supported beam with central load k = 48EI/L^3; fixed-fixed k = 192EI/L^3; cantilever k = 3EI/L^3. I = pi d^4/64 for a solid circular shaft."]},
        {"h": "Whirl amplitude", "body": ["Undamped: y/e = r^2/(1 - r^2). With damping: y/e = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2), tan phi = 2 zeta r/(1 - r^2). At r = 1 y = e/(2 zeta).", "For r much above 1, y tends to e with G falling on the bearing axis: self-centring. This is why high-speed turbines run above their critical speed."]},
        {"h": "Phase reversal", "body": ["Below the critical speed G is outside S (on the same side as the deflection). Above it, G is between O and S: the phase has reversed by 180 degrees."]},
        {"h": "Several discs: Dunkerley and Rayleigh", "body": ["Dunkerley: 1/omega_c^2 = 1/omega_1^2 + 1/omega_2^2 + ... + 1/omega_s^2, where each omega is the critical speed with only that disc (and the shaft) alone. It gives a lower bound. Rayleigh: omega^2 = g (sum w_i y_i)/(sum w_i y_i^2), where y_i is the static deflection at each disc."]}],
    "figures": [fig3],
    "definitions": {"dense": "Whirling is the rotation of the bent shaft about the bearing axis. The critical speed is the speed at which it equals the bending natural frequency: omega_c = sqrt(k/m) = sqrt(g/delta_st). Whirl amplitude: y/e = r^2/sqrt((1 - r^2)^2 + (2 zeta r)^2).",
                    "book": "Rao 3.? and Grover: shaft with a disc at the centre, x and y equations m(x'' - e omega^2 cos omega t) + c x' + k x = 0 and the similar one in y.",
                    "simple": "A skipping rope turning faster and faster: it swings wildly at one speed, then runs smoothly beyond it.",
                    "real": "A washing machine drum or a steam turbine passes through its critical speed during start-up."},
    "formulas": [
        formula("u2-t3-F1", "Critical speed", r"$$\omega_c=\sqrt{\frac{k}{m}}=\sqrt{\frac{g}{\delta_{st}}},\quad N_c=\frac{60\omega_c}{2\pi}$$", [sy(r"$\delta_{st}$", "static deflection under the disc weight", "m")], "Any critical speed.", "Massless shaft.", ["using mass in N instead of kg"]),
        formula("u2-t3-F2", "Whirl amplitude with damping", r"$$\frac{y}{e}=\frac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", [sy(r"$e$", "eccentricity SG", "m"), sy(r"$y$", "whirl radius OS", "m")], "Damped whirl.", "", ["using F0/k"]),
        formula("u2-t3-F3", "Beam stiffnesses", r"$$k=\frac{48EI}{L^3}\ (\text{pinned}),\quad \frac{192EI}{L^3}\ (\text{fixed}),\quad \frac{3EI}{L^3}\ (\text{cantilever})$$", [sy(r"$I$", "second moment of area", "m^4")], "Shaft stiffness.", "Load at the centre (or tip).", ["taking I = pi d^3/64"]),
        formula("u2-t3-F4", "Dunkerley", r"$$\frac{1}{\omega_c^2}=\frac{1}{\omega_1^2}+\frac{1}{\omega_2^2}+\cdots$$", [sy(r"$\omega_i$", "frequency with only disc i", "rad/s")], "Several discs.", "Lower-bound estimate.", ["adding frequencies instead of 1/omega^2"]),
        formula("u2-t3-F5", "Shaft power lost to damping", r"$$P=c\,\omega^2y^2$$", [sy(r"$c$", "damping", "N s/m")], "Power to drive the whirling shaft.", "Whirl at the shaft speed.", ["forgetting the square on y"]),
    ],
    "examples": [ex3a, ex3b],
    "exam": {"two": "Explain phase reversal in whirling (23-2a).", "three": "Critical speed of a shaft with a disc (m25a-2, 25-2e).",
             "seven": "Derive the whirl amplitude with damping (19-2c); critical speed and amplitude ratio (25-2e); stress and power of a whirling shaft (18-3c).",
             "mistakes": ["leaving out the O, S, G figure", "wrong sign of y/e above the critical speed", "forgetting E units", "using diameter in mm in I"]},
    "recall": {"short": [sh("u2-t3-s1", 2, "Define the critical speed of a shaft.", "The speed at which the shaft rotation equals its bending natural frequency, so whirl amplitude tends to infinity (without damping)."),
                         sh("u2-t3-s2", 2, "Write y/e for an undamped shaft.", "y/e = r^2/(1 - r^2), r = omega/omega_n."),
                         sh("u2-t3-s3", 3, "What is self-centring?", "For r much above 1, y tends to -e: the centre of gravity G lies on the bearing axis, the shaft runs smoothly.")],
               "mcq": [mcq("u2-t3-m1", "At r much greater than 1, the whirl radius y tends to", ["0", "e", "infinity", "-1"], 1,
                           ["That is for r tending to 0.", "Correct in magnitude (y = -e).", "That is only at r = 1.", "y has the unit of length."]),
                       mcq("u2-t3-m2", "For a simply supported shaft with a central disc, the stiffness is", ["3EI/L^3", "48EI/L^3", "192EI/L^3", "EI/L"], 1,
                           ["That is the cantilever.", "Correct.", "That is for fixed ends.", "That has the wrong dimension."]),
                       mcq("u2-t3-m3", "Phase reversal occurs", ["below the critical speed", "at the critical speed only", "when the speed crosses the critical speed", "never with damping"], 2,
                           ["There y/e is positive.", "It is a change through the critical speed.", "Correct: y/e changes sign.", "With damping the change is smooth, still 180 degrees."])]},
    "summary": {"takeaways": ["Critical speed = sqrt(k/m) = sqrt(g/delta_st) in rad/s; N = 60 omega/(2 pi).", "O is the bearing axis, S the shaft centre, G the centre of gravity, e = SG, y = OS.", "y/e = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2); at r = 1, y = e/(2 zeta).", "Above the critical speed G is between O and S: phase reversal and self-centring.", "For several discs use Dunkerley (1/omega^2 adds) or Rayleigh."],
                "oneMinute": "k from beam formula; omega_c = sqrt(k/m); y/e = r^2/(1 - r^2); negative above critical (phase reversal); self-centring as r large; Dunkerley adds 1/omega^2."},
    "pyqRefs": ["25-2e", "23-2a", "19-2c", "18-3c", "m25a-2"]})

# =============================================================== t4
fig4 = {"id": "u2-t4-f1", "kind": "svg", "svg": "<svg viewBox='0 0 520 260' role='img'><g stroke='currentColor' fill='none' stroke-width='2'><rect x='60' y='30' width='160' height='190'/><rect x='95' y='95' width='90' height='45' fill='currentColor' fill-opacity='0.15'/><path d='M140 220 l0 -12 l-10 -6 l20 -10 l-20 -10 l20 -10 l-20 -10 l10 -6 l0 -10'/><line x1='95' y1='75' x2='95' y2='95' stroke-dasharray='3 2'/><line x1='185' y1='75' x2='185' y2='95'/><line x1='60' y1='240' x2='220' y2='240'/></g><g stroke='currentColor' fill='none' stroke-width='1.5'><line x1='320' y1='200' x2='500' y2='200'/><line x1='320' y1='200' x2='320' y2='50'/><path d='M320 200 L345 190 L380 160 L400 110 L420 90 L450 78 L500 72' stroke-width='2'/></g><g fill='currentColor' font-size='13'><text x='115' y='122'>mass m</text><text x='150' y='185'>spring k</text><text x='72' y='55'>case (moves with body, y)</text><text x='70' y='256'>vibrating body</text><text x='395' y='220'>r = omega / omega_n</text><text x='330' y='62'>Z / Y</text><text x='420' y='66'>vibrometer</text><text x='335' y='185'>accelerometer</text></g></svg>",
        "alt": "Seismic instrument: case on the vibrating body with a mass held by a spring; right curve of Z/Y against r", "caption": "Seismic instrument and its response Z/Y. Left of r = 1 it reads acceleration, right of r = 1 it reads displacement.",
        "explain": ["Case moves with the body; mass lags behind, the relative motion is the signal.", "r much below 1: accelerometer (Z = acceleration / omega_n^2).", "r much above 1: vibrometer (Z = Y)."]}
ex4r = 5.0; Zr4 = ex4r ** 2 / (ex4r ** 2 - 1)
wn4 = 1000.0; Z4 = 1e-5; a4 = wn4 ** 2 * Z4
ex4a = example("u2-t4-e1", "easy", "A vibrometer has omega_n = 10 rad/s and is used at omega = 50 rad/s without damping. Find Z/Y.", [{"sym": r"$r$", "val": "5", "unit": ""}], "Z/Y", "At r = 5 the instrument should read nearly the true displacement.",
    [{"say": "Seismic response without damping. WHY: formula Z/Y = r^2/|1 - r^2|.", "latex": rf"$$\frac{{Z}}{{Y}}=\frac{{25}}{{|1-25|}}={Zr4:.4g}$$"}],
    f"Z/Y = {Zr4:.4g}: reading is 4 percent high", [ck("Z/Y", "25/24")])
ex4b = example("u2-t4-e2", "exam", "An accelerometer has omega_n = 1000 rad/s and reads a relative amplitude Z = 0.01 mm at a frequency far below omega_n. Find the acceleration amplitude.", [{"sym": r"$\omega_n$", "val": "1000", "unit": "rad/s"}, {"sym": r"$Z$", "val": "0.01", "unit": "mm"}], "Acceleration amplitude",
    "Accelerometer range: a = omega_n^2 Z.",
    [{"say": "Convert units. WHY: use metres.", "latex": r"$$Z=0.01\ \mathrm{mm}=1\times10^{-5}\ \mathrm{m}$$"},
     {"say": "Acceleration. WHY: Z = a / omega_n^2 for r much below 1.", "latex": rf"$$a=\omega_n^2Z=(1000)^2(10^{{-5}})={a4:.4g}\ \mathrm{{m/s^2}}$$"}],
    f"a = {a4:.4g} m/s^2 (about {a4/g:.3g} g)", [ck("a", "1000**2*0.00001"), ck("a in g", "1000**2*0.00001/9.81")])
TOPICS.append({
    "id": "u2-t4", "unit": "u2", "order": 4, "title": "Vibration measuring instruments", "priority": "medium",
    "intro": {"what": "Seismic instruments measure vibration through the relative motion of a mass on a spring inside a case fixed to the vibrating body. Used above omega_n it reads displacement (vibrometer); used far below omega_n it reads acceleration (accelerometer). Velocity is read by an electrodynamic pick-up.",
              "why": "Each paper has a 2 or 3 mark question on sensors or accelerometer principle (23-2c, 24-3c, 18-5b) and sometimes a numerical (18-5a, m26b-1b).",
              "learn": ["seismic instrument equation and Z/Y", "vibrometer r >> 1, accelerometer r << 1", "velocity pick-up", "frequency-measuring instruments (Fullarton tachometer, Frahm reed)", "sensor names"]},
    "beginner": [
        {"h": "Why a seismic mass works", "body": ["A heavy soft-sprung mass does not follow fast movements: it hangs still in space while the case moves. The spring stretch Z shows how much the body moved. A pick-up in the case turns Z into a voltage.", "Equation: m z'' + c z' + k z = m omega^2 Y sin(omega t), so Z/Y = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2)."]},
        {"h": "Vibrometer and accelerometer", "body": ["Vibrometer: r > 3 or so (very low omega_n: soft spring, large mass). Z is almost equal to Y. It is bulky.", "Accelerometer: r < 0.3 or so (high omega_n: stiff spring, small mass). Z = a / omega_n^2. Damping about 0.7 widens the flat range. It is small and the most used sensor (piezoelectric, strain gauge, MEMS)."]},
        {"h": "Velocity pick-up", "body": ["An electrodynamic pick-up has a magnet and coil moving with respect to each other. The output voltage is proportional to the relative velocity, which is proportional to the body velocity when r is large. It needs no power source."]},
        {"h": "Frequency-measuring instruments", "body": ["Stroboscope, Fullarton tachometer and Frahm reed: a row of reeds of known natural frequencies, the one that vibrates most gives the frequency of the machine. Also a signal analyser or oscilloscope with a pick-up."]},
        {"h": "Sensors and exciters", "body": ["Displacement: LVDT, proximity probe. Velocity: electrodynamic. Acceleration: piezoelectric, strain gauge, MEMS. Exciters: electrodynamic and electrohydraulic shakers, unbalance shaker, impact hammer."]}],
    "figures": [fig4],
    "definitions": {"dense": "A seismic instrument measures body motion from the relative motion Z of a mass-spring-damper in a case: Z/Y = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2). For r >> 1 it reads displacement; for r << 1 it reads acceleration (Z = a / omega_n^2).",
                    "book": "Rao 10.? : seismic instrument, vibrometer, accelerometer, velometer; Thomson ch. 4.",
                    "simple": "A mass on a long soft spring stays still while you shake your hand: the stretch of the spring tells how much you moved.",
                    "real": "The sensor in a phone or a car airbag is a tiny accelerometer."},
    "formulas": [
        formula("u2-t4-F1", "Seismic response", r"$$\frac{Z}{Y}=\frac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", [sy(r"$Z$", "relative amplitude", "m")], "All seismic questions.", "Base motion Y sin(omega t).", ["confusing relative and absolute motion"]),
        formula("u2-t4-F2", "Accelerometer range", r"$$Z\approx\frac{\omega^2Y}{\omega_n^2}=\frac{a}{\omega_n^2}$$", [sy(r"$a$", "acceleration amplitude", "m/s^2")], "r < 0.3.", "", ["forgetting omega_n squared"]),
        formula("u2-t4-F3", "Undamped pick-up", r"$$Y=\frac{Z(1-r^2)}{r^2},\quad \text{acceleration}=\omega^2Y$$", [sy(r"$Y$", "amplitude of the body", "m")], "Numericals with no damping.", "", ["using r from Hz"]),
    ],
    "examples": [ex4a, ex4b],
    "exam": {"two": "Name the parameters used to quantify vibration; name two sensors.", "three": "Principle of the accelerometer (23-2c); types of sensors and exciters (24-3c).",
             "seven": "Seismic instrument with sketch and response (m26b-1a); pick-up numericals (18-5a, m26b-1b).",
             "mistakes": ["not drawing the instrument", "not stating r << 1 for the accelerometer", "mixing up absolute and relative motion", "forgetting to convert N/cm to N/m"]},
    "recall": {"short": [sh("u2-t4-s1", 2, "When does a seismic instrument work as an accelerometer?", "When omega is much less than omega_n (r < about 0.3); Z = a / omega_n^2."),
                         sh("u2-t4-s2", 2, "When does it work as a vibrometer?", "When r is much more than 1 (about 3 or more); Z is nearly Y."),
                         sh("u2-t4-s3", 3, "List the parameters of vibration.", "Amplitude (displacement, velocity, acceleration; peak, peak-to-peak, RMS), frequency, phase.")],
               "mcq": [mcq("u2-t4-m1", "A good accelerometer has", ["low omega_n", "high omega_n", "zero damping", "large seismic mass"], 1,
                           ["That is a vibrometer.", "Correct: it works at r much below 1.", "Damping about 0.7 is used.", "A small mass is used."]),
                       mcq("u2-t4-m2", "For r much greater than 1 the reading Z/Y tends to", ["0", "1", "infinity", "r^2"], 1,
                           ["That is for r tending to 0.", "Correct.", "Only at r = 1 with zeta = 0.", "That is for r small."]),
                       mcq("u2-t4-m3", "A velocity pick-up output is proportional to", ["relative velocity", "relative acceleration", "charge", "strain"], 0,
                           ["Correct: voltage from a coil moving in a field.", "That is the accelerometer.", "That is a piezoelectric device.", "That is a strain gauge."])]},
    "summary": {"takeaways": ["Seismic instrument: Z/Y = r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2).", "Vibrometer: r >> 1, Z = Y, low omega_n.", "Accelerometer: r << 1, Z = a / omega_n^2, high omega_n, zeta about 0.7.", "Velocity pick-up is electrodynamic; accelerometers are piezoelectric, strain gauge or MEMS.", "Measured quantities: amplitude, frequency, phase; V = omega X and A = omega^2 X."],
                "oneMinute": "Case on the body, mass on a spring, read Z. Z/Y = r^2/sqrt(...). r large: displacement. r small: acceleration = omega_n^2 Z. Sensors and shakers list."},
    "pyqRefs": ["24-3c", "23-2c", "18-5a", "18-5b", "m26b-1a", "m26b-1b"]})
