"""ME46051 u2: pyq-solutions builder. Every number is computed here from the paper's data."""
import math
from math import sqrt, pi, atan, degrees, radians

g = 9.81
NS = {k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "atan", "asin", "acos", "radians", "degrees", "pi", "log", "log10", "exp", "atan2", "fabs")}
NS.update(abs=abs, min=min, max=max, round=round, pow=pow)


def fm(x, s=4, plain=False):
    if isinstance(x, str):
        return x
    if x != 0 and (abs(x) >= 1e8 or abs(x) < 1e-3):
        m, e = f"{x:.{s-1}e}".split("e")
        if plain:
            return f"{m} x 10^{int(e)}"
        return f"{m}\\times 10^{{{int(e)}}}"
    if abs(x) >= 1e3:
        return f"{x:.0f}"
    return f"{x:.{s}g}"


F = {}
FP = {}


def setv(**kw):
    for k, v in kw.items():
        F[k] = fm(v)
        FP[k] = fm(v, plain=True)


def T(s, plain=False):
    D = FP if plain else F
    for k in sorted(D, key=len, reverse=True):
        s = s.replace("@" + k + "@", D[k])
    assert "@" not in s, s
    return s


def S(say, latex=""):
    d = {"say": T(say, True)}
    if latex:
        d["latex"] = T(latex)
    return d


def ck(name, expr, tol=None):
    v = eval(expr, {"__builtins__": {}}, NS)
    if tol is None:
        tol = max(abs(v) * 2e-3, 1e-9)
    return {"name": name, "py": expr, "expect": v, "tol": tol}


def FO(name, latex, where):
    return {"name": name, "latex": latex, "where": where}


def sol(topic, kind, rtype, of, note, asks, why, steps, answer, checklist, given=None, find=None, formulas=None,
        terms=None, assumptions=None, explain=None, examTip="", figureHint=None, check=None):
    s = {"asks": asks, "terms": terms or []}
    if given:
        s["given"] = [T(x) for x in given]
    if find:
        s["find"] = find
    s["formulas"] = formulas or []
    s["why"] = why
    s["steps"] = steps
    s["answer"] = T(answer, True)
    s["checklist"] = checklist
    s["assumptions"] = [T(x, True) for x in (assumptions or [])]
    s["explain"] = explain or []
    s["examTip"] = examTip
    if figureHint:
        s["figureHint"] = figureHint
    e = {"topic": topic, "kind": kind, "repeat": {"type": rtype, "of": of, "note": note}, "solution": s}
    if check:
        e["check"] = check
    return e


# common formulas
F_MAG = FO("Magnification factor (amplitude ratio)", r"$$M=\frac{X}{F_0/k}=\frac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$",
           "X steady-state amplitude (m); F_0 force amplitude (N); k stiffness (N/m); r = omega/omega_n frequency ratio; zeta damping ratio")
F_PHASE = FO("Phase angle", r"$$\tan\phi=\frac{2\zeta r}{1-r^2}$$", "phi phase lag of displacement behind the force (rad or deg)")
F_WN = FO("Natural frequency", r"$$\omega_n=\sqrt{k/m},\quad f_n=\frac{\omega_n}{2\pi}$$", "omega_n (rad/s); f_n (Hz); k (N/m); m (kg)")
F_TR = FO("Transmissibility (force, or absolute motion of a moving base)",
          r"$$TR=\frac{\sqrt{1+(2\zeta r)^2}}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$",
          "TR = F_T/F_0 for force transmitted to the base, or X/Y for motion of the mass for a moving base; r = omega/omega_n; zeta damping ratio")
F_CC = FO("Critical damping and damping ratio", r"$$c_c=2\sqrt{km}=2m\omega_n,\quad \zeta=\frac{c}{c_c}$$", "c damping constant (N s/m); c_c critical damping (N s/m)")
F_RPM = FO("Speed conversion", r"$$\omega=\frac{2\pi N}{60}$$", "N speed (rpm); omega (rad/s)")

SOL = {}

# ---------------------------------------------------------------- 25-2a
SOL["25-2a"] = sol("u2-t1", "theory", "none", None, "Phase of the undamped response, asked once in the end-sem.",
    "Write the phase angle between force and displacement for an undamped system below, at and above resonance.",
    "In an undamped system the displacement is either exactly in step with the force or exactly opposite to it. The sign of (k - m omega^2) decides which.",
    [S("Formula: for a damped system the phase lag of displacement behind the force is given below. WHY: it comes from the vector (complex) solution of m x'' + c x' + k x = F0 sin(omega t).",
       r"$$\tan\phi=\frac{2\zeta r}{1-r^2}$$"),
     S("Put zeta = 0 (undamped). WHY: with no damping there is no energy loss, so the lag can only be 0 or 180 degrees.", r"$$\tan\phi=0$$"),
     S("(i) Before resonance, r < 1: (1 - r^2) is positive, so phi = 0 degrees. WHY: the spring force dominates, the mass moves in step with the force.", r"$$\phi=0^\circ$$"),
     S("(ii) At resonance, r = 1: (1 - r^2) = 0, so tan phi tends to infinity and phi = 90 degrees (the amplitude is infinite). WHY: the applied force then balances the velocity-dependent term, the displacement lags by a quarter cycle.", r"$$\phi=90^\circ$$"),
     S("(iii) After resonance, r > 1: (1 - r^2) is negative, so phi = 180 degrees. WHY: the inertia force dominates, the mass moves opposite to the force.", r"$$\phi=180^\circ$$"),
     S("CHECK: the sign of (k - m omega^2) is +, 0, - in the three regions, which is why the phase jumps 0, 90, 180 degrees. In a damped system the same change is smooth and passes through 90 degrees at r = 1.")],
    "(i) phi = 0 degrees, (ii) phi = 90 degrees, (iii) phi = 180 degrees.",
    ["tan phi = 2 zeta r / (1 - r^2) with zeta = 0", "0, 90 and 180 degrees written with the region r < 1, r = 1, r > 1", "reason: sign of (k - m omega^2)"],
    explain=["Below resonance the mass follows the force. Above it the mass moves the other way.", "Right at resonance the lag is a quarter cycle."],
    examTip="Draw the small phase-versus-r sketch (0 flat, rising to 180) for the extra mark.",
    figureHint="Phase angle phi (0 to 180 degrees) against r: a step for zeta = 0, a smooth S-curve through 90 degrees at r = 1 for damped.")

# ---------------------------------------------------------------- 25-2b
Qv = 10.0
zQ = 1 / (2 * Qv)
setv(Qv=Qv, zQ=zQ)
SOL["25-2b"] = sol("u2-t1", "theory", "none", None, "Quality factor with the half-power method, asked once in the end-sem.",
    "Define the quality factor (Q factor) and show how the half-power bandwidth gives the damping ratio.",
    "Q tells how sharp the resonance peak is. A narrow, tall peak means light damping. Measuring the width of the peak on a test gives zeta without knowing c.",
    [S("Definition: the quality factor Q is the amplification of the response at resonance, Q = X_res / X_static (the peak magnification factor).", r"$$Q=\frac{X_{res}}{\delta_{st}}=\frac{1}{2\zeta}$$"),
     S("WHY: at r = 1 the magnification factor is M = 1/(2 zeta), so Q = 1/(2 zeta) for small damping."),
     S("Half-power points: the two frequencies omega_1 and omega_2 on either side of resonance where the amplitude falls to Q/sqrt(2) times the static value (power falls to half). WHY: power is proportional to amplitude squared, so half power means amplitude divided by sqrt(2).",
       r"$$M=\frac{Q}{\sqrt2}\ \Rightarrow\ \omega_1,\ \omega_2$$"),
     S("For small damping the width of the peak is: bandwidth = omega_2 - omega_1 = 2 zeta omega_n. WHY: solving 1/sqrt((1-r^2)^2 + (2 zeta r)^2) = 1/(2 zeta sqrt2) gives r^2 = 1 - 2 zeta^2 plus or minus 2 zeta sqrt(1+zeta^2), so r_2 - r_1 is about 2 zeta.", r"$$Q=\frac{\omega_n}{\omega_2-\omega_1}\ ,\qquad \zeta=\frac{\omega_2-\omega_1}{2\omega_n}=\frac{1}{2Q}$$"),
     S("Use: measure the frequency-response curve, read Q (peak / static) or the bandwidth, then get zeta. Example: Q = @Qv@ gives zeta = 1/(2 x @Qv@) = @zQ@.", r"$$\zeta=\frac{1}{2(@Qv@)}=@zQ@$$"),
     S("CHECK: larger Q means smaller zeta (sharper peak). zeta is dimensionless and below 1 for an under-damped system.")],
    "Q = X_res/X_static = 1/(2 zeta) = omega_n/(omega_2 - omega_1); so zeta = 1/(2Q) = (omega_2 - omega_1)/(2 omega_n).",
    ["definition Q = peak amplification = 1/(2 zeta)", "half-power points at amplitude Q/sqrt(2)", "zeta = (omega_2 - omega_1)/(2 omega_n)", "sketch of resonance peak with the two half-power points"],
    explain=["A guitar string that rings long has a high Q and low damping.", "The width of the resonance peak at the half-power height is the quick way to get zeta from a test."],
    examTip="Draw the response curve and mark omega_1, omega_n, omega_2 at heights Q/sqrt(2) and Q.",
    figureHint="Amplitude against frequency: peak height Q (or X_res), horizontal line at peak/sqrt(2) cutting the curve at omega_1 and omega_2.",
    assumptions=["The example Q = 10 is a practice value, not from the paper."])

# ---------------------------------------------------------------- 25-2c
m, k, z, f = 200.0, 1.0e6, 0.05, 30.0
wn = sqrt(k / m); w = 2 * pi * f; r = w / wn; tz = 2 * z * r
num = sqrt(1 + tz ** 2); den = sqrt((1 - r ** 2) ** 2 + tz ** 2); TR = num / den
setv(TRpc=round(TR*100), m=m, k=k, z=z, f=f, wn=wn, w=w, r=r, tz=tz, num=num, den=den, TR=TR, r2=r ** 2, om=1 - r ** 2, den2=(1 - r ** 2) ** 2, tz2=tz ** 2)
expr_wn = "sqrt(1000000/200)"; expr_r = "2*pi*30/sqrt(1000000/200)"
SOL["25-2c"] = sol("u2-t2", "numerical", "none", None, "Force transmissibility of an isolator, asked once in the end-sem.",
    "Find the force transmissibility ratio of a 200 kg machine on a spring isolator with zeta = 0.05 when the disturbance is 30 Hz.",
    "Force transmissibility compares the force reaching the foundation with the force acting. Get r = omega/omega_n first, then use the transmissibility formula.",
    [S("Step 1: natural frequency. WHY: the isolator behaves as a spring-mass-damper, so its natural frequency is sqrt(k/m).", r"$$\omega_n=\sqrt{\frac{k}{m}}=\sqrt{\frac{@k@}{@m@}}=@wn@\ \mathrm{rad/s}$$"),
     S("Step 2: forcing frequency in rad/s. WHY: omega = 2 pi f converts cycles per second to radians per second.", r"$$\omega=2\pi f=2\pi(30)=@w@\ \mathrm{rad/s}$$"),
     S("Step 3: frequency ratio. WHY: transmissibility depends only on r and zeta.", r"$$r=\frac{\omega}{\omega_n}=\frac{@w@}{@wn@}=@r@$$"),
     S("Step 4: damping term. WHY: 2 zeta r appears in both numerator and denominator.", r"$$2\zeta r=2(@z@)(@r@)=@tz@$$"),
     S("Step 5: numerator and denominator. WHY: numerator is the effect of the damper force passing through; denominator is the dynamic stiffness.",
       r"$$\text{num}=\sqrt{1+(@tz@)^2}=@num@,\qquad \text{den}=\sqrt{(1-@r2@)^2+(@tz@)^2}=@den@$$"),
     S("Step 6: transmissibility ratio.", r"$$TR=\frac{@num@}{@den@}=@TR@$$"),
     S("CHECK: r = @r@ is greater than sqrt(2) = 1.414, so TR < 1 and the isolator really isolates. The machine is above resonance, so r > 1 is a good design.")],
    "Force transmissibility ratio TR = @TR@ (about @TRpc@ percent of the force reaches the base).",
    ["omega_n, omega, r", "TR formula with both numerator and denominator", "number substitution", "TR < 1 comment"],
    given=[r"$m=@m@\ \mathrm{kg},\ k=@k@\ \mathrm{N/m},\ \zeta=@z@,\ f=@f@\ \mathrm{Hz}$"], find=["Force transmissibility ratio TR"],
    formulas=[F_WN, F_RPM, F_TR],
    explain=["TR is the fraction of the shaking force that gets through the isolator.", "Isolation works only when r is greater than 1.414."],
    examTip="Write the formula first, then r, then substitute. Do not forget the 1 + (2 zeta r)^2 in the numerator.",
    assumptions=["The disturbance is treated as a harmonic force or base motion at 30 Hz; the same expression gives force transmitted to the base and motion transmitted to the machine."],
    check=[ck("omega_n", expr_wn), ck("r", expr_r), ck("TR", "sqrt(1+(2*0.05*(2*pi*30/sqrt(1000000/200)))**2)/sqrt((1-(2*pi*30/sqrt(1000000/200))**2)**2+(2*0.05*(2*pi*30/sqrt(1000000/200)))**2)")])

# ---------------------------------------------------------------- 25-2d and twin m18b-2
def engine(mm, kf, kr, F0, fa, fb, lab_a, lab_b, rf=False):
    kt = 2 * kf + 2 * kr
    wn_ = sqrt(kt / mm); N_ = wn_ * 60 / (2 * pi)
    out = dict(kt=kt, wn=wn_, N=N_, fn=wn_ / (2 * pi))
    return out


mm, kf, kr, F0 = 250.0, 20e6, 36e6, 1000.0
kt = 2 * kf + 2 * kr; wn = sqrt(kt / mm); N = wn * 60 / (2 * pi); fn = wn / (2 * pi)
w1 = 2 * pi * 65; w2 = 2 * pi * 170
d1 = kt - mm * w1 ** 2; d2 = kt - mm * w2 ** 2
X1 = F0 / d1; X2 = F0 / d2
setv(mm=mm, kf=kf, kr=kr, F0=F0, kt=kt, wn=wn, N=N, fn=fn, w1=w1, w2=w2, mw1=mm * w1 ** 2, mw2=mm * w2 ** 2, d1=d1, d2=d2, X1=X1, X2=abs(X2), X1mm=X1 * 1e3, X2mm=abs(X2) * 1e3,
     X1um=X1 * 1e6, X2um=abs(X2) * 1e6, r1=w1 / wn, r2=w2 / wn)
expKT = "2*20000000+2*36000000"
SOL["25-2d"] = sol("u2-t1", "numerical", "none", None, "Undamped forced response of an engine on four springs, asked once in the end-sem.",
    "Four springs act together, so add their stiffness. Resonance is when the engine (excitation) frequency equals omega_n. The response at two other frequencies uses the undamped amplitude formula.",
    "The four springs are in parallel (all carry the same deflection), so stiffnesses add. Resonance occurs at omega = omega_n. For the undamped system X = F0/(k - m omega^2).",
    [S("Step 1: total stiffness. WHY: springs sharing one deflection are in parallel, stiffnesses add.", r"$$k=2(20\times10^6)+2(36\times10^6)=@kt@\ \mathrm{N/m}$$"),
     S("Step 2: natural frequency. WHY: resonance happens when the exciting frequency equals this.", r"$$\omega_n=\sqrt{\frac{k}{m}}=\sqrt{\frac{@kt@}{@mm@}}=@wn@\ \mathrm{rad/s}\ (f_n=@fn@\ \mathrm{Hz})$$"),
     S("(i) Resonance speed. WHY: N rpm = omega x 60 / 2 pi.", r"$$N=\frac{60\,\omega_n}{2\pi}=\frac{60(@wn@)}{2\pi}=@N@\ \mathrm{rpm}$$"),
     S("(ii) Undamped steady-state amplitude. WHY: with c = 0 the formula of the damped case reduces to this, the sign of the denominator gives the phase.", r"$$X=\frac{F_0}{k-m\omega^2}$$"),
     S("At 65 Hz: omega = 2 pi (65) = @w1@ rad/s, r = @r1@ (below resonance).", r"$$m\omega^2=@mw1@,\quad k-m\omega^2=@d1@\ \mathrm{N/m}$$"),
     S("Amplitude at 65 Hz. WHY: positive denominator, so the motion is in phase with the force.", r"$$X=\frac{1000}{@d1@}=@X1@\ \mathrm{m}=@X1um@\ \mu\mathrm{m}$$"),
     S("At 170 Hz: omega = 2 pi (170) = @w2@ rad/s, r = @r2@ (above resonance).", r"$$m\omega^2=@mw2@,\quad k-m\omega^2=@d2@\ \mathrm{N/m}$$"),
     S("Amplitude at 170 Hz. WHY: the negative sign means the motion is opposite to the force (phase 180 degrees); the size is the modulus.", r"$$X=\frac{1000}{@d2@}=-@X2@\ \mathrm{m}\ \Rightarrow\ |X|=@X2um@\ \mu\mathrm{m}$$"),
     S("CHECK: omega_n (@wn@ rad/s = @fn@ Hz) lies between 65 and 170 Hz, so one response is in phase and one is reversed. The 65 Hz amplitude is larger because it is nearer resonance.")],
    "(i) Resonance at N = @N@ rpm (omega_n = @wn@ rad/s). (ii) 65 Hz: X = @X1um@ micrometre in phase; 170 Hz: X = @X2um@ micrometre, 180 degrees out of phase.",
    ["parallel springs added", "omega_n and rpm", "undamped response formula", "two amplitudes with phase comment"],
    given=[r"$m=@mm@\ \mathrm{kg}$, front springs $2\times20$ MN/m, rear springs $2\times36$ MN/m", r"$F=1000\sin\omega t$ N"], find=["Resonance speed in rpm", "Response at 65 Hz and 170 Hz"],
    formulas=[F_WN, FO("Undamped forced amplitude", r"$$X=\frac{F_0}{|k-m\omega^2|}$$", "F_0 force amplitude (N); k total stiffness (N/m); m mass (kg); omega exciting frequency (rad/s)"), F_RPM],
    assumptions=["Weight 250 kg is taken as the mass 250 kg; damping is not given, so the system is undamped.", "All four springs act in parallel."],
    explain=["Four springs side by side are stiffer than one.", "Below resonance the engine moves with the force, above resonance against it."],
    examTip="Convert Hz to rad/s before using the formula. Write the minus sign above resonance.",
    check=[ck("k total", expKT), ck("omega_n", "sqrt(112000000/250)"), ck("rpm", "60*sqrt(112000000/250)/(2*pi)"),
           ck("X at 65 Hz", "1000/(112000000-250*(2*pi*65)**2)"), ck("X at 170 Hz", "1000/(250*(2*pi*170)**2-112000000)")])

mm2, kf2, kr2, F02 = 240.0, 16e6, 32e6, 100.0
kt2 = 2 * kf2 + 2 * kr2; wn2 = sqrt(kt2 / mm2); N2 = wn2 * 60 / (2 * pi)
Xa = F02 / (kt2 * (1 - 0.25)); Xb = F02 / (kt2 * (4 - 1))
setv(mm=mm2, kt=kt2, wn=wn2, N=N2, fn=wn2 / (2 * pi), wh=wn2 / 2, wd=wn2 * 2, Xa=Xa, Xb=Xb, Xau=Xa * 1e6, Xbu=Xb * 1e6, F0=F02, ka=kt2 * 0.75, kb=kt2 * 3)
SOL["m18b-2"] = sol("u2-t1", "numerical", "concept", "25-2d", "Same method as 25-2d with different data (240 kg, 16 and 32 MN/m, 100 N).",
    "Add the four spring stiffnesses, find omega_n and the resonance speed, then evaluate the undamped amplitude at r = 1/2 and r = 2.",
    "Using r = omega/omega_n the undamped amplitude is X = F0 / (k |1 - r^2|), which gives the two responses directly.",
    [S("Step 1: total stiffness. WHY: four springs in parallel.", r"$$k=2(16\times10^6)+2(32\times10^6)=@kt@\ \mathrm{N/m}$$"),
     S("Step 2: natural frequency. WHY: resonance occurs when the exciting frequency equals omega_n.", r"$$\omega_n=\sqrt{\frac{@kt@}{@mm@}}=@wn@\ \mathrm{rad/s}$$"),
     S("Step 3: resonance speed. WHY: N = 60 omega/2 pi.", r"$$N=\frac{60(@wn@)}{2\pi}=@N@\ \mathrm{rpm}\ (f_n=@fn@\ \mathrm{Hz})$$"),
     S("Step 4: half the resonance frequency, r = 0.5. WHY: the amplitude formula of the undamped case.", r"$$X=\frac{F_0}{k(1-r^2)}=\frac{100}{(@kt@)(0.75)}=@Xa@\ \mathrm{m}=@Xau@\ \mu\mathrm{m}\ (\text{in phase})$$"),
     S("Step 5: double the resonance frequency, r = 2. WHY: 1 - r^2 is negative, so the response is opposite to the force.", r"$$X=\frac{100}{(@kt@)(1-4)}=-@Xb@\ \mathrm{m},\ |X|=@Xbu@\ \mu\mathrm{m}\ (\text{180 degrees out of phase})$$"),
     S("CHECK: the amplitude at r = 2 is smaller than at r = 0.5 because |1 - r^2| = 3 against 0.75.")],
    "Resonance at N = @N@ rpm. At f_n/2: X = @Xau@ micrometre (in phase). At 2 f_n: X = @Xbu@ micrometre (opposite phase).",
    ["total k", "omega_n, rpm", "X at r = 0.5", "X at r = 2 with sign comment"],
    given=[r"$m=@mm@\ \mathrm{kg}$, springs $2\times16$ and $2\times32$ MN/m", r"$F_0=100$ N"], find=["Resonance speed", "Response at 0.5 and 2 times resonance"],
    formulas=[F_WN, FO("Undamped amplitude", r"$$X=\frac{F_0}{k|1-r^2|}$$", "F_0 (N); k (N/m); r = omega/omega_n"), F_RPM],
    assumptions=["Weight 240 kg is taken as mass 240 kg. No damping is given, so the system is undamped."],
    check=[ck("k", "2*16000000+2*32000000"), ck("omega_n", "sqrt(96000000/240)"), ck("rpm", "60*sqrt(96000000/240)/(2*pi)"),
           ck("X half", "100/(96000000*0.75)"), ck("X double", "100/(96000000*3)")])

# ---------------------------------------------------------------- 25-2e
E = 200e9; Lh = 1.2; dd = 0.025; P = 250.0
I = pi * dd ** 4 / 64; kk = 192 * E * I / Lh ** 3; delta = P / kk; mm = P / g
wn = sqrt(kk / mm); Nc = wn * 60 / (2 * pi); rr = 0.5; ratio = rr ** 2 / (1 - rr ** 2)
setv(E=E, Lh=Lh, dd=dd, P=P, I=I, EI=E * I, kk=kk, delta=delta, dmm=delta * 1e3, mm=mm, wn=wn, Nc=Nc, rr=rr, ratio=ratio, wh=0.5 * wn, ratio2=ratio)
SOL["25-2e"] = sol("u2-t3", "numerical", "none", None, "Critical speed of a fixed-fixed shaft with a central load, asked once in the end-sem (OR part).",
    "Get the shaft stiffness from the given deflection formula, then omega_n = sqrt(k/m) is the critical speed. At half that speed use the undamped whirl ratio y/e = r^2/(1 - r^2).",
    "A shaft with a central disc is a spring-mass system. Its critical speed (the speed at which the shaft whirls with a very large amplitude) equals the bending natural frequency.",
    [S("Step 1: second moment of area. WHY: needed for the bending stiffness.", r"$$I=\frac{\pi d^4}{64}=\frac{\pi(0.025)^4}{64}=@I@\ \mathrm{m^4}$$"),
     S("Step 2: stiffness from the given deflection. WHY: k = load / deflection, and delta = P L^3/(192 E I) for fixed-fixed ends.", r"$$\delta=\frac{PL^3}{192EI}\ \Rightarrow\ k=\frac{P}{\delta}=\frac{192EI}{L^3}=\frac{192(@E@)(@I@)}{(1.2)^3}=@kk@\ \mathrm{N/m}$$"),
     S("Step 3: mass of the load. WHY: P = 250 N is the weight of the disc, m = W/g.", r"$$m=\frac{P}{g}=\frac{250}{9.81}=@mm@\ \mathrm{kg}$$"),
     S("Step 4: critical angular speed. WHY: whirling resonance occurs when the shaft speed equals the natural frequency of bending.", r"$$\omega_c=\sqrt{\frac{k}{m}}=\sqrt{\frac{@kk@}{@mm@}}=@wn@\ \mathrm{rad/s}$$"),
     S("Step 5: in rpm.", r"$$N_c=\frac{60\,\omega_c}{2\pi}=@Nc@\ \mathrm{rpm}$$"),
     S("Step 6: speed ratio at half the critical speed, r = 0.5. WHY: the whirl equation m(y'' + ...) gives y/e = r^2/(1 - r^2) for no damping.", r"$$\frac{y}{e}=\frac{r^2}{|1-r^2|}=\frac{0.25}{1-0.25}=@ratio@$$"),
     S("CHECK: below the critical speed y/e is positive and less than 1 here (@ratio@), and y/e tends to infinity as r tends to 1. Units: k in N/m and m in kg give omega in rad/s.")],
    "First critical speed N_c = @Nc@ rpm (omega_c = @wn@ rad/s). At half the critical speed y/e = 1/3 = @ratio@.",
    ["I = pi d^4/64", "k = 192EI/L^3", "m = P/g", "omega_c and N_c", "y/e = r^2/(1 - r^2)"],
    given=[r"$L=@Lh@\ \mathrm{m},\ d=25\ \mathrm{mm},\ P=@P@\ \mathrm{N},\ E=200\ \mathrm{GPa}$"], find=["First critical speed (rpm)", "y/e at 0.5 N_c"],
    formulas=[FO("Fixed-fixed beam stiffness", r"$$k=\frac{P}{\delta}=\frac{192EI}{L^3}$$", "E Young's modulus (Pa); I second moment of area (m^4); L length (m)"),
              FO("Whirl amplitude ratio (no damping)", r"$$\frac{y}{e}=\frac{r^2}{1-r^2}$$", "y shaft whirl amplitude (m); e eccentricity (m); r = omega/omega_c"), F_WN, F_RPM],
    assumptions=["Unit of E is missing in the print; E = 200 GPa (steel) is used.", "P = 250 N is the weight of the load (disc) so its mass is 250/9.81 kg; the shaft mass is neglected as stated.", "Shaft is a single degree of freedom system, as the question says."],
    explain=["The shaft is a stiff spring and the disc a mass, so the critical speed is just sqrt(k/m).", "At half the critical speed the shaft bows out by one third of the disc offset."],
    examTip="State E = 200 GPa as an assumption in one line. Use k = 192EI/L^3.",
    check=[ck("I", "pi*0.025**4/64", 1e-12), ck("k", "192*200000000000*(pi*0.025**4/64)/1.2**3"), ck("omega_c", "sqrt(192*200000000000*(pi*0.025**4/64)/1.2**3/(250/9.81))"),
           ck("N_c", "60*sqrt(192*200000000000*(pi*0.025**4/64)/1.2**3/(250/9.81))/(2*pi)"), ck("y/e", "0.25/(1-0.25)")])

# ---------------------------------------------------------------- m25a-2
E = 210e9; Lh = 1.2; dd = 0.02; mm = 15.0
I = pi * dd ** 4 / 64; kk = 48 * E * I / Lh ** 3; wn = sqrt(kk / mm); Nc = wn * 60 / (2 * pi); delta = mm * g / kk
setv(E=E, I=I, EI=E * I, kk=kk, mm=mm, wn=wn, Nc=Nc, fn=wn / (2 * pi), delta=delta, dmm=delta * 1e3)
SOL["m25a-2"] = sol("u2-t3", "numerical", "concept", "25-2e", "Same method as 25-2e (shaft stiffness then omega_c = sqrt(k/m)); simply supported ends.",
    "Simply supported shaft with a central mass: find the stiffness 48EI/L^3, then the critical speed equals the natural frequency.",
    "For a massless shaft with one disc, the critical speed is the natural frequency of the spring-mass system formed by shaft and disc.",
    [S("Step 1: second moment of area. WHY: bending stiffness depends on I.", r"$$I=\frac{\pi d^4}{64}=\frac{\pi(0.02)^4}{64}=@I@\ \mathrm{m^4}$$"),
     S("Step 2: stiffness of a simply supported beam with a central load. WHY: delta = W L^3/(48 E I), and k = W/delta.", r"$$k=\frac{48EI}{L^3}=\frac{48(@E@)(@I@)}{(1.2)^3}=@kk@\ \mathrm{N/m}$$"),
     S("Step 3: critical angular speed. WHY: whirl resonance at omega = omega_n.", r"$$\omega_c=\sqrt{\frac{k}{m}}=\sqrt{\frac{@kk@}{15}}=@wn@\ \mathrm{rad/s}$$"),
     S("Step 4: in rpm.", r"$$N_c=\frac{60\,\omega_c}{2\pi}=@Nc@\ \mathrm{rpm}$$"),
     S("CHECK: static deflection mg/k = @dmm@ mm, and omega_c = sqrt(g/delta) gives the same @wn@ rad/s.")],
    "Critical speed N_c = @Nc@ rpm (omega_c = @wn@ rad/s, f = @fn@ Hz).",
    ["I", "k = 48EI/L^3", "omega_c = sqrt(k/m)", "N_c in rpm"],
    given=[r"$L=1.2\ \mathrm{m},\ d=20\ \mathrm{mm},\ m=15\ \mathrm{kg},\ E=210\ \mathrm{GPa}$"], find=["Critical speed of the rotor-shaft system"],
    formulas=[FO("Simply supported beam stiffness", r"$$k=\frac{48EI}{L^3}$$", "E (Pa); I (m^4); L (m)"), F_WN, F_RPM],
    check=[ck("I", "pi*0.02**4/64", 1e-12), ck("k", "48*210000000000*(pi*0.02**4/64)/1.2**3"), ck("omega_c", "sqrt(48*210000000000*(pi*0.02**4/64)/1.2**3/15)"), ck("N_c", "60*sqrt(48*210000000000*(pi*0.02**4/64)/1.2**3/15)/(2*pi)")],
    explain=["It is the same idea as a mass on a spring: stiffer shaft or lighter disc means a higher critical speed."], examTip="Quote the 48EI/L^3 formula first.")

# ---------------------------------------------------------------- 24-2c / m26a-2a
k = 4000.0; F0 = 100.0; fq = 5.0; Xm = 0.02
wq = 2 * pi * fq; mw = k + F0 / Xm; mq = mw / wq ** 2; fw = sqrt(k / mq)
setv(k=k, F0=F0, fq=fq, Xm=Xm, wq=wq, stat=F0 / k, statmm=F0 / k * 1e3, F0X=F0 / Xm, mw=mw, mq=mq, wnq=fw, rq=wq / fw, wq2=wq ** 2, dyn=F0 / Xm)
def mass_entry(rtype, of, note):
    return sol("u2-t1", "numerical", rtype, of, note,
    "Use the undamped forced amplitude X = F0/|k - m omega^2| and solve for m. Only one root is physically possible.",
    "With no damping stated the amplitude is the force divided by the dynamic stiffness |k - m omega^2|. Solving for m gives the mass.",
    [S("Step 1: forcing frequency in rad/s. WHY: the formula needs omega, not Hz.", r"$$\omega=2\pi f=2\pi(5)=@wq@\ \mathrm{rad/s}$$"),
     S("Step 2: undamped amplitude formula. WHY: with c = 0 the response is F0 divided by the difference between spring force and inertia force.", r"$$X=\frac{F_0}{|k-m\omega^2|}$$"),
     S("Step 3: required dynamic stiffness. WHY: rearranging gives the size of (k - m omega^2).", r"$$|k-m\omega^2|=\frac{F_0}{X}=\frac{100}{0.02}=@F0X@\ \mathrm{N/m}$$"),
     S("Step 4: two cases. Case A: k - m omega^2 = +5000 gives m omega^2 = 4000 - 5000 = -1000, so m is negative (impossible). Case B: k - m omega^2 = -5000 gives m omega^2 = 9000.", r"$$m\omega^2=k+\frac{F_0}{X}=4000+5000=@mw@$$"),
     S("Step 5: mass. WHY: divide by omega squared.", r"$$m=\frac{@mw@}{(@wq@)^2}=\frac{@mw@}{@wq2@}=@mq@\ \mathrm{kg}$$"),
     S("CHECK: omega_n = sqrt(4000/@mq@) = @wnq@ rad/s is below omega = @wq@ rad/s (r = @rq@ > 1), so the mass vibrates above resonance and the amplitude 20 mm is below the static deflection F0/k = @statmm@ mm, as it must be.")],
    "m = @mq@ kg.",
    ["omega = 2 pi f", "undamped amplitude formula", "the negative root rejected", "m numerical value with unit"],
    given=[r"$k=@k@\ \mathrm{N/m},\ F_0=@F0@\ \mathrm{N},\ f=@fq@\ \mathrm{Hz},\ X=@Xm@\ \mathrm{m}$"], find=["Mass m"],
    formulas=[FO("Undamped forced amplitude", r"$$X=\frac{F_0}{|k-m\omega^2|}$$", "F_0 (N); k (N/m); m (kg); omega (rad/s)"), F_RPM],
    assumptions=["No damping is mentioned, so the system is taken as undamped."],
    explain=["The 20 mm amplitude is smaller than F0/k = 25 mm, which only happens above resonance.", "So the inertia term m omega^2 is larger than k."],
    examTip="Show why the first root is rejected; that is the reasoning mark.",
    check=[ck("omega", "2*pi*5"), ck("F0/X", "100/0.02"), ck("m", "(4000+100/0.02)/(2*pi*5)**2")])
SOL["24-2c"] = mass_entry("none", None, "Mass from the forced amplitude, first asked in the end-sem 2024.")
SOL["m26a-2a"] = mass_entry("exact", "24-2c", "Same words and data as 24-2c.")

# ---------------------------------------------------------------- 24-2d
z0 = 0.1; rp = sqrt(1 - 2 * z0 ** 2); Mp = 1 / (2 * z0 * sqrt(1 - z0 ** 2))
setv(z0=z0, rp=rp, Mp=Mp, Mq=1 / (2 * z0))
SOL["24-2d"] = sol("u2-t1", "theory", "none", None, "Derivation of peak amplitude of a damped system, asked once in the end-sem.",
    "Maximise the magnification factor with respect to r and report the r at the peak and the maximum amplitude.",
    "The peak of the amplitude curve is not exactly at r = 1 for a damped system. It is found by setting the derivative of the denominator to zero.",
    [S("Start: steady-state amplitude of m x'' + c x' + k x = F0 sin(omega t). WHY: this is the standard result from the complex (vector) solution.", r"$$X=\frac{F_0/k}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$"),
     S("X is maximum when the denominator is minimum. Let D = (1 - r^2)^2 + (2 zeta r)^2. WHY: F0/k is a constant.", r"$$D=(1-r^2)^2+4\zeta^2r^2$$"),
     S("Differentiate and put dD/dr = 0. WHY: a stationary point of D.", r"$$\frac{dD}{dr}=-4r(1-r^2)+8\zeta^2r=0\ \Rightarrow\ r=0\ \text{or}\ 1-r^2=2\zeta^2$$"),
     S("The non-zero root is the frequency ratio at maximum amplitude. WHY: r = 0 is the static case, not a peak.", r"$$r=\sqrt{1-2\zeta^2}\qquad(\zeta<0.707)$$"),
     S("Put this r back in D. WHY: gives the least value of D.", r"$$D_{min}=(2\zeta^2)^2+4\zeta^2(1-2\zeta^2)=4\zeta^2(1-\zeta^2)$$"),
     S("Maximum amplitude.", r"$$X_{max}=\frac{F_0}{k}\cdot\frac{1}{2\zeta\sqrt{1-\zeta^2}}$$"),
     S("Remark: for small damping, r is about 1 and X_max is about F0/(2 zeta k) = Q x static deflection. Example zeta = @z0@: r = @rp@ and X_max/(F0/k) = @Mp@."),
     S("CHECK: when zeta tends to 0, r tends to 1 and X_max tends to infinity (resonance). When zeta is at least 0.707 there is no peak and X decreases steadily from F0/k.")],
    "r = sqrt(1 - 2 zeta^2) and X_max = (F0/k) / (2 zeta sqrt(1 - zeta^2)).",
    ["amplitude formula", "D(r) and its derivative set to zero", "r = sqrt(1 - 2 zeta^2)", "X_max expression", "zeta < 0.707 condition", "sketch"],
    explain=["Damping pulls the peak slightly to the left of r = 1.", "The more the damping, the lower and flatter the peak."],
    examTip="Write the derivative step clearly; that is where the marks are. Draw M against r for several zeta.",
    figureHint="Magnification factor M against r for zeta = 0, 0.1, 0.25, 0.5, 0.707, 1; mark the peaks left of r = 1.")

# ---------------------------------------------------------------- 24-2e / 18-2b
r2 = 0.75; Dsq = (1 - r2 ** 2) ** 2; zz = sqrt(Dsq / (16 - 4 * r2 ** 2)) if False else sqrt(Dsq / (4 * 4 - 4 * r2 ** 2))
# 20/10 = 2: sqrt(D)/(2 z)=2 -> D+4 z^2 r^2 = 16 z^2
zz = sqrt(Dsq / (16 - 4 * r2 ** 2))
setv(Dsq=Dsq, r2q=r2 ** 2, om2=1 - r2 ** 2, zz=zz, zz2=zz ** 2, c16=16 - 4 * r2 ** 2, tr=2 * zz * r2)
def zeta_entry(rtype, of, note, assump):
    return sol("u2-t1", "numerical", rtype, of, note,
    "Use the ratio of the two amplitudes so that F0 and k cancel, then solve for zeta.",
    "The unknown force and stiffness cancel when the amplitude at resonance is divided by the amplitude at 0.75 times resonance. That leaves only zeta.",
    [S("Step 1: amplitude at resonance (r = 1). WHY: put r = 1 in the amplitude formula.", r"$$X_1=\frac{F_0/k}{2\zeta}=20\ \mathrm{mm}$$"),
     S("Step 2: amplitude at r = 0.75. WHY: use the full formula.", r"$$X_2=\frac{F_0/k}{\sqrt{(1-0.75^2)^2+(2\zeta\,0.75)^2}}=10\ \mathrm{mm}$$"),
     S("Step 3: divide Step 1 by Step 2. WHY: F0/k cancels.", r"$$\frac{X_1}{X_2}=\frac{\sqrt{(@om2@)^2+(1.5\zeta)^2}}{2\zeta}=2$$"),
     S("Step 4: square both sides. WHY: removes the square root.", r"$$@Dsq@+2.25\zeta^2=16\zeta^2$$"),
     S("Step 5: solve.", r"$$\zeta^2=\frac{@Dsq@}{13.75}=@zz2@\ \Rightarrow\ \zeta=@zz@$$"),
     S("CHECK: with zeta = @zz@, X_1/(F0/k) = 1/(2 zeta) = @Mq2@ and X_2/(F0/k) = @M75@, ratio = 2, as required. zeta is below 0.707, so the answer is valid.")],
    "Damping ratio zeta = @zz@ (about 11.8 percent of critical).",
    ["amplitude at r = 1", "amplitude at r = 0.75", "ratio and squaring", "zeta value"],
    given=[r"$X(r=1)=20\ \mathrm{mm},\ X(r=0.75)=10\ \mathrm{mm}$"], find=["Damping ratio zeta"],
    formulas=[F_MAG],
    assumptions=assump, explain=["At resonance the amplitude is 1/(2 zeta) times the static deflection. A bigger drop at 0.75 means lighter damping."],
    examTip="Do not try to find F0 and k separately; divide the two equations.",
    check=[ck("zeta", "sqrt((1-0.75**2)**2/(16-4*0.75**2))"), ck("ratio", "sqrt((1-0.75**2)**2+(2*sqrt((1-0.75**2)**2/(16-4*0.75**2))*0.75)**2)/(2*sqrt((1-0.75**2)**2/(16-4*0.75**2)))"),
           ck("X1 factor", "1/(2*sqrt((1-0.75**2)**2/(16-4*0.75**2)))")])
M1 = 1 / (2 * zz); M75 = 1 / sqrt(Dsq + (2 * zz * r2) ** 2)
setv(Mq2=M1, M75=M75)
SOL["18-2b"] = zeta_entry("none", None, "Damping ratio from two amplitudes, first asked in the 2018 end-sem. The 2024 paper repeats it with a cut scan.", ["Resonance is taken at r = 1."])
SOL["24-2e"] = zeta_entry("exact", "18-2b", "The 2024 scan is cut at the right edge; the question is the 2018 question (compare 18-2b).",
    ["The 2024 print is cut off. The 10 mm value at 0.75 times the resonant frequency is not visible; it is taken from the 2018 paper (18-2b): 20 mm at resonance and 10 mm at r = 0.75, with a harmonic force.", "Resonance is taken at r = 1."])
# note: exact twin of 18-2b but 24 is newer; classify 24-2e as the head for the order newest first
SOL["24-2e"]["repeat"] = {"type": "none", "of": None, "note": "First in the order newest first. The 2024 scan is cut at the right edge; the data is completed from 18-2b (20 mm at resonance, 10 mm at 0.75 times resonance)."}
SOL["18-2b"]["repeat"] = {"type": "exact", "of": "24-2e", "note": "Same question and data as 24-2e (the 2018 print is the complete one)."}

# ---------------------------------------------------------------- 24-3c
SOL["24-3c"] = sol("u2-t4", "theory", "none", None, "Types of sensors, asked once in the end-sem.",
    "List the response sensors (measure the motion of the structure) and excitation devices (put energy into it).",
    "In a vibration test, an excitation device shakes the structure and response sensors record how it moves.",
    [S("Response sensors (transducers) by quantity measured. WHY: the choice depends on frequency range and what is needed."),
     S("(a) Displacement: potentiometer, LVDT (linear variable differential transformer), eddy-current proximity probe, laser displacement sensor."),
     S("(b) Velocity: electrodynamic (moving coil and magnet) velocity pickup, laser Doppler vibrometer."),
     S("(c) Acceleration: piezoelectric accelerometer, strain-gauge accelerometer, capacitive and MEMS accelerometer."),
     S("(d) Strain: electrical resistance strain gauge, piezoelectric film."),
     S("Excitation devices (exciters). WHY: they apply a known force to the structure."),
     S("(e) Electrodynamic shaker, electrohydraulic shaker, mechanical shaker with rotating eccentric masses (unbalance shaker), piezoelectric shaker."),
     S("(f) Impact (modal) hammer with a force sensor, drop test or step relaxation; the force is measured by a force transducer or load cell."),
     S("CHECK: every sensor is in two parts, the sensing element and a signal conditioner; each quantity has at least two sensor types listed.")],
    "Response: displacement (LVDT, proximity probe), velocity (electrodynamic pickup, laser vibrometer), acceleration (piezoelectric, strain gauge, MEMS accelerometer), strain gauge. Excitation: electrodynamic, electrohydraulic, mechanical unbalance shakers and impact hammer with force transducer.",
    ["response sensors grouped by displacement, velocity, acceleration", "excitation devices: shakers and impact hammer", "force transducer for the input"],
    explain=["Sensors listen, exciters push."], examTip="Write two lists with headings; three marks need at least 5 to 6 names.")

# ---------------------------------------------------------------- 23-2a
SOL["23-2a"] = sol("u2-t3", "theory", "none", None, "Phase reversal in whirling, asked once in the end-sem.",
    "Explain how the heavy point of the disc moves from the outside to the inside of the shaft centre as the speed crosses the critical speed.",
    "Whirl amplitude and phase both change near the critical speed. Past it the disc centre of gravity lies between the shaft centre and the bearing axis, which is called phase reversal.",
    [S("Set up: O = bearing axis, S = shaft (geometric) centre of the disc, G = centre of gravity of the disc, e = SG (eccentricity), y = OS (whirl radius). WHY: the equation of motion is written for G."),
     S("Whirl amplitude (undamped).", r"$$\frac{y}{e}=\frac{r^2}{1-r^2},\quad r=\frac{\omega}{\omega_n}$$"),
     S("Below the critical speed (r < 1): y/e is positive; O, S and G lie in one line with G on the outside of S. The heavy point is outside the shaft centre. WHY: the shaft deflects in the direction of the unbalance force."),
     S("At r = 1 the amplitude is large; the phase changes through 90 degrees (damped case)."),
     S("Above the critical speed (r > 1): y/e is negative; G lies between O and S (inside). The phase has changed by 180 degrees. This is the phase reversal. WHY: the unbalance force now acts opposite to the shaft deflection."),
     S("For r much greater than 1, y/e tends to -1, so y = -e, G falls on the bearing axis O. The disc rotates about its own centre of gravity. This is self-centring."),
     S("CHECK: for the damped case the phase angle is tan phi = 2 zeta r/(1 - r^2), moving from 0 to 180 degrees through resonance.")],
    "Below the critical speed G is outside S (in phase); above it G lies between O and S (180 degrees reversed), and for large r G falls on the bearing axis: self-centring.",
    ["O, S, G definitions", "y/e = r^2/(1 - r^2)", "positions below, at and above critical speed", "self-centring"],
    explain=["Fast shafts spin about their centre of mass, so they run smoother above the critical speed."],
    examTip="Sketch the three O, S, G diagrams.",
    figureHint="Three small diagrams (r<1, r=1, r>1) with O, S, G in a line; G outside S, then between O and S. Plus y/e against r.")

# ---------------------------------------------------------------- 23-2b
SOL["23-2b"] = sol("u2-t2", "theory", "concept", "25-2c", "Formula part of the force transmissibility question; 25-2c uses it in a numerical.",
    "Write TR = F_T/F_0 in terms of r and zeta.",
    "The transmitted force is the spring force plus the damper force, which are 90 degrees apart, so they add as a vector sum.",
    [S("Transmitted force amplitude. WHY: spring force kX and damper force c omega X are 90 degrees out of phase.", r"$$F_T=X\sqrt{k^2+(c\omega)^2}$$"),
     S("Put in X from the forced response. WHY: X = (F0/k) M.", r"$$TR=\frac{F_T}{F_0}=\sqrt{\frac{1+(2\zeta r)^2}{(1-r^2)^2+(2\zeta r)^2}}$$"),
     S("Here r = omega/omega_n and zeta = c/c_c. TR < 1 only when r > sqrt(2). CHECK: at r = 0, TR = 1; at r = sqrt(2), TR = 1 for any damping.")],
    "TR = sqrt[(1 + (2 zeta r)^2) / ((1 - r^2)^2 + (2 zeta r)^2)], with r = omega/omega_n.",
    ["formula with both parts", "symbols defined"], formulas=[F_TR],
    explain=["Same formula is used for the motion transmitted from a moving base to a machine."], examTip="Write the symbols: r and zeta.")

# ---------------------------------------------------------------- 23-2c, 18-5b
ACC_STEPS = [
    S("Principle: a seismic mass m on a spring k and damper c is attached to a case that is fixed to the vibrating body. WHY: the mass stays almost still in space only if the case moves a lot compared with it, the instrument measures the relative motion between mass and case."),
    S("Let the body move y = Y sin(omega t) and the relative motion of the mass z = x - y. The equation of motion in z is below. WHY: the base motion acts as an inertia force m omega^2 Y on the mass.", r"$$m\ddot z+c\dot z+kz=m\omega^2Y\sin\omega t$$"),
    S("Amplitude of the relative motion.", r"$$Z=\frac{Y\,r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}},\qquad r=\frac{\omega}{\omega_n}$$"),
    S("Accelerometer range: omega much smaller than omega_n (r less than about 0.3, that is, a high omega_n). Then the denominator is nearly 1. WHY: the mass follows the body, only the relative motion is small.", r"$$Z\approx\frac{\omega^2Y}{\omega_n^2}=\frac{\text{acceleration amplitude}}{\omega_n^2}$$"),
    S("So Z is proportional to the acceleration of the body. The instrument is stiff, light, damped with zeta about 0.7 for a flat frequency range, and gives a high usable frequency. In a piezoelectric accelerometer the crystal strain gives a charge proportional to Z."),
    S("CHECK: higher omega_n gives a wider flat range but lower sensitivity (Z = a/omega_n^2).")]
SOL["23-2c"] = sol("u2-t4", "theory", "none", None, "Accelerometer principle, asked once in the 2023 end-sem; 18-5b has it as the second half.",
    "Explain how a seismic spring-mass-damper instrument measures acceleration when omega is much less than omega_n.",
    "An accelerometer is a seismic instrument used far below its own natural frequency, where the relative displacement is proportional to the acceleration.",
    ACC_STEPS, "Z = (omega^2 Y)/omega_n^2 = a/omega_n^2 for r << 1: relative motion is proportional to acceleration.",
    ["seismic mass, spring, damper sketch", "equation for z", "Z/Y formula", "r << 1 gives Z = a/omega_n^2", "zeta about 0.7 comment"],
    formulas=[FO("Seismic response", r"$$\frac{Z}{Y}=\frac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", "Z amplitude of relative motion (m); Y amplitude of body motion (m); r = omega/omega_n; zeta damping ratio")],
    explain=["Think of the mass as a lazy passenger: at low frequency it moves with the body and the spring stretches in proportion to the push, which is acceleration."],
    examTip="Draw the case, mass, spring, damper and the pickup output.",
    figureHint="Seismic instrument: case fixed to the vibrating body (y), mass m inside on spring k and damper c, relative motion z, with a pickup at the mass.")
SOL["18-5b"] = sol("u2-t4", "theory", "concept", "23-2c", "Second half same as 23-2c; first half lists the vibration parameters.",
    "List the parameters used to measure vibration and explain the accelerometer.",
    "Vibration is described by how big, how fast and how often it is, and these are measured by displacement, velocity and acceleration sensors.",
    [S("Parameters used to quantify vibration. WHY: each answers a different question."),
     S("(i) Amplitude as peak, peak-to-peak, average and RMS (root mean square) value, of displacement, velocity or acceleration. WHY: displacement matters for clearances, velocity for severity and fatigue, acceleration for force."),
     S("(ii) Frequency in Hz (cycles per second) or rad/s, and the period. (iii) Phase angle between two signals. (iv) Spectrum (amplitude at each frequency)."),
     S("Relations for harmonic motion: velocity amplitude = omega x displacement amplitude, acceleration amplitude = omega^2 x displacement amplitude.", r"$$V=\omega X,\qquad A=\omega^2X$$")] + ACC_STEPS,
    "Parameters: amplitude (displacement, velocity, acceleration; peak, peak-to-peak, RMS), frequency, phase, spectrum. Accelerometer: seismic mass-spring, used at r << 1, Z = a/omega_n^2.",
    ["parameter list", "V = omega X and A = omega^2 X", "accelerometer sketch and Z/Y at low r"],
    explain=["Marks not printed on the paper, assume 7."], examTip="Do the parameter list quickly then spend time on the sketch.",
    figureHint="Seismic pick-up with case, mass, spring, damper and relative displacement z.")

# ---------------------------------------------------------------- 23-2d
W = 54.0; k = 1100.0; F0 = 5.0; c = 77.0
m = W / g; wn = sqrt(k / m); cc = 2 * sqrt(k * m); zeta = c / cc; Xres = F0 / (c * wn); wd = wn * sqrt(1 - zeta ** 2); wp = wn * sqrt(1 - 2 * zeta ** 2)
Xp = F0 / k / (2 * zeta * sqrt(1 - zeta ** 2))
setv(W=W, k=k, F0=F0, c=c, m=m, wn=wn, fn=wn / (2 * pi), cc=cc, zeta=zeta, cwn=c * wn, Xres=Xres, Xresmm=Xres * 1e3, wd=wd, fd=wd / (2 * pi), wp=wp, fp=wp / (2 * pi), Xp=Xp, Xpmm=Xp * 1e3, z2=zeta ** 2, om=1 - 2 * zeta ** 2, om1=1 - zeta ** 2)
SOL["23-2d"] = sol("u2-t1", "numerical", "none", None, "Forced vibration with viscous damping, asked once in the end-sem.",
    "Find m from the weight, then omega_n, zeta and the five requested quantities.",
    "Resonance for the textbook answer is omega = omega_n. The peak amplitude occurs slightly lower, at omega_n sqrt(1 - 2 zeta^2).",
    [S("Step 1: mass. WHY: weight W = m g.", r"$$m=\frac{54}{9.81}=@m@\ \mathrm{kg}$$"),
     S("Step 2: natural frequency. WHY: needed for resonance.", r"$$\omega_n=\sqrt{\frac{k}{m}}=\sqrt{\frac{1100}{@m@}}=@wn@\ \mathrm{rad/s}\ (@fn@\ \mathrm{Hz})$$"),
     S("Step 3: damping ratio. WHY: needed for phase and the peak.", r"$$c_c=2\sqrt{km}=@cc@\ \mathrm{N\,s/m},\qquad \zeta=\frac{77}{@cc@}=@zeta@$$"),
     S("(a) Resonant frequency. WHY: resonance means omega = omega_n.", r"$$\omega=\omega_n=@wn@\ \mathrm{rad/s}\ (@fn@\ \mathrm{Hz})$$"),
     S("(b) Amplitude at resonance. WHY: at r = 1 the spring and mass forces cancel, so only the damper resists: F0 = c omega X.", r"$$X=\frac{F_0}{c\,\omega_n}=\frac{5}{(77)(@wn@)}=@Xres@\ \mathrm{m}=@Xresmm@\ \mathrm{mm}$$"),
     S("(c) Phase angle at resonance. WHY: tan phi = 2 zeta r/(1 - r^2) tends to infinity at r = 1.", r"$$\phi=90^\circ$$"),
     S("(d) Damped natural frequency. WHY: damping lowers the free-vibration frequency.", r"$$\omega_d=\omega_n\sqrt{1-\zeta^2}=@wn@\sqrt{@om1@}=@wd@\ \mathrm{rad/s}\ (@fd@\ \mathrm{Hz})$$"),
     S("(e) Frequency at maximum amplitude. WHY: from dX/dr = 0, shown in the 24-2d derivation.", r"$$\omega_p=\omega_n\sqrt{1-2\zeta^2}=@wn@\sqrt{@om@}=@wp@\ \mathrm{rad/s}\ (@fp@\ \mathrm{Hz})$$"),
     S("The maximum amplitude there is X_max = (F0/k)/(2 zeta sqrt(1 - zeta^2)) = @Xpmm@ mm, slightly more than at omega_n.", r"$$X_{max}=\frac{5/1100}{2(@zeta@)\sqrt{@om1@}}=@Xp@\ \mathrm{m}$$"),
     S("CHECK: omega_p < omega_d < omega_n, always in this order; zeta < 0.707 so a peak exists.")],
    "(a) omega_n = @wn@ rad/s = @fn@ Hz; (b) X = @Xresmm@ mm; (c) 90 degrees; (d) omega_d = @wd@ rad/s; (e) omega_p = @wp@ rad/s (@fp@ Hz).",
    ["m and omega_n", "zeta", "(a) to (e) each with formula", "ordering omega_p < omega_d < omega_n"],
    given=[r"$W=@W@\ \mathrm{N},\ k=@k@\ \mathrm{N/m},\ F_0=@F0@\ \mathrm{N},\ c=@c@\ \mathrm{N\,s/m}$"], find=["(a) to (e) as in the question"],
    formulas=[F_WN, F_CC, FO("Damped frequency and peak frequency", r"$$\omega_d=\omega_n\sqrt{1-\zeta^2},\quad \omega_p=\omega_n\sqrt{1-2\zeta^2}$$", "omega_d damped natural frequency; omega_p frequency of peak amplitude (rad/s)"), F_PHASE],
    assumptions=["Resonant frequency means omega = omega_n (the usual textbook meaning); omega_p is given in (e)."],
    explain=["Resonance (omega_n), the damped frequency and the peak frequency are three different numbers when zeta is large."],
    examTip="Write the three frequencies in a row with their formulas.",
    check=[ck("m", "54/9.81"), ck("omega_n", "sqrt(1100/(54/9.81))"), ck("zeta", "77/(2*sqrt(1100*54/9.81))"), ck("X res", "5/(77*sqrt(1100/(54/9.81)))"),
           ck("omega_d", "sqrt(1100/(54/9.81))*sqrt(1-(77/(2*sqrt(1100*54/9.81)))**2)"), ck("omega_p", "sqrt(1100/(54/9.81))*sqrt(1-2*(77/(2*sqrt(1100*54/9.81)))**2)")])

# ---------------------------------------------------------------- 23-2e / 19-2b / base motion vehicle
mv = 490.0; kv = 60 * g * 100; zv = 0.5; Yv = 0.04; lam = 4.0
wnv = sqrt(kv / mv); vc = wnv * lam / (2 * pi); vv = 57 / 3.6; wv = 2 * pi * vv / lam; rv = wv / wnv
Xc = Yv * sqrt(1 + (2 * zv) ** 2) / (2 * zv)
tzv = 2 * zv * rv; Xv = Yv * sqrt(1 + tzv ** 2) / sqrt((1 - rv ** 2) ** 2 + tzv ** 2)
setv(mv=mv, kv=kv, zv=zv, Yv=Yv, lam=lam, wnv=wnv, fnv=wnv / (2 * pi), vc=vc, vckm=vc * 3.6, vv=vv, wv=wv, rv=rv, rv2=rv ** 2, Xc=Xc, Xccm=Xc * 100, tzv=tzv,
     Xv=Xv, Xvcm=Xv * 100, numv=sqrt(1 + tzv ** 2), denv=sqrt((1 - rv ** 2) ** 2 + tzv ** 2), Ycm=4)
def vehicle(rtype, of, note, assump):
    return sol("u2-t2", "numerical", rtype, of, note,
    "The road is a sine wave, so the wheel moves up and down at omega = 2 pi v / wavelength. This is base excitation. Critical speed means omega = omega_n.",
    "A vehicle on a wavy road is a mass on a spring and damper whose base moves. The amplitude of the body is Y times the displacement transmissibility.",
    [S("Step 1: stiffness in SI. WHY: 60 kgf/cm is converted using 1 kgf = 9.81 N and 1 cm = 0.01 m.", r"$$k=60(9.81)(100)=@kv@\ \mathrm{N/m}$$"),
     S("Step 2: natural frequency. WHY: critical speed is when the road frequency equals this.", r"$$\omega_n=\sqrt{\frac{@kv@}{@mv@}}=@wnv@\ \mathrm{rad/s}$$"),
     S("(a) Critical speed. WHY: road frequency omega = 2 pi v/lambda is set equal to omega_n.", r"$$v_c=\frac{\omega_n\lambda}{2\pi}=\frac{(@wnv@)(4)}{2\pi}=@vc@\ \mathrm{m/s}=@vckm@\ \mathrm{km/h}$$"),
     S("(b) Amplitude at critical speed: r = 1. WHY: put r = 1 in the transmissibility formula.", r"$$X=Y\frac{\sqrt{1+(2\zeta)^2}}{2\zeta}=0.04\frac{\sqrt{1+1}}{1}=@Xc@\ \mathrm{m}=@Xccm@\ \mathrm{cm}$$"),
     S("(c) At 57 km/h: speed and road frequency. WHY: 57 km/h = 57/3.6 m/s.", r"$$v=\frac{57}{3.6}=@vv@\ \mathrm{m/s},\quad \omega=\frac{2\pi v}{\lambda}=@wv@\ \mathrm{rad/s},\quad r=\frac{\omega}{\omega_n}=@rv@$$"),
     S("Transmissibility terms. WHY: 2 zeta r appears in both parts.", r"$$2\zeta r=@tzv@,\quad \text{num}=\sqrt{1+(@tzv@)^2}=@numv@,\quad \text{den}=\sqrt{(1-@rv2@)^2+(@tzv@)^2}=@denv@$$"),
     S("Amplitude at 57 km/h.", r"$$X=0.04\,\frac{@numv@}{@denv@}=@Xv@\ \mathrm{m}=@Xvcm@\ \mathrm{cm}$$"),
     S("CHECK: at r = @rv@ (above sqrt 2) the transmissibility is below 1, so the body moves less than the road (X < Y = 4 cm); at critical speed it moves more (@Xccm@ cm > 4 cm).")],
    "(a) v_c = @vc@ m/s = @vckm@ km/h; (b) X = @Xccm@ cm; (c) X = @Xvcm@ cm at 57 km/h.",
    ["k in N/m", "omega_n", "v_c", "X at r = 1", "r at 57 km/h and X"],
    given=[r"$m=@mv@\ \mathrm{kg},\ k=60\ \mathrm{kgf/cm},\ \zeta=@zv@,\ Y=@Ycm@\ \mathrm{cm},\ \lambda=@lam@\ \mathrm{m}$"], find=["(a) critical speed", "(b) amplitude at critical speed", "(c) amplitude at 57 km/h"],
    formulas=[F_WN, FO("Road frequency", r"$$\omega=\frac{2\pi v}{\lambda}$$", "v vehicle speed (m/s); lambda wavelength (m)"), F_TR],
    assumptions=assump, explain=["The wheel sees the road as a base that goes up and down 4 cm at omega = 2 pi v/lambda."],
    examTip="Convert 60 kg/cm to N/m first, and km/h to m/s.",
    check=[ck("k", "60*9.81*100"), ck("omega_n", "sqrt(60*9.81*100/490)"), ck("v_c", "sqrt(60*9.81*100/490)*4/(2*pi)"), ck("X crit", "0.04*sqrt(1+1)/1"),
           ck("r", "(2*pi*(57/3.6)/4)/sqrt(60*9.81*100/490)"),
           ck("X 57", "0.04*sqrt(1+(2*0.5*((2*pi*(57/3.6)/4)/sqrt(60*9.81*100/490)))**2)/sqrt((1-((2*pi*(57/3.6)/4)/sqrt(60*9.81*100/490))**2)**2+(2*0.5*((2*pi*(57/3.6)/4)/sqrt(60*9.81*100/490)))**2)")])
SOL["23-2e"] = vehicle("none", None, "Vehicle on a sine road, first in the 2023 end-sem; repeated in 2019 as 19-2b.", ["The spring constant 60 kg/cm means 60 kgf per cm, so k = 60 x 9.81 x 100 N/m. The mass is 490 kg."])
SOL["19-2b"] = vehicle("exact", "23-2e", "Same data and wording as 23-2e (the 2019 print says line curve, the 2023 print says sine curve).", ["Road profile read as a sine curve (the 2019 print says 'line curve').", "60 kg/cm means 60 kgf/cm so k = 60 x 9.81 x 100 N/m."])

# ---------------------------------------------------------------- 19-2a
KEXP = "(0.005*100*(2*pi*300/60)**2/100)"
ZEXPR = f"sqrt((1-{KEXP}/sqrt(1+{KEXP}**2))/2)"
m = 100.0; F0 = 100.0; Xmax = 0.005; Np = 300.0
wp = 2 * pi * Np / 60; K = F0 / (m * wp ** 2) / Xmax  # (1-2s)/(2 z sqrt(1-s)) = Xmax m wp^2/F0
Kc = Xmax * m * wp ** 2 / F0
s_ = (1 - Kc / sqrt(1 + Kc ** 2)) / 2; zeta = sqrt(s_)
wn = wp / sqrt(1 - 2 * zeta ** 2); kk = m * wn ** 2; cc = 2 * m * wn; c = zeta * cc
setv(m=m, F0=F0, Xmax=Xmax, wp=wp, Kc=Kc, Kc2=Kc ** 2, s_=s_, zeta=zeta, wn=wn, kk=kk, cc=cc, c=c, om=1 - 2 * s_, fm_=F0 / (m * wp ** 2), den=2 * zeta * sqrt(1 - s_), Kk=1 + Kc ** 2, Xchk=F0 / (kk * 2 * zeta * sqrt(1 - zeta ** 2)))
SOL["19-2a"] = sol("u2-t1", "numerical", "concept", "24-2d", "Uses the peak-amplitude results of 24-2d (peak at r = sqrt(1 - 2 zeta^2)) to get k and c from a test.",
    "At the peak the frequency is omega_p = omega_n sqrt(1 - 2 zeta^2) and the amplitude is X_max = F0/(k 2 zeta sqrt(1 - zeta^2)). Two equations, two unknowns (zeta and omega_n), then k and c.",
    "A single test (peak amplitude and where it occurs) fixes the stiffness and damping of the foundation.",
    [S("Step 1: peak frequency in rad/s. WHY: the peak was observed at 300 rpm.", r"$$\omega_p=\frac{2\pi(300)}{60}=@wp@\ \mathrm{rad/s}$$"),
     S("Step 2: relations at the peak (from the 24-2d derivation). WHY: they link the two unknowns to the test data.", r"$$\omega_p=\omega_n\sqrt{1-2\zeta^2},\qquad X_{max}=\frac{F_0}{k\,2\zeta\sqrt{1-\zeta^2}},\quad k=m\omega_n^2$$"),
     S("Step 3: eliminate omega_n. WHY: substituting omega_n^2 = omega_p^2/(1 - 2 zeta^2) leaves zeta only.", r"$$\frac{1-2\zeta^2}{2\zeta\sqrt{1-\zeta^2}}=\frac{X_{max}\,m\,\omega_p^2}{F_0}=@Kc@$$"),
     S("Square and write s = zeta^2. WHY: removes the root and gives a quadratic in s.", r"$$s^2-s+\frac{1}{4(1+K^2)}=0,\quad K=@Kc@,\quad s=\frac{1-K/\sqrt{1+K^2}}{2}=@s_@$$"),
     S("Damping ratio (smaller root, since zeta < 0.707).", r"$$\zeta=\sqrt{@s_@}=@zeta@$$"),
     S("Step 4: natural frequency, stiffness and damping constant.", r"$$\omega_n=\frac{\omega_p}{\sqrt{1-2\zeta^2}}=\frac{@wp@}{\sqrt{@om@}}=@wn@\ \mathrm{rad/s},\quad k=m\omega_n^2=@kk@\ \mathrm{N/m}$$"),
     S("Critical damping and c. WHY: c = zeta c_c.", r"$$c_c=2m\omega_n=2(100)(@wn@)=@cc@\ \mathrm{N\,s/m},\qquad c=\zeta c_c=@c@\ \mathrm{N\,s/m}$$"),
     S("CHECK: X_max = F0/(k 2 zeta sqrt(1 - zeta^2)) = 100/((@kk@)(@den@)) = @Xchk@ m = 5 mm, and omega_n sqrt(1 - 2 zeta^2) = @wp@ rad/s. Both match the test data.")],
    "zeta = @zeta@; k = @kk@ N/m; c = @c@ N s/m; critical damping coefficient c_c = @cc@ N s/m.",
    ["peak relations", "equation for zeta", "omega_n, k", "c and c_c", "back-check"],
    given=[r"$m=@m@\ \mathrm{kg},\ F_0=@F0@\ \mathrm{N},\ X_{max}=5\ \mathrm{mm}\ \text{at}\ N=300\ \mathrm{rpm}$"], find=["Equivalent stiffness k", "Damping constant c", "Critical damping c_c"],
    formulas=[FO("Peak frequency and amplitude", r"$$\omega_p=\omega_n\sqrt{1-2\zeta^2},\quad X_{max}=\frac{F_0}{2k\zeta\sqrt{1-\zeta^2}}$$", "omega_p exciting frequency at the peak (rad/s); F_0 (N); k (N/m)"), F_CC, F_WN],
    assumptions=["The print is overwritten; it is read as: the peak occurs at the frequency ratio r = sqrt(1 - 2 zeta^2) (standard result). The '2 zeta' in front of the root is taken as a stray mark."],
    explain=["The peak position tells how much the frequency is pulled down by damping; the peak height tells how big the stiffness times damping product is."],
    examTip="Write the two peak formulas at the top, then say 'two equations, two unknowns'.",
    check=[ck("omega_p", "2*pi*300/60"), ck("K", "0.005*100*(2*pi*300/60)**2/100"),
           ck("zeta", ZEXPR), ck("k", f"100*((2*pi*300/60)/sqrt(1-2*({ZEXPR})**2))**2"),
           ck("Xmax back-check", f"100/(100*((2*pi*300/60)/sqrt(1-2*({ZEXPR})**2))**2*2*({ZEXPR})*sqrt(1-({ZEXPR})**2))", 1e-5),
           ck("c", f"({ZEXPR})*2*100*(2*pi*300/60)/sqrt(1-2*({ZEXPR})**2)")])
# ---------------------------------------------------------------- 19-2c
SOL["19-2c"] = sol("u2-t3", "theory", "none", None, "Derivation of damped whirl amplitude, asked once (2019 end-sem).",
    "Derive the whirl amplitude (and phase) of a disc at the centre of a massless shaft with damping.",
    "Treat the shaft as a spring of stiffness k and apply Newton's second law to the centre of gravity of the disc in two directions, using the complex variable.",
    [S("Model: massless shaft with disc (mass m) at the centre, simply supported, damping c acts on the disc centre. O = bearing axis, S = shaft centre of the disc, G = centre of gravity, e = SG, y = OS (whirl radius). Shaft runs at omega. WHY: the unbalance e causes the rotating force."),
     S("Coordinates of S are (x, y). G is at e from S, so G = (x + e cos omega t, y + e sin omega t). WHY: the disc spins at omega."),
     S("Equation of motion in x and y. WHY: elastic force k acts on S and the damping force c acts on S velocity, while inertia acts on G.", r"$$m\ddot x+c\dot x+kx=me\omega^2\cos\omega t,\qquad m\ddot y+c\dot y+ky=me\omega^2\sin\omega t$$"),
     S("Combine into one complex variable r_c = x + i y. WHY: both equations become one.", r"$$m\ddot r_c+c\dot r_c+kr_c=me\omega^2e^{i\omega t}$$"),
     S("Steady-state solution r_c = R e^{i(omega t - phi)}. Substitute. WHY: the particular solution has the same frequency as the force.", r"$$R\,(k-m\omega^2+ic\omega)=me\omega^2e^{i\phi}$$"),
     S("Take the modulus and write r = omega/omega_n, c/m = 2 zeta omega_n. WHY: dividing by k makes it dimensionless.", r"$$R=\frac{me\omega^2}{\sqrt{(k-m\omega^2)^2+(c\omega)^2}}=\frac{e\,r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$"),
     S("Phase angle between the line OS and the line SG.", r"$$\tan\phi=\frac{c\omega}{k-m\omega^2}=\frac{2\zeta r}{1-r^2}$$"),
     S("Results: at r = 1 (critical speed) R = e/(2 zeta), finite only because of damping. For r much greater than 1, R tends to e (self-centring). For r much less than 1, R tends to 0."),
     S("CHECK: with zeta = 0 the formula reduces to R/e = r^2/(1 - r^2), the undamped result; R/e at r = 1 is 1/(2 zeta).")],
    "R = e r^2 / sqrt((1 - r^2)^2 + (2 zeta r)^2), tan phi = 2 zeta r/(1 - r^2), with r = omega/omega_n and zeta = c/(2 sqrt(km)).",
    ["figure with O, S, G", "equations of motion x and y", "complex form", "amplitude formula", "phase formula", "limits r = 1 and r large"],
    explain=["Same maths as forced vibration with the unbalance force m e omega^2.", "Damping only matters near the critical speed."],
    examTip="Draw the O, S, G figure first and state e, y and phi.",
    figureHint="Disc cross-section: O (bearing axis), S (shaft centre) at distance y from O, G at distance e from S, with the angle phi between OS and SG; plus R/e against r for several zeta.")

# ---------------------------------------------------------------- 18-2a
Wm = 3000.0; dst = 0.075; Yb = 0.0025; Xb = 0.01
mm = Wm / g; kk = Wm / dst; wn = sqrt(g / dst); zt = sqrt(1 / (4 * ((Xb / Yb) ** 2 - 1)))
cc = 2 * sqrt(kk * mm); cdamp = zt * cc; FTb = kk * Xb * sqrt(1 + 4 * zt ** 2); Zb = Yb / (2 * zt)
setv(Wm=Wm, dst=dst, Yb=Yb, Xb=Xb, mm=mm, kk=kk, wn=wn, zt=zt, zt2=zt ** 2, cc=cc, cdamp=cdamp, FTb=FTb, Zb=Zb, Zbcm=Zb * 100, sq=sqrt(1 + 4 * zt ** 2), Xcm=Xb * 100, Ycm=Yb * 100, XY=Xb / Yb)
SOL["18-2a"] = sol("u2-t2", "numerical", "none", None, "Base excitation at resonance, asked once in the 2018 end-sem.",
    "The machine vibrates because its base moves. At omega = omega_n the ratio X/Y gives zeta. Then c, the force on the base and the relative amplitude follow.",
    "For base motion the amplitude ratio at r = 1 is X/Y = sqrt(1 + 4 zeta^2)/(2 zeta). Knowing X/Y = 4 gives zeta.",
    [S("Step 1: mass, stiffness, natural frequency. WHY: k = W/delta_st and omega_n = sqrt(g/delta_st).", r"$$m=\frac{3000}{9.81}=@mm@\ \mathrm{kg},\quad k=\frac{3000}{0.075}=@kk@\ \mathrm{N/m},\quad \omega_n=\sqrt{\frac{9.81}{0.075}}=@wn@\ \mathrm{rad/s}$$"),
     S("Step 2: base excited at omega = omega_n, so r = 1. WHY: given in the question. The transmissibility at r = 1 is below.", r"$$\frac{X}{Y}=\frac{\sqrt{1+4\zeta^2}}{2\zeta}=\frac{@Xcm@}{@Ycm@}=@XY@$$"),
     S("Step 3: solve for zeta. WHY: squaring gives a simple equation.", r"$$1+4\zeta^2=64\zeta^2\ \Rightarrow\ \zeta^2=\frac{1}{60}=@zt2@,\quad \zeta=@zt@$$"),
     S("(i) Damping constant. WHY: c = zeta c_c with c_c = 2 sqrt(km).", r"$$c_c=2\sqrt{km}=@cc@\ \mathrm{N\,s/m},\qquad c=\zeta c_c=@cdamp@\ \mathrm{N\,s/m}$$"),
     S("(ii) Dynamic force amplitude on the base. WHY: spring force and damper force are 90 degrees apart; at omega = omega_n the damper force is c omega_n X = 2 zeta k X.", r"$$F_T=kX\sqrt{1+4\zeta^2}=(@kk@)(@Xb@)(@sq@)=@FTb@\ \mathrm{N}$$"),
     S("(iii) Relative amplitude. WHY: relative motion z = x - y has the amplitude Y r^2 / sqrt(...) which at r = 1 is Y/(2 zeta).", r"$$Z=\frac{Y}{2\zeta}=\frac{@Yb@}{2(@zt@)}=@Zb@\ \mathrm{m}=@Zbcm@\ \mathrm{cm}$$"),
     S("CHECK: at resonance Z = @Zbcm@ cm and X = 1 cm are of the same size, and X/Y = sqrt(1 + 4 zeta^2)/(2 zeta) with zeta = @zt@ gives back @XY@. The damping ratio is below 1, so the system is under-damped.")],
    "(i) c = @cdamp@ N s/m (zeta = @zt@); (ii) F_T = @FTb@ N; (iii) Z = @Zbcm@ cm.",
    ["m, k, omega_n", "X/Y at r = 1 and zeta", "c", "F_T", "Z"],
    given=[r"$W=@Wm@\ \mathrm{N},\ \delta_{st}=7.5\ \mathrm{cm},\ X=1\ \mathrm{cm},\ Y=0.25\ \mathrm{cm}\ \text{at}\ \omega=\omega_n$"], find=["(i) c", "(ii) force amplitude on the base", "(iii) relative amplitude"],
    formulas=[FO("Base excitation at r = 1", r"$$\frac{X}{Y}=\frac{\sqrt{1+4\zeta^2}}{2\zeta},\quad \frac{Z}{Y}=\frac{1}{2\zeta},\quad F_T=kX\sqrt{1+4\zeta^2}$$", "X absolute amplitude of the machine; Y amplitude of the base; Z relative amplitude (all m); F_T force on base (N)"), F_CC],
    assumptions=["Weight 3000 N gives m = 3000/9.81 kg."],
    explain=["The foundation amplifies the base motion four times at resonance, and only the damper limits it."],
    examTip="Compute zeta first; everything else follows.",
    check=[ck("zeta", "sqrt(1/(4*((0.01/0.0025)**2-1)))"), ck("k", "3000/0.075"), ck("c", "sqrt(1/(4*((0.01/0.0025)**2-1)))*2*sqrt(3000/0.075*3000/9.81)"),
           ck("F_T", "3000/0.075*0.01*sqrt(1+4/(4*((0.01/0.0025)**2-1)))"), ck("Z", "0.0025/(2*sqrt(1/(4*((0.01/0.0025)**2-1))))"),
           ck("X/Y", "sqrt(1+4/60)/(2*sqrt(1/60))")])

# ---------------------------------------------------------------- 18-2c
kt1 = 3000.0; kt2 = 4000.0; J0 = 0.05; M0 = 200.0; wq = 300.0; ct = 2.5
ke = kt1 + kt2; wnt = sqrt(ke / J0); dd_ = ke - J0 * wq ** 2; cw = ct * wq; Th = M0 / sqrt(dd_ ** 2 + cw ** 2); ph = degrees(atan(cw / dd_))
setv(kt1=kt1, kt2=kt2, J0=J0, M0=M0, wq=wq, ct=ct, ke=ke, wnt=wnt, dd=dd_, cw=cw, Th=Th, Thdeg=degrees(Th), ph=ph, Jw2=J0 * wq ** 2, rt=wq / wnt, root=sqrt(dd_ ** 2 + cw ** 2))
SOL["18-2c"] = sol("u2-t1", "numerical", "none", None, "Forced torsional vibration of a rotor, asked once (2018).",
    "Both shaft segments are fixed at the far ends and join at the rotor, so they act as springs in parallel. Then solve J theta'' + c theta' + k theta = M0 cos(omega t).",
    "Torsional vibration follows the same equations as linear vibration: mass becomes J0, spring becomes k_t, damping becomes c_t, force becomes torque.",
    [S("Step 1: equivalent torsional stiffness. WHY: the rotor twists both segments by the same angle, so the stiffnesses add (parallel).", r"$$k_t=k_{t1}+k_{t2}=3000+4000=@ke@\ \mathrm{N\,m/rad}$$"),
     S("Step 2: equation of motion. WHY: Newton's law for rotation, inertia + damping + elastic torque = applied torque.", r"$$J_0\ddot\theta+c_t\dot\theta+k_t\theta=M_0\cos\omega t$$"),
     S("Step 3: steady-state solution theta = Theta cos(omega t - phi). WHY: after the transient dies the response has the frequency of the torque.", r"$$\Theta=\frac{M_0}{\sqrt{(k_t-J_0\omega^2)^2+(c_t\omega)^2}},\qquad \phi=\tan^{-1}\frac{c_t\omega}{k_t-J_0\omega^2}$$"),
     S("Step 4: the terms. WHY: need each separately.", r"$$J_0\omega^2=(0.05)(300)^2=@Jw2@,\quad k_t-J_0\omega^2=@dd@,\quad c_t\omega=(2.5)(300)=@cw@$$"),
     S("Step 5: amplitude.", r"$$\Theta=\frac{200}{\sqrt{(@dd@)^2+(@cw@)^2}}=\frac{200}{@root@}=@Th@\ \mathrm{rad}=@Thdeg@^\circ$$"),
     S("Step 6: phase.", r"$$\phi=\tan^{-1}\frac{@cw@}{@dd@}=@ph@^\circ$$"),
     S("Step 7: the response.", r"$$\theta(t)=@Th@\cos(300t-@ph@^\circ)\ \mathrm{rad}$$"),
     S("CHECK: omega_n = sqrt(k_t/J0) = @wnt@ rad/s, so r = @rt@ (below resonance) and phi is between 0 and 90 degrees, as found; the units N m/rad and kg m^2 give rad/s.")],
    "theta(t) = @Th@ cos(300 t - @ph@ degrees) rad: amplitude @Th@ rad, lagging the torque by @ph@ degrees.",
    ["k_t = k_t1 + k_t2", "equation of motion", "amplitude formula", "numbers", "phase", "final theta(t)"],
    given=[r"$k_{t1}=@kt1@,\ k_{t2}=@kt2@\ \mathrm{N\,m/rad},\ M_0=@M0@\ \mathrm{N\,m},\ \omega=@wq@\ \mathrm{rad/s},\ J_0=@J0@\ \mathrm{kg\,m^2},\ c_t=@ct@\ \mathrm{N\,m\,s/rad}$"], find=["Steady-state angular response of the rotor"],
    formulas=[FO("Torsional forced response", r"$$\Theta=\frac{M_0}{\sqrt{(k_t-J_0\omega^2)^2+(c_t\omega)^2}}$$", "Theta angular amplitude (rad); M_0 torque amplitude (N m); J_0 mass moment of inertia (kg m^2); c_t torsional damping (N m s/rad)")],
    assumptions=["Both shaft segments are fixed at their outer ends (as in the figure) so they act in parallel on the rotor.", "c_t = 2.5 is taken as N m s/rad (the print shows N-m/rad)."],
    explain=["It is exactly a spring-mass-damper with angles instead of lengths."],
    examTip="Say 'parallel' for the two shaft segments and give the units of every symbol.",
    check=[ck("k_t", "3000+4000"), ck("kt - J w2", "7000-0.05*300**2"), ck("Theta", "200/sqrt((7000-0.05*300**2)**2+(2.5*300)**2)"), ck("phi", "degrees(atan(2.5*300/(7000-0.05*300**2)))")])

# ---------------------------------------------------------------- 18-3a
dstp = 0.1; Yt = 0.08; lamt = 14.0; vt = 60 / 3.6
wnt2 = sqrt(g / dstp); vcr = wnt2 * lamt / (2 * pi); wt = 2 * pi * vt / lamt; rt = wt / wnt2; Xt = Yt / abs(1 - rt ** 2)
dmm_ = 0.0001; wn_mm = sqrt(g / dmm_); vcr_mm = wn_mm * lamt / (2 * pi); rt_mm = wt / wn_mm; Xt_mm = Yt / abs(1 - rt_mm ** 2)
setv(dstp=dstp, Yt=Yt, lamt=lamt, vt=vt, wnt2=wnt2, vcr=vcr, vckm=vcr * 3.6, wt=wt, rt=rt, rt2=rt ** 2, Xt=Xt, Xtcm=Xt * 100, om=1 - rt ** 2, wn_mm=wn_mm, vcr_mm=vcr_mm, vckm_mm=vcr_mm * 3.6, Xt_mm=Xt_mm, Xtmm_mm=Xt_mm * 1e3)
SOL["18-3a"] = sol("u2-t2", "numerical", "concept", "23-2e", "Same road-excitation idea as 23-2e, undamped.",
    "The trailer is a mass on springs whose static deflection gives omega_n = sqrt(g/delta_st). The road frequency is 2 pi v/lambda. No damping is given.",
    "At critical speed the road frequency equals omega_n. Below or above it, the undamped amplitude is X = Y/|1 - r^2|.",
    [S("Step 1: natural frequency from the static deflection. WHY: delta_st = mg/k, so omega_n = sqrt(k/m) = sqrt(g/delta_st).", r"$$\omega_n=\sqrt{\frac{g}{\delta_{st}}}=\sqrt{\frac{9.81}{0.1}}=@wnt2@\ \mathrm{rad/s}$$"),
     S("Step 2: critical speed. WHY: road frequency 2 pi v / lambda equals omega_n.", r"$$v_c=\frac{\omega_n\lambda}{2\pi}=\frac{(@wnt2@)(14)}{2\pi}=@vcr@\ \mathrm{m/s}=@vckm@\ \mathrm{km/h}$$"),
     S("Step 3: at 60 km/h. WHY: convert to m/s and then to road frequency.", r"$$v=\frac{60}{3.6}=@vt@\ \mathrm{m/s},\quad \omega=\frac{2\pi v}{\lambda}=@wt@\ \mathrm{rad/s},\quad r=\frac{@wt@}{@wnt2@}=@rt@$$"),
     S("Step 4: amplitude. WHY: with no damping the transmissibility is 1/|1 - r^2|.", r"$$X=\frac{Y}{|1-r^2|}=\frac{0.08}{|1-@rt2@|}=@Xt@\ \mathrm{m}=@Xtcm@\ \mathrm{cm}$$"),
     S("CHECK: r = @rt@ is below 1, so X > Y = 8 cm and the motion is in phase with the road. At r = 1 the answer would be infinite, consistent with an undamped system.")],
    "Critical speed = @vcr@ m/s = @vckm@ km/h; amplitude at 60 km/h = @Xtcm@ cm.",
    ["omega_n from static deflection", "critical speed", "r at 60 km/h", "X = Y/|1 - r^2|"],
    given=[r"$\delta_{st}=@dstp@\ \mathrm{m},\ Y=@Yt@\ \mathrm{m},\ \lambda=@lamt@\ \mathrm{m},\ v=60\ \mathrm{km/h}$"], find=["Critical speed", "Amplitude at 60 km/h"],
    formulas=[FO("Natural frequency from static deflection", r"$$\omega_n=\sqrt{\frac{g}{\delta_{st}}}$$", "delta_st static deflection (m); g = 9.81 m/s^2"), FO("Road frequency", r"$$\omega=\frac{2\pi v}{\lambda}$$", "v (m/s); lambda (m)"), FO("Undamped base-motion amplitude", r"$$X=\frac{Y}{|1-r^2|}$$", "Y road amplitude (m)")],
    assumptions=["The print says 0.1 mm; a trailer spring cannot be that stiff, so the standard textbook value 0.1 m is used (the printed 0.1 mm would give omega_n = @wn_mm@ rad/s, critical speed @vckm_mm@ km/h and X = @Xtmm_mm@ mm at 60 km/h).", "No damping is given, so the system is undamped."],
    explain=["A soft trailer (large static deflection) has a low natural frequency, so a slow speed is already critical."], examTip="State the assumption of 0.1 m in one line, and the undamped assumption.",
    check=[ck("omega_n", "sqrt(9.81/0.1)"), ck("v_c", "sqrt(9.81/0.1)*14/(2*pi)"), ck("r", "(2*pi*(60/3.6)/14)/sqrt(9.81/0.1)"), ck("X", "0.08/abs(1-((2*pi*(60/3.6)/14)/sqrt(9.81/0.1))**2)")])

# ---------------------------------------------------------------- 18-3c
md = 4.0; Ls = 0.5; ds = 0.01; ed = 0.002; cd = 50.0; Nd = 250.0; Es = 196e9
Is = pi * ds ** 4 / 64; ks = 48 * Es * Is / Ls ** 3; wnd = sqrt(ks / md); wd_ = 2 * pi * Nd / 60; rd = wd_ / wnd; zd = cd / (2 * sqrt(ks * md))
tzd = 2 * zd * rd; yd = ed * rd ** 2 / sqrt((1 - rd ** 2) ** 2 + tzd ** 2)
Fy = ks * yd; Mb = Fy * Ls / 4; sig = Mb * (ds / 2) / Is; Pw = cd * wd_ ** 2 * yd ** 2
setv(md=md, Ls=Ls, ds=ds, ed=ed, cd=cd, Nd=Nd, Es=Es, Is=Is, ks=ks, wnd=wnd, wd_=wd_, rd=rd, rd2=rd ** 2, zd=zd, tzd=tzd, yd=yd, ydmm=yd * 1e3, Fy=Fy, Mb=Mb, sig=sig, sigMPa=sig / 1e6, Pw=Pw,
     om=1 - rd ** 2, dend=sqrt((1 - rd ** 2) ** 2 + tzd ** 2), cw2=cd * wd_)
SOL["18-3c"] = sol("u2-t3", "numerical", "concept", "19-2c", "Numerical use of the damped whirl amplitude derived in 19-2c.",
    "Find the shaft stiffness, omega_n, r and zeta, then the whirl amplitude y = e r^2/sqrt((1 - r^2)^2 + (2 zeta r)^2). Bending stress comes from the load k y at the centre and the power from the damping work per second.",
    "The deflected shaft acts like a beam with a central load k y. The driving motor must supply the energy removed by the damper in each turn.",
    [S("Step 1: shaft stiffness. WHY: simply supported shaft with a central disc, k = 48EI/L^3.", r"$$I=\frac{\pi d^4}{64}=@Is@\ \mathrm{m^4},\quad k=\frac{48(196\times10^9)(@Is@)}{(0.5)^3}=@ks@\ \mathrm{N/m}$$"),
     S("Step 2: omega_n, shaft speed, r and zeta. WHY: the whirl formula needs r and zeta.", r"$$\omega_n=\sqrt{\frac{@ks@}{4}}=@wnd@\ \mathrm{rad/s},\quad \omega=\frac{2\pi(250)}{60}=@wd_@\ \mathrm{rad/s},\quad r=@rd@,\quad \zeta=\frac{50}{2\sqrt{(@ks@)(4)}}=@zd@$$"),
     S("Step 3: whirl amplitude. WHY: from the 19-2c derivation.", r"$$y=\frac{e\,r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}=\frac{0.002(@rd2@)}{@dend@}=@yd@\ \mathrm{m}=@ydmm@\ \mathrm{mm}$$"),
     S("Step 4: force on the shaft at the disc. WHY: the spring (shaft) force at deflection y.", r"$$F=ky=(@ks@)(@yd@)=@Fy@\ \mathrm{N}$$"),
     S("Step 5: maximum bending moment and stress. WHY: for a simply supported beam with a central load, M_max = F L/4 at the disc; sigma = M (d/2)/I.", r"$$M=\frac{FL}{4}=@Mb@\ \mathrm{N\,m},\quad \sigma=\frac{M(d/2)}{I}=\frac{(@Mb@)(0.005)}{@Is@}=@sigMPa@\ \mathrm{MPa}$$"),
     S("Step 6: power. WHY: damping force c omega y acts along the whirl velocity omega y, so power lost = c (omega y)^2 and the motor must supply it.", r"$$P=c\,\omega^2y^2=(50)(@wd_@)^2(@yd@)^2=@Pw@\ \mathrm{W}$$"),
     S("CHECK: r = @rd@ is well below 1, so the whirl y = @ydmm@ mm is much smaller than e = 2 mm. The stress @sigMPa@ MPa is far below the yield of steel, and the power is tiny because the damping is light and the shaft is far below the critical speed.")],
    "Whirl amplitude y = @ydmm@ mm; maximum bending stress = @sigMPa@ MPa; power = @Pw@ W.",
    ["k = 48EI/L^3", "omega_n, r, zeta", "whirl y", "stress from M = FL/4", "power = c omega^2 y^2"],
    given=[r"$m=4\ \mathrm{kg},\ L=0.5\ \mathrm{m},\ d=10\ \mathrm{mm},\ e=2\ \mathrm{mm},\ c=50\ \mathrm{N\,s/m},\ N=250\ \mathrm{rpm},\ E=196\ \mathrm{GPa}$"], find=["Maximum bending stress", "Power to drive the shaft"],
    formulas=[FO("Damped whirl", r"$$y=\frac{er^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$$", "e eccentricity (m); r = omega/omega_n; zeta = c/(2 sqrt(km))"), FO("Beam bending stress", r"$$M=\frac{FL}{4},\quad \sigma=\frac{M\,(d/2)}{I}$$", "F = k y load at the centre (N); L span (m); I second moment of area (m^4)"), FO("Power", r"$$P=c\,\omega^2y^2$$", "c damping (N s/m); omega shaft speed (rad/s); y whirl radius (m)")],
    assumptions=["The shaft mass is neglected and the static sag due to the disc weight is ignored: the stress is due to the whirl alone.", "Power is the energy dissipated by the damper per second."],
    explain=["The shaft runs slowly (r about 0.27), so the whirl is only a little more than the unbalance would give by itself."],
    examTip="Show the formula for M_max = F L/4 for a simple support with a central load.",
    check=[ck("k", "48*196000000000*(pi*0.01**4/64)/0.5**3"), ck("omega_n", "sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3/4)"), ck("r", "(2*pi*250/60)/sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3/4)"),
           ck("zeta", "50/(2*sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3*4))"),
           ck("y", "0.002*((2*pi*250/60)/sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3/4))**2/sqrt((1-((2*pi*250/60)/sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3/4))**2)**2+(2*(50/(2*sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3*4)))*((2*pi*250/60)/sqrt(48*196000000000*(pi*0.01**4/64)/0.5**3/4)))**2)", 1e-5)])
# stress and power checks from computed y value (typed numbers are the computed ones)
SOL["18-3c"]["check"].append({"name": "stress", "py": f"({ks!r}*{yd!r}*0.5/4)*0.005/{Is!r}/1000000", "expect": sig / 1e6, "tol": abs(sig / 1e6) * 2e-3})
SOL["18-3c"]["check"].append({"name": "power", "py": f"50*(2*pi*250/60)**2*{yd!r}**2", "expect": Pw, "tol": abs(Pw) * 2e-3})

# ---------------------------------------------------------------- 18-5a
Wp = 17.2; kp = 175 * 100; wb = 10.0; Zr = 0.00127
mp = Wp / g; wnp = sqrt(kp / mp); rp_ = wb / wnp; Yp = Zr * (1 - rp_ ** 2) / rp_ ** 2; accp = wb ** 2 * Yp; accA = Zr * wnp ** 2
setv(Wp=Wp, kp=kp, wb=wb, Zr=Zr, Zrmm=Zr * 1e3, mp=mp, wnp=wnp, rp_=rp_, rp2=rp_ ** 2, om=1 - rp_ ** 2, Yp=Yp, Ypmm=Yp * 1e3, accp=accp, accA=accA)
SOL["18-5a"] = sol("u2-t4", "numerical", "none", None, "Seismic pick-up used as an accelerometer, asked once (2018, marks not printed).",
    "Find omega_n and r. Then use Z/Y = r^2/(1 - r^2) (undamped) to get the amplitude Y of the train, and acceleration = omega^2 Y.",
    "The pick-up reads the relative motion Z between mass and case. Because r is small, it behaves as an accelerometer.",
    [S("Step 1: mass and stiffness in SI. WHY: 175 N/cm = 17500 N/m.", r"$$m=\frac{17.2}{9.81}=@mp@\ \mathrm{kg},\quad k=175\times100=@kp@\ \mathrm{N/m}$$"),
     S("Step 2: natural frequency and frequency ratio. WHY: r decides the instrument behaviour.", r"$$\omega_n=\sqrt{\frac{@kp@}{@mp@}}=@wnp@\ \mathrm{rad/s},\qquad r=\frac{10}{@wnp@}=@rp_@$$"),
     S("Step 3: undamped seismic response. WHY: from m z'' + k z = m omega^2 Y sin omega t.", r"$$Z=\frac{Y\,r^2}{1-r^2}\ \Rightarrow\ Y=\frac{Z(1-r^2)}{r^2}$$"),
     S("Step 4: amplitude of the train.", r"$$Y=\frac{(@Zr@)(@om@)}{@rp2@}=@Yp@\ \mathrm{m}=@Ypmm@\ \mathrm{mm}$$"),
     S("Step 5: maximum acceleration. WHY: for harmonic motion a_max = omega^2 Y.", r"$$a_{max}=\omega^2Y=(10)^2(@Yp@)=@accp@\ \mathrm{m/s^2}$$"),
     S("CHECK: the quick accelerometer formula a = omega_n^2 Z = (@wnp@)^2 (@Zr@) = @accA@ m/s^2 agrees with @accp@ m/s^2 to 1 percent, because r is small.")],
    "Maximum acceleration = @accp@ m/s^2 (about @accA@ m/s^2 by a = omega_n^2 Z); amplitude of the train = @Ypmm@ mm.",
    ["m, k, omega_n, r", "Z/Y formula", "Y", "a = omega^2 Y", "approximate a = omega_n^2 Z as a check"],
    given=[r"$W=@Wp@\ \mathrm{N},\ k=175\ \mathrm{N/cm},\ \omega=10\ \mathrm{rad/s},\ Z=@Zrmm@\ \mathrm{mm}$"], find=["Maximum acceleration", "Amplitude of the train"],
    formulas=[FO("Seismic response, undamped", r"$$\frac{Z}{Y}=\frac{r^2}{|1-r^2|}$$", "Z relative amplitude (m); Y base amplitude (m); r = omega/omega_n"), F_WN],
    assumptions=["No damping is given, so zeta = 0. The 17.2 N is a weight, so the mass is 17.2/9.81 kg."],
    explain=["The instrument reading Z is nearly equal to the train acceleration divided by omega_n^2."], examTip="Convert N/cm to N/m.",
    check=[ck("omega_n", "sqrt(17500/(17.2/9.81))"), ck("r", "10/sqrt(17500/(17.2/9.81))"), ck("Y", "0.00127*(1-(10/sqrt(17500/(17.2/9.81)))**2)/(10/sqrt(17500/(17.2/9.81)))**2"),
           ck("a", "100*0.00127*(1-(10/sqrt(17500/(17.2/9.81)))**2)/(10/sqrt(17500/(17.2/9.81)))**2")])

# ---------------------------------------------------------------- m26b-1a
SOL["m26b-1a"] = sol("u2-t4", "theory", "concept", "23-2c", "Seismic instrument concept with sketch and response equation.",
    "Explain how a seismic instrument works with a sketch, and write the response for a body moving as y = Y sin(omega t).",
    "A seismic instrument measures the motion of a body from the relative motion between a mass held on a soft spring and the case fixed to the body.",
    [S("Sketch: case attached to the vibrating body, seismic mass m on spring k and damper c, relative displacement z = x - y read by a pickup. WHY: the mass tries to stay at rest in space while the case moves with the body."),
     S("Body motion (single harmonic component).", r"$$y=Y\sin\omega t$$"),
     S("Equation of motion of the mass in terms of the relative motion z. WHY: the base motion appears as an inertia force.", r"$$m\ddot z+c\dot z+kz=m\omega^2Y\sin\omega t$$"),
     S("Response (steady state). WHY: from the forced vibration solution.", r"$$z=Z\sin(\omega t-\phi),\quad Z=\frac{Y\,r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}},\quad \tan\phi=\frac{2\zeta r}{1-r^2}$$"),
     S("Vibrometer (displacement meter): r much greater than 1 (low omega_n, soft spring and large mass). Then Z tends to Y."),
     S("Accelerometer: r much less than 1 (high omega_n). Then Z is about omega^2 Y/omega_n^2 = acceleration/omega_n^2."),
     S("Velocity pick-up: electrodynamic, used above omega_n with a coil that gives voltage proportional to the relative velocity."),
     S("CHECK: for r tending to infinity Z/Y tends to 1, and for r tending to 0 Z/Y tends to r^2, which is zero.")],
    "z = Z sin(omega t - phi) with Z = Y r^2/sqrt((1 - r^2)^2 + (2 zeta r)^2); vibrometer r >> 1 (Z = Y), accelerometer r << 1 (Z = a/omega_n^2).",
    ["neat sketch with case, mass, spring, damper", "equation of motion for z", "Z and phi formulas", "vibrometer and accelerometer ranges"],
    explain=["One instrument, two uses: soft spring for displacement, stiff spring for acceleration."], examTip="Draw the sketch first and label y, x, z.",
    figureHint="Seismic instrument: case moving with body (y), mass m inside on spring k and damper c, absolute motion x, relative z = x - y, pickup output; plus Z/Y against r.")

# ---------------------------------------------------------------- m26b-1b
mb = 0.5; kb = 10000.0; Yb2 = 0.004; Xb2 = 0.012
wnb = sqrt(kb / mb); ratio = Xb2 / Yb2; rA2 = 1 + 1 / ratio; rB2 = 1 - 1 / ratio
rA = sqrt(rA2); rB = sqrt(rB2); wA = rA * wnb; wB = rB * wnb
# alternative interpretation: 12 mm relative
rC2 = ratio / (ratio - 1); rD2 = ratio / (ratio + 1)
setv(mb=mb, kb=kb, Yb2=Yb2, Xb2=Xb2, wnb=wnb, fnb=wnb / (2 * pi), ratio=ratio, rA2=rA2, rB2=rB2, rA=rA, rB=rB, wA=wA, wB=wB, fA=wA / (2 * pi), fB=wB / (2 * pi),
     wC=sqrt(rC2) * wnb, wD=sqrt(rD2) * wnb, rC2=rC2, rD2=rD2)
SOL["m26b-1b"] = sol("u2-t4", "numerical", "concept", "18-5a", "Seismic pick-up with an unknown frequency. Same family as 18-5a.",
    "Treat the 12 mm as the total (absolute) motion of the mass. For an undamped pick-up the ratio X/Y = 1/|1 - r^2| = 3 gives r, hence omega = r omega_n.",
    "A soft undamped spring-mass transfers the base motion to the mass as X/Y = 1/|1 - r^2|, so measuring X and Y tells r.",
    [S("Step 1: natural frequency. WHY: needed to turn r into a frequency.", r"$$\omega_n=\sqrt{\frac{k}{m}}=\sqrt{\frac{@kb@}{@mb@}}=@wnb@\ \mathrm{rad/s}$$"),
     S("Step 2: amplitude ratio. WHY: absolute motion of the mass over base motion, for no damping.", r"$$\frac{X}{Y}=\frac{1}{|1-r^2|}=\frac{12}{4}=@ratio@$$"),
     S("Step 3: two possible solutions for r. WHY: the modulus gives either 1 - r^2 = +1/3 or 1 - r^2 = -1/3.", r"$$r^2=1+\frac13=@rA2@\ \ \text{(above resonance)},\qquad r^2=1-\frac13=@rB2@\ \ \text{(below resonance)}$$"),
     S("Step 4: frequencies.", r"$$\omega=r\,\omega_n=@wA@\ \mathrm{rad/s}\ (@fA@\ \mathrm{Hz}),\qquad \omega=@wB@\ \mathrm{rad/s}\ (@fB@\ \mathrm{Hz})$$"),
     S("Step 5: which one. WHY: a pick-up is normally used above omega_n, r > 1, so the main answer is the first one. The second is the other possible value if the structure vibrates below resonance."),
     S("CHECK: at r^2 = @rA2@, 1/|1 - r^2| = 3 and at r^2 = @rB2@ also 3, so both give X/Y = 3.")],
    "Frequency of the structure = @wA@ rad/s (@fA@ Hz) [r > 1]; the other possible value is @wB@ rad/s (@fB@ Hz) [r < 1].",
    ["omega_n", "X/Y = 1/|1 - r^2|", "r from the ratio", "frequency in rad/s and Hz", "second root noted"],
    given=[r"$m=@mb@\ \mathrm{kg},\ k=@kb@\ \mathrm{N/m},\ Y=4\ \mathrm{mm},\ X=12\ \mathrm{mm}$"], find=["Frequency of the vibrating structure"],
    formulas=[F_WN, FO("Undamped transmissibility", r"$$\frac{X}{Y}=\frac{1}{|1-r^2|}$$", "X absolute amplitude of the mass (m); Y amplitude of the structure (m)")],
    assumptions=["'Total displacement of the mass' is read as the absolute displacement X = 12 mm and the damping is zero.", "If 12 mm is the relative displacement Z, then Z/Y = r^2/|1 - r^2| = 3 and r^2 = @rC2@ would give omega = @wC@ rad/s (or @wD@ rad/s)."],
    explain=["The reading of 3 times the base motion can be on either side of resonance."], examTip="State the absolute-motion reading as an assumption.",
    check=[ck("omega_n", "sqrt(10000/0.5)"), ck("r above", "sqrt(1+1/3)"), ck("omega above", "sqrt(1+1/3)*sqrt(10000/0.5)"), ck("omega below", "sqrt(1-1/3)*sqrt(10000/0.5)")])

# ---------------------------------------------------------------- m25a-3
Fq = 10.0; kq = 150.0; zq = 0.2; rq = 0.1
Xq = (Fq / kq) / sqrt((1 - rq ** 2) ** 2 + (2 * zq * rq) ** 2)
setv(Fq=Fq, kq=kq, zq=zq, rq=rq, stq=Fq / kq, Xq=Xq, tzq=2 * zq * rq, omq=1 - rq ** 2, Dq=sqrt((1 - rq ** 2) ** 2 + (2 * zq * rq) ** 2), Xqmm=Xq * 1e3)
SOL["m25a-3"] = sol("u2-t1", "numerical", "concept", "23-2d", "Magnification-factor numerical (steady-state amplitude), same family as 23-2d.",
    "omega_n = 10 omega gives r = omega/omega_n = 0.1. Use X = (F0/k) M.",
    "Because the forcing frequency is far below omega_n, the amplitude is close to the static deflection F0/k.",
    [S("Step 1: frequency ratio. WHY: the question gives omega_n = 10 omega.", r"$$r=\frac{\omega}{\omega_n}=\frac{\omega}{10\omega}=@rq@$$"),
     S("Step 2: static deflection. WHY: the response is this times the magnification factor.", r"$$\delta_{st}=\frac{F_0}{k}=\frac{10}{150}=@stq@\ \mathrm{m}$$"),
     S("Step 3: magnification factor. WHY: formula for a damped system.", r"$$M=\frac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}=\frac{1}{\sqrt{(@omq@)^2+(@tzq@)^2}}=\frac{1}{@Dq@}$$"),
     S("Step 4: amplitude.", r"$$X=\delta_{st}M=\frac{@stq@}{@Dq@}=@Xq@\ \mathrm{m}\ (@Xqmm@\ \mathrm{mm})$$"),
     S("CHECK: r is small, so X is nearly the static deflection F0/k = @stq@ m; M is a little above 1, as it should be below resonance.")],
    "Amplitude X = @Xq@ m (about 0.067 m).",
    ["r = 0.1", "static deflection", "M formula", "X"],
    given=[r"$F_0=10\ \mathrm{N},\ k=150\ \mathrm{N/m},\ \zeta=0.2,\ \omega_n=10\omega$"], find=["Steady-state amplitude (m)"], formulas=[F_MAG],
    explain=["Slow shaking just pushes the mass along with the force, like a slow push on a spring."], examTip="Do not use omega_n and omega separately; r = 0.1 is all you need.",
    check=[ck("X", "(10/150)/sqrt((1-0.1**2)**2+(2*0.2*0.1)**2)"), ck("M", "1/sqrt((1-0.01)**2+0.04**2)")])

# ---------------------------------------------------------------- m25a-4
SOL["m25a-4"] = sol("u2-t2", "theory", "concept", "23-2b", "Expressions of the main response ratios and their phase angles (formula sheet question).",
    "Write the expressions for magnification factor (force excitation), the relative and absolute amplitude ratio for base excitation and the force transmissibility, each with phase.",
    "All of them come from the same complex solution; they differ in the forcing term (force on the mass or motion of the base).",
    [S("(1) Magnification factor (force F0 sin omega t on the mass). WHY: X/(F0/k).", r"$$M=\frac{X}{F_0/k}=\frac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}},\qquad \tan\phi=\frac{2\zeta r}{1-r^2}$$"),
     S("(2) Base excitation y = Y sin omega t, relative motion z = x - y. WHY: the base appears as inertia force m omega^2 Y.", r"$$\frac{Z}{Y}=\frac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}},\qquad \tan\phi=\frac{2\zeta r}{1-r^2}$$"),
     S("(3) Base excitation, absolute motion x of the mass (displacement transmissibility). WHY: the spring and damper both act on the relative motion.", r"$$\frac{X}{Y}=\sqrt{\frac{1+(2\zeta r)^2}{(1-r^2)^2+(2\zeta r)^2}},\qquad \tan\phi_1=\frac{2\zeta r^3}{1+(4\zeta^2-1)r^2}$$"),
     S("(4) Force transmissibility (force transmitted to the foundation). WHY: spring force and damper force are 90 degrees apart, so they add as a vector sum.", r"$$TR=\frac{F_T}{F_0}=\sqrt{\frac{1+(2\zeta r)^2}{(1-r^2)^2+(2\zeta r)^2}},\qquad \tan\phi_1=\frac{2\zeta r^3}{1+(4\zeta^2-1)r^2}$$"),
     S("Here r = omega/omega_n and zeta = c/(2 sqrt(km)). phi is the lag of the displacement behind the force, phi_1 is the lag of the transmitted force or absolute motion behind the force or base motion."),
     S("CHECK: at r = 0 the ratios M and X/Y and TR are 1 and Z/Y is 0; X/Y and TR equal 1 at r = sqrt(2) for any zeta.")],
    "Formulas (1) to (4) as above, with the phase angles tan phi = 2 zeta r/(1 - r^2) and tan phi_1 = 2 zeta r^3/(1 + (4 zeta^2 - 1) r^2).",
    ["magnification factor and phi", "Z/Y and phi", "X/Y and phi_1", "TR and phi_1", "definition of r and zeta"],
    explain=["Two of them have the same numerator: the same effect of the damper force."], examTip="Write one line per formula with its symbols.",
    formulas=[F_MAG, F_TR, F_PHASE])

# ---------------------------------------------------------------- m19b-1
Fm = 1000.0; F0m = 50 * g; Nm = 180.0; wm = 2 * pi * Nm / 60
ka = 2000 * g * 100; kbb = 100 * g * 100
da = ka - Fm * wm ** 2; db = kbb - Fm * wm ** 2
Xa = F0m / da; Xbb = F0m / db; FTa = ka * Xa; FTb = kbb * abs(Xbb)
setv(Fm=Fm, F0m=F0m, wm=wm, mw2=Fm * wm ** 2, ka=ka, kbb=kbb, da=da, db=db, Xa=Xa, Xamm=Xa * 1e3, Xb=abs(Xbb), Xbmm=abs(Xbb) * 1e3, FTa=FTa, FTb=FTb, fm_=wm / (2 * pi),
     wna=sqrt(ka / Fm), wnb=sqrt(kbb / Fm), ra=wm / sqrt(ka / Fm), rb=wm / sqrt(kbb / Fm), FTakg=FTa / g, FTbkg=FTb / g)
SOL["m19b-1"] = sol("u2-t1", "numerical", "concept", "25-2d", "Undamped forced vibration of a machine on springs, two stiffnesses. Same method as 25-2d.",
    "Convert to SI, find omega, then the undamped amplitude X = F0/|k - m omega^2| and the transmitted force k X for each stiffness.",
    "The undamped amplitude is the force divided by the dynamic stiffness; the force on the foundation is just the spring force k X as there is no damper.",
    [S("Step 1: data in SI. WHY: kg-force must be converted to newton, kg/cm to N/m.", r"$$F_0=50(9.81)=@F0m@\ \mathrm{N},\quad \omega=\frac{2\pi(180)}{60}=@wm@\ \mathrm{rad/s}\ (@fm_@\ \mathrm{Hz}),\quad m\omega^2=@mw2@\ \mathrm{N/m}$$"),
     S("(a) k = 2000 kg/cm = 2000(9.81)(100) N/m. WHY: 1 cm = 0.01 m.", r"$$k=@ka@\ \mathrm{N/m},\quad \omega_n=@wna@\ \mathrm{rad/s},\ r=@ra@\ (\text{below resonance})$$"),
     S("Amplitude (a). WHY: undamped formula.", r"$$X=\frac{F_0}{k-m\omega^2}=\frac{@F0m@}{@da@}=@Xa@\ \mathrm{m}=@Xamm@\ \mathrm{mm}$$"),
     S("Force transmitted (a). WHY: only the spring carries force to the foundation when c = 0.", r"$$F_T=kX=(@ka@)(@Xa@)=@FTa@\ \mathrm{N}\ (@FTakg@\ \mathrm{kgf})$$"),
     S("(b) k = 100 kg/cm = 100(9.81)(100) N/m.", r"$$k=@kbb@\ \mathrm{N/m},\quad \omega_n=@wnb@\ \mathrm{rad/s},\ r=@rb@\ (\text{above resonance})$$"),
     S("Amplitude (b). WHY: the denominator is negative, the machine moves opposite to the force; the amplitude is the modulus.", r"$$X=\frac{@F0m@}{@db@}=-@Xb@\ \mathrm{m}\ \Rightarrow\ |X|=@Xbmm@\ \mathrm{mm}$$"),
     S("Force transmitted (b).", r"$$F_T=k|X|=(@kbb@)(@Xb@)=@FTb@\ \mathrm{N}\ (@FTbkg@\ \mathrm{kgf})$$"),
     S("CHECK: the soft spring (b) transmits less force (@FTb@ N against @FTa@ N) although its amplitude is bigger, because r is above sqrt(2): the isolation effect.")],
    "(a) X = @Xamm@ mm, F_T = @FTa@ N. (b) |X| = @Xbmm@ mm (out of phase), F_T = @FTb@ N.",
    ["SI conversion", "omega", "(a) X and F_T", "(b) X and F_T with phase note", "isolation comment"],
    given=[r"$m=1000\ \mathrm{kg},\ F_0=50\ \mathrm{kgf},\ N=180\ \mathrm{cpm};\ k=2000$ and $100\ \mathrm{kgf/cm}$"], find=["Amplitude and maximum force transmitted for (a) and (b)"],
    formulas=[FO("Undamped amplitude and transmitted force", r"$$X=\frac{F_0}{|k-m\omega^2|},\quad F_T=kX$$", "F_0 (N); k (N/m); m (kg); omega (rad/s); F_T force on the foundation (N)"), F_RPM],
    assumptions=["kg-force: 1 kgf = 9.81 N. 180 cycles per min = 180 rpm = 3 Hz.", "Negligible damping as stated; the whole machine of 1000 kg is the mass."],
    explain=["Softening the mounts from 2000 to 100 kg/cm moves the machine from below resonance to above it, and the transmitted force falls."], examTip="Write the force as 490.5 N and the unit of k in N/m before you start.",
    check=[ck("omega", "2*pi*180/60"), ck("X a", "50*9.81/(2000*9.81*100-1000*(2*pi*180/60)**2)"), ck("F_T a", "2000*9.81*100*50*9.81/(2000*9.81*100-1000*(2*pi*180/60)**2)"),
           ck("X b", "50*9.81/(1000*(2*pi*180/60)**2-100*9.81*100)"), ck("F_T b", "100*9.81*100*50*9.81/(1000*(2*pi*180/60)**2-100*9.81*100)")])

# ---------------------------------------------------------------- m18b-1
mvv = 1000.0; kvv = 500e3; zvv = 0.5; vvv = 25 / 3.6; Yvv = 0.06; lvv = 5.0
wnvv = sqrt(kvv / mvv); wvv = 2 * pi * vvv / lvv; rvv = wvv / wnvv; tvv = 2 * zvv * rvv
Xvv = Yvv * sqrt(1 + tvv ** 2) / sqrt((1 - rvv ** 2) ** 2 + tvv ** 2)
setv(mvv=mvv, kvv=kvv, vvv=vvv, wnvv=wnvv, wvv=wvv, rvv=rvv, rvv2=rvv ** 2, tvv=tvv, nvv=sqrt(1 + tvv ** 2), dvv=sqrt((1 - rvv ** 2) ** 2 + tvv ** 2), Xvv=Xvv, Xvvmm=Xvv * 1e3, Xvvcm=Xvv * 100)
SOL["m18b-1"] = sol("u2-t2", "numerical", "concept", "23-2e", "Vehicle on a sine road, same method as 23-2e with other data.",
    "Road frequency omega = 2 pi v/lambda, r = omega/omega_n, then X = Y times the displacement transmissibility.",
    "The body motion is the road amplitude times the transmissibility of the suspension at the road frequency.",
    [S("Step 1: natural frequency. WHY: needed for r.", r"$$\omega_n=\sqrt{\frac{500000}{1000}}=@wnvv@\ \mathrm{rad/s}$$"),
     S("Step 2: road frequency. WHY: a wheel passes one wavelength every lambda/v seconds.", r"$$v=\frac{25}{3.6}=@vvv@\ \mathrm{m/s},\quad \omega=\frac{2\pi v}{\lambda}=\frac{2\pi(@vvv@)}{5}=@wvv@\ \mathrm{rad/s}$$"),
     S("Step 3: frequency ratio and damping term.", r"$$r=\frac{@wvv@}{@wnvv@}=@rvv@,\qquad 2\zeta r=@tvv@$$"),
     S("Step 4: displacement transmissibility. WHY: numerator is the damper contribution, denominator the dynamic stiffness.", r"$$\frac{X}{Y}=\frac{\sqrt{1+(@tvv@)^2}}{\sqrt{(1-@rvv2@)^2+(@tvv@)^2}}=\frac{@nvv@}{@dvv@}$$"),
     S("Step 5: amplitude of the vehicle.", r"$$X=0.06\,\frac{@nvv@}{@dvv@}=@Xvv@\ \mathrm{m}=@Xvvmm@\ \mathrm{mm}$$"),
     S("CHECK: r = @rvv@ is below 1, so X is slightly larger than the road amplitude of 60 mm; at r = sqrt(2) it would equal 60 mm.")],
    "Displacement amplitude of the vehicle = @Xvvmm@ mm.",
    ["omega_n", "road frequency", "r", "transmissibility", "X"],
    given=[r"$m=1000\ \mathrm{kg},\ k=500\ \mathrm{kN/m},\ \zeta=0.5,\ v=25\ \mathrm{km/h},\ Y=0.06\ \mathrm{m},\ \lambda=5\ \mathrm{m}$"], find=["Displacement amplitude of the vehicle"],
    formulas=[F_WN, FO("Road frequency", r"$$\omega=\frac{2\pi v}{\lambda}$$", "v (m/s); lambda (m)"), F_TR],
    explain=["The suspension is soft enough (r about 0.39) that the body mostly follows the road."], examTip="Convert km/h to m/s first.",
    check=[ck("omega_n", "sqrt(500000/1000)"), ck("omega", "2*pi*(25/3.6)/5"), ck("r", "(2*pi*(25/3.6)/5)/sqrt(500)"),
           ck("X", "0.06*sqrt(1+((2*0.5*(2*pi*(25/3.6)/5)/sqrt(500)))**2)/sqrt((1-((2*pi*(25/3.6)/5)/sqrt(500))**2)**2+((2*0.5*(2*pi*(25/3.6)/5)/sqrt(500)))**2)")])
