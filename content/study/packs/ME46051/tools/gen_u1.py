import json, os
from math import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units", "u1")
os.makedirs(OUT, exist_ok=True)


def g(x, n=4):
    return ("%." + str(n) + "g") % x


def st(say, latex=""):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


def F(name, latex, where):
    return {"name": name, "latex": latex, "where": where}


def ck(name, py, expect, tol=None):
    if tol is None:
        tol = max(abs(expect) * 1e-3, 1e-9)
    return {"name": name, "py": py, "expect": expect, "tol": tol}


def E(topic, kind, rep, asks, why, steps, answer, checklist, explain, examTip, formulas=None, given=None,
      find=None, terms=None, assumptions=None, check=None, figureHint=None):
    sol = {"asks": asks}
    if terms:
        sol["terms"] = terms
    if given:
        sol["given"] = given
    if find:
        sol["find"] = find
    if formulas:
        sol["formulas"] = formulas
    sol["why"] = why
    sol["steps"] = steps
    sol["answer"] = answer
    sol["checklist"] = checklist
    sol["assumptions"] = assumptions or []
    sol["explain"] = explain
    sol["examTip"] = examTip
    if figureHint:
        sol["figureHint"] = figureHint
    d = {"topic": topic, "kind": kind, "repeat": rep, "solution": sol}
    if check:
        d["check"] = check
    return d


def R(t="none", of=None, note=""):
    return {"type": t, "of": of, "note": note}


G_ = 9.81
S = {}

# ---------------------------------------------------------------- common formulas
F_wn = F("Natural frequency of a spring-mass system", r"$$\omega_n=\sqrt{\frac{k_{eq}}{m_{eq}}},\quad f_n=\frac{\omega_n}{2\pi}$$",
         r"$\omega_n$ natural frequency, rad/s; $f_n$ in Hz; $k_{eq}$ equivalent stiffness, N/m; $m_{eq}$ equivalent mass, kg")
F_wnt = F("Natural frequency, torsional system", r"$$\omega_n=\sqrt{\frac{k_t}{J}},\quad k_t=\frac{GI_p}{L},\quad I_p=\frac{\pi d^4}{32}$$",
          r"$k_t$ torsional stiffness, N m/rad; $J$ mass moment of inertia of the disc, kg m$^2$; $G$ modulus of rigidity, Pa; $I_p$ polar second moment of area of the solid round rod, m$^4$; $L$ rod length, m; $d$ rod diameter, m")
F_ld = F("Logarithmic decrement", r"$$\delta=\ln\frac{x_n}{x_{n+1}}=\frac{2\pi\zeta}{\sqrt{1-\zeta^2}},\quad \zeta=\frac{\delta}{\sqrt{4\pi^2+\delta^2}}$$",
         r"$x_n,x_{n+1}$ successive peak amplitudes, m; $\zeta$ damping ratio (no unit); $\delta$ no unit")
F_zeta = F("Damping ratio and critical damping", r"$$\zeta=\frac{c}{c_c},\quad c_c=2\sqrt{km}=2m\omega_n$$",
           r"$c$ damping coefficient, N s/m; $c_c$ critical damping coefficient, N s/m; $k$ N/m; $m$ kg")
F_wd = F("Damped natural frequency", r"$$\omega_d=\omega_n\sqrt{1-\zeta^2}$$", r"$\omega_d$ damped natural frequency, rad/s; $\omega_n$ rad/s; $\zeta$ damping ratio")

# ================================================================= 25-1a
fb = 260 - 256
S["25-1a"] = E("u1-t1", "numerical", R(),
    "Two tones of slightly different frequency are heard together. Find the beat frequency and the number of beats in 5 s.",
    "When two sounds of close frequency add, the loudness rises and falls. The rise-and-fall rate is the difference of the two frequencies.",
    [st("Given: $f_1 = 256$ Hz, $f_2 = 260$ Hz, $t = 5$ s. WHY: beats come from two nearby frequencies."),
     st("(i) Beat frequency = difference of the two frequencies. WHY: the sum $\\cos\\omega_1 t+\\cos\\omega_2 t$ has an envelope that repeats at $|f_1-f_2|$.",
        r"$$f_b=|f_2-f_1|=260-256=" + g(fb) + r"\ \text{Hz}$$"),
     st("(ii) Number of beats in 5 s = beat frequency times time. WHY: $f_b$ beats occur every second.",
        r"$$N=f_b\,t=" + g(fb) + r"\times5=" + g(fb * 5) + r"\ \text{beats}$$"),
     st("CHECK: beat period $=1/f_b=0.25$ s, and $20$ beats $\\times 0.25$ s $=5$ s. Unit of $f_b$ is Hz (beats per second).")],
    "Beat frequency 4 Hz; 20 beats in 5 s.",
    ["beat frequency = f2 - f1", "4 Hz", "number of beats = f_b x t", "20 beats"],
    ["Two tuning forks never match exactly. The small gap makes the sound swell and fade 4 times every second.",
     "The swell-fade rate is the beat frequency."],
    "Write f_b = |f2 - f1| first, then multiply by time. Slip: using the average frequency.",
    formulas=[F("Beat frequency", r"$$f_b=|f_2-f_1|$$", r"$f_1,f_2$ the two frequencies, Hz; $f_b$ beat frequency, Hz")],
    given=[r"$f_1=256$ Hz", r"$f_2=260$ Hz", r"$t=5$ s"], find=["beat frequency", "number of beats in 5 s"],
    check=[ck("beat freq", "260-256", 4), ck("beats in 5 s", "(260-256)*5", 20)])

# ================================================================= 25-1b
G_s = 80e9; d = 12.63e-3; L = 0.5; m = 10; kg_ = sqrt(2)
J = m * kg_ ** 2
Ip = pi * d ** 4 / 32
kt = G_s * Ip / L
wn = sqrt(kt / J)
S["25-1b"] = E("u1-t2", "numerical", R(),
    "A disc on a rod is a torsional spring-mass system. Find the torsional stiffness of the rod and the natural frequency of twisting vibration.",
    "The rod twists like a spring. The disc's resistance to being spun (inertia $J$) plays the role of mass. So $\\omega_n=\\sqrt{k_t/J}$ is the torsional twin of $\\sqrt{k/m}$.",
    [st("Given: $m=10$ kg, $k_G=\\sqrt2$ m, $L=0.5$ m, $d=12.63$ mm, $G=80$ GPa. Rod inertia ignored (paper)."),
     st("Disc inertia. WHY: $J=m k_G^2$ is the definition of radius of gyration.",
        r"$$J=mk_G^2=10\times(\sqrt2)^2=" + g(J) + r"\ \text{kg m}^2$$"),
     st("Polar second moment of area of the solid round rod. WHY: twisting stiffness depends on how far the material sits from the axis.",
        r"$$I_p=\frac{\pi d^4}{32}=\frac{\pi(0.01263)^4}{32}=" + g(Ip) + r"\times10^{0}\ \text{m}^4$$"),
     st("Torsional stiffness. WHY: torque per unit twist from $T/I_p=G\\theta/L$.",
        r"$$k_t=\frac{GI_p}{L}=\frac{80\times10^9\times" + g(Ip) + r"}{0.5}=" + g(kt) + r"\ \text{N m/rad}$$"),
     st("Natural frequency. WHY: equation of motion $J\\ddot\\theta+k_t\\theta=0$.",
        r"$$\omega_n=\sqrt{\frac{k_t}{J}}=\sqrt{\frac{" + g(kt) + "}{" + g(J) + r"}}=" + g(wn) + r"\ \text{rad/s},\quad f_n=\frac{\omega_n}{2\pi}=" + g(wn / 2 / pi) + r"\ \text{Hz}$$"),
     st("CHECK: $k_t$ in N m/rad, $\\omega_n$ in rad/s; $\\omega_n^2 J=k_t$: " + g(wn ** 2 * J) + " N m/rad. Matches.")],
    "k_t = %s N m/rad; omega_n = %s rad/s (f_n = %s Hz)." % (g(kt), g(wn), g(wn / 2 / pi)),
    ["J = m k_G^2 = 20 kg m^2", "I_p = pi d^4 / 32", "k_t = G I_p / L", "omega_n = sqrt(k_t / J)"],
    ["Imagine twisting the free end of the rod and letting go. The disc swings back and forth like a pendulum.",
     "A stiffer, shorter, fatter rod gives a higher frequency; a heavier disc gives a lower one."],
    "Convert mm to m before the fourth power (12.63 mm = 0.01263 m). Slip: using d^4/64 (that is bending, not torsion).",
    formulas=[F_wnt, F("Inertia from radius of gyration", r"$$J=mk_G^2$$", r"$k_G$ radius of gyration, m; $m$ disc mass, kg")],
    given=[r"$m=10$ kg", r"$k_G=\sqrt2$ m", r"$L=0.5$ m", r"$d=12.63$ mm", r"$G=80$ GPa"], find=["$k_t$", r"$\omega_n$"],
    check=[ck("J", "10*2", 20), ck("Ip", "pi*0.01263**4/32", Ip, Ip * 1e-3), ck("kt", "80e9*(pi*0.01263**4/32)/0.5", kt),
           ck("wn", "sqrt(80e9*(pi*0.01263**4/32)/0.5/20)", wn)])
# fix the Ip display (value is ~2.5e-9)
S["25-1b"]["solution"]["steps"][2]["latex"] = r"$$I_p=\frac{\pi d^4}{32}=\frac{\pi(0.01263)^4}{32}=" + ("%.4e" % Ip) + r"\ \text{m}^4$$"
S["25-1b"]["solution"]["steps"][3]["latex"] = r"$$k_t=\frac{GI_p}{L}=\frac{80\times10^9\times" + ("%.4e" % Ip) + r"}{0.5}=" + g(kt) + r"\ \text{N m/rad}$$"

# ================================================================= 25-1c
dl = log(1.5)
zt = dl / sqrt(4 * pi ** 2 + dl ** 2)
cc = 2 * sqrt(10000 * 5)
cvis = zt * cc
S["25-1c"] = E("u1-t3", "numerical", R(),
    "Successive peaks shrink by a known ratio. From that ratio get the damping ratio, then the damping coefficient.",
    "In free damped vibration each peak is a fixed fraction of the one before. The log of that ratio is the logarithmic decrement and it ties directly to the damping ratio.",
    [st("Given: $m=5$ kg, $k=10\\ \\text{kN/m}=10000$ N/m, $x_3/x_4=1.5$. WHY: 3rd and 4th peaks are successive peaks, so the ratio is the same as $x_n/x_{n+1}$."),
     st("Logarithmic decrement. WHY: $\\delta$ is the natural log of successive peak ratio.", r"$$\delta=\ln\frac{x_3}{x_4}=\ln1.5=" + g(dl) + "$$"),
     st("Damping ratio. WHY: from $\\delta=2\\pi\\zeta/\\sqrt{1-\\zeta^2}$ solved for $\\zeta$.",
        r"$$\zeta=\frac{\delta}{\sqrt{4\pi^2+\delta^2}}=\frac{" + g(dl) + r"}{\sqrt{4\pi^2+" + g(dl ** 2) + r"}}=" + g(zt) + "$$"),
     st("Critical damping. WHY: $c_c$ is the damping at which motion just stops oscillating.", r"$$c_c=2\sqrt{km}=2\sqrt{10000\times5}=" + g(cc) + r"\ \text{N s/m}$$"),
     st("Damping coefficient. WHY: $\\zeta=c/c_c$.", r"$$c=\zeta c_c=" + g(zt) + r"\times" + g(cc) + "=" + g(cvis) + r"\ \text{N s/m}$$"),
     st("CHECK: $\\zeta=" + g(zt) + "<1$ so under-damped (as the paper says). Put back: $2\\pi\\zeta/\\sqrt{1-\\zeta^2}=" + g(2 * pi * zt / sqrt(1 - zt ** 2)) + "=\\delta$.")],
    "c = %s N s/m (zeta = %s)." % (g(cvis), g(zt)),
    ["delta = ln(x3/x4)", "zeta from delta", "c_c = 2 sqrt(km)", "c = zeta c_c"],
    ["The mass is bobbing but each swing is smaller. A ratio of 1.5 per swing is a gentle decay, so damping is light (about 6 percent of critical)."],
    "Write delta first, then zeta, then c_c. Slip: using 1.5 directly as zeta.",
    formulas=[F_ld, F_zeta],
    given=[r"$m=5$ kg", r"$k=10000$ N/m", r"$x_3/x_4=1.5$"], find=[r"$c$ in N s/m"],
    check=[ck("delta", "log(1.5)", dl), ck("zeta", "log(1.5)/sqrt(4*pi**2+log(1.5)**2)", zt),
           ck("c", "log(1.5)/sqrt(4*pi**2+log(1.5)**2)*2*sqrt(10000*5)", cvis),
           ck("back-check delta", "2*pi*0.06439782796/sqrt(1-0.06439782796**2)", dl)])

# ================================================================= 25-1d
k1d = 400; m1d = 1
keq = k1d * (1 / 2) ** 2
w1d = sqrt(keq / m1d)
S["25-1d"] = E("u1-t2", "numerical", R(),
    "A spring and a mass sit on opposite arms of a rigid lever. Find the natural frequency.",
    "The lever changes how far each end moves. Refer the spring to the mass (equivalent stiffness at the mass), or use energy. Both give the same frequency.",
    [st("Given: $k=400$ N/m at distance $r$ from pivot, $m=1$ kg at distance $2r$. Lever rigid and massless, small rotation $\\theta$, gravity cancels in static equilibrium."),
     st("Displacements. WHY: a point at distance $a$ from the pivot moves $a\\theta$.", r"$$x_m=2r\theta,\qquad x_s=r\theta$$"),
     st("Energy. WHY: for $\\omega_n$ we need kinetic and potential energy in one coordinate.",
        r"$$T=\tfrac12 m\dot x_m^2=\tfrac12 m(2r)^2\dot\theta^2,\qquad U=\tfrac12 kx_s^2=\tfrac12 k r^2\theta^2$$"),
     st("Equation of motion (Lagrange or $T_{max}=U_{max}$). WHY: $\\omega_n^2=U\\text{-coefficient}/T\\text{-coefficient}$.",
        r"$$4mr^2\ddot\theta+kr^2\theta=0\ \Rightarrow\ \omega_n=\sqrt{\frac{k}{4m}}$$"),
     st("Numbers.", r"$$\omega_n=\sqrt{\frac{400}{4\times1}}=" + g(w1d) + r"\ \text{rad/s},\quad f_n=" + g(w1d / 2 / pi) + r"\ \text{Hz}$$"),
     st("CHECK: equivalent stiffness at the mass is $k(r/2r)^2=k/4=" + g(keq) + "$ N/m, and $\\sqrt{100/1}=10$ rad/s. Same. The long arm of the mass lowers the frequency below $\\sqrt{k/m}=20$.")],
    "omega_n = %s rad/s (f_n = %s Hz)." % (g(w1d), g(w1d / 2 / pi)),
    ["displacements r theta and 2r theta", "energy or moment equation", "omega_n = sqrt(k / 4m)", "10 rad/s"],
    ["A long lever arm on the mass makes the mass move more than the spring, like a see-saw. The spring feels weaker, so the system is slower."],
    "Write both arm lengths with the pivot first. Slip: forgetting the square on the arm ratio.",
    formulas=[F("Lever: equation of motion about the pivot", r"$$J_O\ddot\theta+k_\theta\theta=0,\quad J_O=m(2r)^2,\ k_\theta=kr^2$$", r"$J_O$ moment of inertia of the mass about the pivot, kg m$^2$; $k_\theta$ torsional stiffness about pivot, N m/rad; $r$ arm length, m"), F_wn],
    given=[r"$k=400$ N/m at $r$", r"$m=1$ kg at $2r$"], find=[r"$\omega_n$"],
    check=[ck("keq at mass", "400*(1/2)**2", 100), ck("wn", "sqrt(400/(4*1))", w1d), ck("fn", "sqrt(100)/(2*pi)", w1d / 2 / pi)],
    figureHint="Lever with pivot, left arm r with spring k to the ceiling, right arm 2r with mass m. Mark small angle theta.")

# ================================================================= 25-1e
S["25-1e"] = E("u1-t2", "theory", R("concept", "25-1d", "Same energy method as the lever question 25-1d, with radii instead of arm lengths."),
    "A mass hangs by a string wrapped on the small wheel of a stepped pulley. A spring pulls on the large wheel. Find the natural frequency.",
    "Turning the pulley by $\\theta$ moves the spring end by $R\\theta$ and the hanging mass by $r\\theta$. Put both in one coordinate $\\theta$ and use energy.",
    [st("Figure reading: spring $k$ is attached at the top of the large wheel (radius $R$); the string carrying mass $m$ leaves the small wheel (radius $r$); centre O. Take pulley inertia $J_O$ (zero if the pulley is light)."),
     st("Displacements for rotation $\\theta$. WHY: arc length = radius times angle.", r"$$x_s=R\theta,\qquad x_m=r\theta$$"),
     st("Energies. WHY: kinetic energy of pulley and mass, spring potential energy.",
        r"$$T=\tfrac12J_O\dot\theta^2+\tfrac12m(r\dot\theta)^2,\qquad U=\tfrac12k(R\theta)^2$$"),
     st("Equation of motion. WHY: $d(T+U)/dt=0$ gives mass-like and stiffness-like terms.", r"$$(J_O+mr^2)\ddot\theta+kR^2\theta=0$$"),
     st("Natural frequency.", r"$$\omega_n=\sqrt{\frac{kR^2}{J_O+mr^2}}\ \xrightarrow{J_O=0}\ \omega_n=\frac{R}{r}\sqrt{\frac{k}{m}}$$"),
     st("CHECK: if $R=r$ and $J_O=0$ it reduces to $\\sqrt{k/m}$. Units of $kR^2$ are N m/rad and of $mr^2$ are kg m$^2$, so $\\omega_n$ is in rad/s.")],
    "omega_n = sqrt(k R^2 / (J_O + m r^2)); for a light pulley omega_n = (R/r) sqrt(k/m).",
    ["displacements R theta and r theta", "energy expressions", "(J_O + m r^2) theta'' + k R^2 theta = 0", "omega_n"],
    ["The spring acts on the big radius, so it feels stiffer (R squared). The mass hangs on the small radius, so it feels lighter (r squared)."],
    "Draw the pulley with R and r labelled and the spring at R. Slip: swapping R and r.",
    formulas=[F("Stepped pulley", r"$$\omega_n=\sqrt{\frac{kR^2}{J_O+mr^2}}$$", r"$k$ spring, N/m; $R$ radius where the spring acts, m; $r$ radius where the mass hangs, m; $J_O$ pulley inertia about O, kg m$^2$; $m$ kg")],
    assumptions=["The question has a missing word and no pulley inertia. Pulley inertia $J_O$ is kept in the answer and set to zero for a light pulley. Gravity cancels at static equilibrium. The spring is attached at the large radius R and the string leaves the small radius r (read from the scan)."],
    check=[ck("R=2r,m=1,k=400 light pulley", "sqrt(400*4/(0+1*1))", 40), ck("R=r reduces to sqrt(k/m)", "sqrt(400*1/(0+1*1))", 20)],
    figureHint="Stepped pulley centre O, large radius R with spring k going right to a wall, small radius r with a string down to mass m.")
S["25-1e"]["kind"] = "mixed"

# ================================================================= 24-1a
S["24-1a"] = E("u1-t2", "theory", R(),
    "Reduce the spring network to one spring, then use $\\omega_n=\\sqrt{k_{eq}/m}$.",
    "Springs side by side (same displacement) add. Springs end to end (same force) add as flexibilities.",
    [st("Two $k/2$ springs are in parallel. WHY: both stretch by the same amount, forces add.", r"$$k_p=\frac k2+\frac k2=k$$"),
     st("$k_p$ is in series with the spring $k$. WHY: the same force passes through both, extensions add.", r"$$\frac1{k_{eq}}=\frac1k+\frac1k=\frac2k\ \Rightarrow\ k_{eq}=\frac k2$$"),
     st("Natural frequency.", r"$$\omega_n=\sqrt{\frac{k_{eq}}m}=\sqrt{\frac{k}{2m}}$$"),
     st("CHECK: a series connection must be softer than either spring: $k/2<k$. True.")],
    "omega_n = sqrt(k / 2m).",
    ["parallel: add", "series: add reciprocals", "k_eq = k/2", "omega_n = sqrt(k / 2m)"],
    ["Parallel springs share the load, so they are stiffer. Series springs each stretch, so they are softer."],
    "Name which is series and which is parallel. Slip: adding series springs directly.",
    formulas=[F("Parallel and series", r"$$k_{par}=k_1+k_2,\qquad \frac1{k_{ser}}=\frac1{k_1}+\frac1{k_2}$$", r"$k_1,k_2$ spring stiffnesses, N/m")],
    assumptions=["Figure labels are blurry: read as two springs k/2 in parallel, in series with a spring k, then the mass."],
    check=[ck("k_par", "1/2+1/2", 1), ck("k_eq/k", "1/(1/1+1/1)", 0.5)])
S["24-1a"]["kind"] = "mixed"

# ================================================================= 24-1b and 19-1g
beat_steps = [
    st("Definition: when two harmonic motions of nearly equal frequency are added, the amplitude of the sum swells and fades periodically. This is beating."),
    st("Take $x_1=X\\cos\\omega_1t$ and $x_2=X\\cos\\omega_2t$ with $\\omega_1\\approx\\omega_2$. WHY: equal amplitudes make the fade-out complete.",
       r"$$x=x_1+x_2=2X\cos\frac{\omega_2-\omega_1}{2}t\;\cos\frac{\omega_1+\omega_2}{2}t$$"),
    st("The fast factor oscillates at the mean frequency. The slow factor is the changing amplitude (the envelope). WHY: the envelope is what the ear or an instrument follows."),
    st("Amplitude is largest twice per cycle of the slow cosine, so the beat frequency is the difference.", r"$$\omega_b=\omega_2-\omega_1,\qquad f_b=|f_2-f_1|\ \text{Hz}$$"),
    st("Draw: the two waves, and their sum with a dotted envelope $\\pm2X\\cos(\\omega_bt/2)$; mark one beat period $2\\pi/\\omega_b$."),
    st("CHECK: if $f_1=f_2$ there is no beat (period infinite); beat frequency has unit Hz.")]
S["24-1b"] = E("u1-t1", "theory", R(), "Explain beating with diagrams.",
    "Beating is the simplest example of adding harmonic motions with different frequencies.",
    beat_steps, "Beating: sum of two close frequencies has a slowly changing amplitude; beat frequency = |f2 - f1|.",
    ["definition", "x = 2X cos((w2-w1)t/2) cos((w1+w2)t/2)", "beat frequency = f2 - f1", "diagram with envelope"],
    ["Two guitar strings slightly out of tune make a wah-wah sound. The wah-wah rate is the beat frequency. Tuners use it to tune."],
    "Always draw the envelope. Slip: calling the beat frequency the sum.",
    figureHint="Three stacked traces: x1, x2, and x1+x2 with a dotted envelope; mark the beat period.")
S["19-1g"] = E("u1-t1", "theory", R("exact", "24-1b", "Same question: beating."), "Explain the beating phenomenon.",
    "Same answer as 24-1b.", beat_steps, "Beating: sum of two close frequencies has a slowly changing amplitude; beat frequency = |f2 - f1|.",
    ["definition", "sum formula", "beat frequency", "diagram"],
    ["A 2-mark answer: definition, the formula f_b = |f2 - f1| and a sketch."], "Write the three-line version if only 2 marks.",
    figureHint="Sum of two close-frequency waves with the envelope dotted.")

# ================================================================= 24-1c
d = 0.01; L = 1.0; J = 2.0
Ip = pi * d ** 4 / 32
kt = 80e9 * Ip / L
wn = sqrt(kt / J)
S["24-1c"] = E("u1-t2", "numerical", R("concept", "25-1b", "Same torsional rod-and-disc system with other data."),
    "Torsional spring-mass system: rod twist stiffness and disc inertia give the natural frequency.",
    "The rod is a torsion spring, the disc is the mass.",
    [st("Given: $L=1$ m, $d=10$ mm, $J=2$ kg m$^2$, $G=80$ GPa. Rod mass ignored."),
     st("Polar moment. WHY: twist resistance of a solid round rod.", r"$$I_p=\frac{\pi d^4}{32}=\frac{\pi(0.01)^4}{32}=" + ("%.4e" % Ip) + r"\ \text{m}^4$$"),
     st("Torsional stiffness. WHY: $T=GI_p\\theta/L$.", r"$$k_t=\frac{GI_p}{L}=\frac{80\times10^9\times" + ("%.4e" % Ip) + r"}{1}=" + g(kt) + r"\ \text{N m/rad}$$"),
     st("Natural frequency. WHY: $J\\ddot\\theta+k_t\\theta=0$.", r"$$\omega_n=\sqrt{\frac{k_t}{J}}=\sqrt{\frac{" + g(kt) + "}{2}}=" + g(wn) + r"\ \text{rad/s},\ f_n=" + g(wn / 2 / pi) + r"\ \text{Hz}$$"),
     st("CHECK: $\\omega_n^2J=" + g(wn ** 2 * J) + "=k_t$.")],
    "omega_n = %s rad/s, f_n = %s Hz." % (g(wn), g(wn / 2 / pi)),
    ["I_p = pi d^4 / 32", "k_t = G I_p / L", "omega_n = sqrt(k_t / J)"],
    ["Same method as 25-1b: thin rod, big disc, so a low frequency (about 1 Hz)."], "Metres, not mm, in d^4.",
    formulas=[F_wnt], given=[r"$L=1$ m", r"$d=10$ mm", r"$J=2$ kg m$^2$", r"$G=80$ GPa"], find=[r"$\omega_n$ (and $f_n$)"],
    check=[ck("Ip", "pi*0.01**4/32", Ip, Ip * 1e-3), ck("kt", "80e9*(pi*0.01**4/32)/1", kt), ck("wn", "sqrt(80e9*(pi*0.01**4/32)/1/2)", wn)])

# ================================================================= 24-1d
S["24-1d"] = E("u1-t2", "theory", R(),
    "A rigid bar rests on two springs. Find the one spring $K_e$ that gives the same displacement $x$ under $F$.",
    "The force splits between the springs by the lever rule, each spring deflects by its own force, and the displacement under $F$ is found by interpolation along the bar.",
    [st("Let $F$ act at distance $l_1$ from spring 1 and $l_2$ from spring 2. Let spring forces be $F_1,F_2$. Take moments about the point of $F$. WHY: the bar is in equilibrium.",
        r"$$F_1l_1=F_2l_2,\qquad F_1+F_2=F\ \Rightarrow\ F_1=\frac{Fl_2}{l_1+l_2},\ F_2=\frac{Fl_1}{l_1+l_2}$$"),
     st("Spring deflections. WHY: Hooke's law for each spring.", r"$$x_1=\frac{F_1}{k_1}=\frac{Fl_2}{k_1(l_1+l_2)},\qquad x_2=\frac{F_2}{k_2}=\frac{Fl_1}{k_2(l_1+l_2)}$$"),
     st("The bar is rigid, so it stays straight. WHY: the deflection under $F$ lies on the line joining the two spring ends.", r"$$x=\frac{x_1l_2+x_2l_1}{l_1+l_2}=\frac{F}{(l_1+l_2)^2}\left(\frac{l_2^2}{k_1}+\frac{l_1^2}{k_2}\right)$$"),
     st("Equivalent stiffness from $F=K_ex$.", r"$$K_e=\frac{F}{x}=\frac{(l_1+l_2)^2}{\dfrac{l_2^2}{k_1}+\dfrac{l_1^2}{k_2}}=\frac{k_1k_2(l_1+l_2)^2}{k_2l_2^2+k_1l_1^2}$$"),
     st("CHECK: with $l_1=l_2$ and $k_1=k_2=k$ the load splits equally and $K_e=2k$ (springs in parallel). The formula gives $4k^2/(2k)=2k$.")],
    "K_e = k1 k2 (l1 + l2)^2 / (k1 l1^2 + k2 l2^2).",
    ["moment equilibrium", "x1, x2 from Hooke", "x by interpolation", "K_e = F / x"],
    ["Not a plain parallel pair: the bar is a lever, so the nearer spring takes the larger share. With equal arms it is plain parallel, 2k."],
    "State clearly: l1 is the distance of F from spring 1. Slip: adding k1 + k2 directly.",
    formulas=[F("Rigid bar on two springs", r"$$K_e=\frac{k_1k_2(l_1+l_2)^2}{k_1l_1^2+k_2l_2^2}$$", r"$k_1,k_2$ spring stiffnesses, N/m; $l_1,l_2$ distances of $F$ from spring 1 and 2, m")],
    assumptions=["The bar is rigid, F is applied between the springs at distances l1 (from k1) and l2 (from k2); bar tilts under F but stays straight."],
    check=[ck("equal case", "1*1*(0.5+0.5)**2/(1*0.5**2+1*0.5**2)", 2), ck("k1=100,k2=300,l1=0.2,l2=0.4",
           "100*300*(0.6)**2/(100*0.2**2+300*0.4**2)", 100 * 300 * 0.36 / (100 * 0.04 + 300 * 0.16))],
    figureHint="Rigid bar on two springs k1 (left) and k2 (right), force F between them at l1 from k1 and l2 from k2, displacement x under F.")
S["24-1d"]["kind"] = "mixed"

# ================================================================= 24-1e
S["24-1e"] = E("u1-t2", "theory", R("concept", "24-1d", "Equivalent-system energy method, as in the lever questions."),
    "An L-shaped arm pivoted at O carries two masses and three springs. Reduce everything to rotation $\\theta$ and find $\\omega_n$.",
    "For small rotation each point moves (distance from O) times $\\theta$. Kinetic energy of masses and arm, and potential energy of springs, are then written in $\\theta$.",
    [st("Read from the figure: $m_2$ and $k_2$ act at distance $a$ from O, $k_3$ acts at distance $b$ from O, $m_1$ and $k_1$ act at distance $c$ from O. Arm inertia $I$ about O."),
     st("Displacements for small $\\theta$. WHY: point at distance $s$ moves $s\\theta$.", r"$$x_{m_2}=a\theta,\ x_{k_2}=a\theta,\ x_{k_3}=b\theta,\ x_{m_1}=x_{k_1}=c\theta$$"),
     st("Kinetic energy. WHY: arm rotates, masses translate with the arm.", r"$$T=\tfrac12\left(I+m_1c^2+m_2a^2\right)\dot\theta^2$$"),
     st("Potential energy. WHY: spring energy $\\tfrac12kx^2$ summed.", r"$$U=\tfrac12\left(k_1c^2+k_2a^2+k_3b^2\right)\theta^2$$"),
     st("Equation of motion and natural frequency.", r"$$(I+m_1c^2+m_2a^2)\ddot\theta+(k_1c^2+k_2a^2+k_3b^2)\theta=0$$"),
     st("", r"$$\omega_n=\sqrt{\frac{k_1c^2+k_2a^2+k_3b^2}{I+m_1c^2+m_2a^2}}$$"),
     st("CHECK: numerator is in N m/rad, denominator in kg m$^2$. If $a=b=c=1$ and $I=0$ this is $\\sqrt{(k_1+k_2+k_3)/(m_1+m_2)}$, the parallel-spring result.")],
    "omega_n = sqrt((k1 c^2 + k2 a^2 + k3 b^2) / (I + m1 c^2 + m2 a^2)).",
    ["displacements = distance x theta", "T and U in theta", "equation of motion", "omega_n"],
    ["Each spring or mass counts in proportion to the square of its distance from the pivot, because both the force and the motion carry that distance."],
    "Say 'small oscillation, gravity cancels at static position'. Slip: forgetting the arm's own I.",
    formulas=[F("Indicator mechanism", r"$$\omega_n=\sqrt{\frac{k_1c^2+k_2a^2+k_3b^2}{I+m_1c^2+m_2a^2}}$$", r"$k_i$ N/m; $m_i$ kg; $a,b,c$ distances of the springs and masses from O, m; $I$ arm inertia about O, kg m$^2$")],
    assumptions=["Figure is blurry. Read as: m2 with k2 at distance a, k3 at distance b, m1 with k1 at distance c from O; all measured from the pivot. Standard textbook indicator-mechanism result."],
    check=[ck("sample", "sqrt((100*0.04+200*0.09+300*0.0625)/(0.5+2*0.04+3*0.09))", sqrt((100 * 0.04 + 200 * 0.09 + 300 * 0.0625) / (0.5 + 2 * 0.04 + 3 * 0.09)))])
S["24-1e"]["kind"] = "mixed"

# ================================================================= 24-2a
S["24-2a"] = E("u1-t1", "numerical", R(),
    "Read amplitude and frequency straight off $x=X\\cos\\omega t$.", "Compare the given motion with the standard form to read $\\omega$.",
    [st("Compare $x=18\\cos(8t)$ mm with $x=X\\cos\\omega t$. WHY: the coefficient of $t$ is the circular frequency.", r"$$X=18\ \text{mm},\qquad \omega=8\ \text{rad/s}$$"),
     st("Period. WHY: one cycle is $2\\pi$ radians.", r"$$T=\frac{2\pi}{\omega}=\frac{2\pi}{8}=" + g(2 * pi / 8) + r"\ \text{s}$$"),
     st("Frequency in rad/s and Hz.", r"$$\omega=8\ \text{rad/s},\qquad f=\frac1T=\frac{\omega}{2\pi}=" + g(8 / 2 / pi) + r"\ \text{Hz}$$"),
     st("CHECK: $f\\times T=1$: " + g(8 / 2 / pi * 2 * pi / 8) + ".")],
    "T = %s s; omega = 8 rad/s; f = %s Hz." % (g(2 * pi / 8), g(8 / 2 / pi)),
    ["omega = 8 rad/s", "T = 2 pi / omega", "f = omega / 2 pi"], ["Cos 8t means 8 radians turned each second."], "Write rad/s and Hz both.",
    formulas=[F("Period and frequency", r"$$T=\frac{2\pi}{\omega},\quad f=\frac1T$$", r"$T$ s; $\omega$ rad/s; $f$ Hz")],
    given=[r"$x=18\cos8t$ mm"], find=["T", r"$\omega$", "f"],
    check=[ck("T", "2*pi/8", 2 * pi / 8), ck("f", "8/(2*pi)", 8 / 2 / pi)])

# ================================================================= 24-2b
X = 0.5e-3
w = sqrt(0.5 * G_ / X)
N = w * 60 / 2 / pi
S["24-2b"] = E("u1-t1", "numerical", R(),
    "In SHM the peak acceleration is $\\omega^2X$. Use it to find $\\omega$ and then the speed in rpm.", "SHM: $x=X\\sin\\omega t$, so $\\ddot x_{max}=\\omega^2X$.",
    [st("Given: $X=0.5$ mm $=0.0005$ m, $\\ddot x_{max}=0.5g=" + g(0.5 * G_) + "$ m/s$^2$."),
     st("Peak acceleration of SHM. WHY: differentiate $x$ twice.", r"$$\ddot x_{max}=\omega^2X\ \Rightarrow\ \omega=\sqrt{\frac{0.5g}{X}}=\sqrt{\frac{" + g(0.5 * G_) + "}{0.0005}}=" + g(w) + r"\ \text{rad/s}$$"),
     st("Convert to rpm. WHY: $1$ rev $=2\\pi$ rad, $1$ min $=60$ s.", r"$$N=\frac{60\omega}{2\pi}=\frac{60\times" + g(w) + r"}{2\pi}=" + g(N) + r"\ \text{rpm}$$"),
     st("CHECK: $\\omega^2X/g=" + g(w ** 2 * X / G_) + "=0.5$ as given.")],
    "omega = %s rad/s, N = %s rpm." % (g(w), g(N)), ["a_max = omega^2 X", "omega", "N = 60 omega / 2 pi"],
    ["Faster shaking at the same amplitude means larger acceleration."], "Convert mm to m first.",
    formulas=[F("SHM peak values", r"$$x_{max}=X,\ \dot x_{max}=\omega X,\ \ddot x_{max}=\omega^2X$$", r"$X$ amplitude, m; $\omega$ rad/s")],
    given=[r"$X=0.5$ mm", r"$\ddot x_{max}=0.5g$", "$g=9.81$ m/s$^2$"], find=["rotor speed N (rpm)"],
    check=[ck("omega", "sqrt(0.5*9.81/0.0005)", w), ck("N rpm", "sqrt(0.5*9.81/0.0005)*60/(2*pi)", N)])

# ================================================================= 23-1a / 19-1f / 23-1b
zeta_steps = [
    st("Definition: damping ratio $\\zeta$ is the ratio of the actual damping coefficient to the critical damping coefficient.", r"$$\zeta=\frac{c}{c_c},\qquad c_c=2\sqrt{km}$$"),
    st("Critical damping $c_c$ is the least damping at which the system does not oscillate when displaced and released."),
    st("Classification by $\\zeta$:", r"$$\zeta>1\ \text{over-damped};\quad \zeta=1\ \text{critically damped};\quad 0<\zeta<1\ \text{under-damped};\quad \zeta=0\ \text{undamped}$$"),
    st("Over-damped: slow creep back, no oscillation. Critically damped: fastest return with no overshoot. Under-damped: decaying oscillation at $\\omega_d=\\omega_n\\sqrt{1-\\zeta^2}$. Undamped: oscillation forever."),
    st("CHECK: $\\zeta$ has no unit; $c$ and $c_c$ are both N s/m.")]
S["23-1a"] = E("u1-t3", "theory", R(), "Define damping ratio and classify vibration systems by it.", "The damping ratio decides the shape of free motion.",
    zeta_steps, "zeta = c / c_c; zeta > 1 over, = 1 critical, < 1 under, = 0 undamped.",
    ["definition of zeta", "c_c = 2 sqrt(km)", "four classes with the zeta range"], ["Think of a door closer. Too strong: crawls shut. Just right: shuts fast without bounce. Too weak: bounces."],
    "Write the four ranges in a row.", formulas=[F_zeta])
app_steps = [
    st("Critically damped systems return to rest in the shortest time with no overshoot. WHY: that is exactly what $\\zeta=1$ gives."),
    st("Applications: (i) automatic door closers; (ii) galvanometers, weighing balances and other pointer instruments (pointer settles quickly without swinging); (iii) recoil mechanism of guns; (iv) vehicle shock absorbers (kept slightly below 1 for comfort); (v) large machine foundations and seismographs.")]
S["23-1b"] = E("u1-t3", "theory", R(), "List applications of critically damped systems.", "Critical damping gives the fastest return without overshoot.",
    app_steps + [st("CHECK: each use needs a quick settle with no oscillation.")], "Door closers, instruments, gun recoil, shock absorbers.",
    ["no overshoot, fastest settle", "at least 3 applications"], ["Anywhere an overshoot is harmful but speed matters."], "Name 3 to 4 uses, one line each.")
S["19-1f"] = E("u1-t3", "theory", R("exact", "23-1a", "Same as 23-1a plus 23-1b (applications of critical damping)."),
    "Define damping ratio, classify by it, and give applications of critical damping.", "As 23-1a and 23-1b together.",
    zeta_steps[:4] + app_steps + [st("CHECK: four classes written with their $\\zeta$ ranges.")],
    "zeta = c / c_c; four classes; critical damping used in door closers, instruments, recoil, shock absorbers.",
    ["definition", "classification", "applications"], ["Combine two short answers."], "Keep it to the point as the paper asks.", formulas=[F_zeta])

# ================================================================= 23-1c / 19-1h
ms = 90; kk = 1e6; wnn = 10
mtot = kk / wnn ** 2
m_end = mtot - ms / 3
def sol_23_1c():
    return E("u1-t2", "numerical", R(),
        "A heavy spring adds about one third of its own mass to the moving mass. Use that to find the end mass.",
        "The spring itself moves (more near the free end, none at the wall). By Rayleigh's energy method its effective mass is $m_s/3$.",
        [st("Given: $\\omega_n=10$ rad/s, $k=10^6$ N/m, $m_s=90$ kg."),
         st("Rayleigh's effective mass of the spring. WHY: kinetic energy of a uniform spring is $\\tfrac12(m_s/3)v^2$.", r"$$m_{eq}=m+\frac{m_s}{3}$$"),
         st("Natural frequency. WHY: spring-mass formula with the effective mass.", r"$$\omega_n=\sqrt{\frac{k}{m+m_s/3}}\ \Rightarrow\ m+\frac{m_s}{3}=\frac{k}{\omega_n^2}=\frac{10^6}{100}=" + g(mtot) + r"\ \text{kg}$$"),
         st("End mass.", r"$$m=" + g(mtot) + r"-\frac{90}{3}=" + g(m_end) + r"\ \text{kg}$$"),
         st("CHECK: $\\sqrt{10^6/(" + g(m_end) + "+30)}=" + g(sqrt(1e6 / (m_end + 30))) + "$ rad/s, as given.")],
        "m = %s kg." % g(m_end), ["m_eq = m + m_s/3", "k/omega^2 = 10000", "m = 9970 kg"],
        ["A spring that weighs 90 kg is heavy, but only a third counts."], "Do not use the full 90 kg.",
        formulas=[F("Spring mass correction", r"$$\omega_n=\sqrt{\frac{k}{m+m_s/3}}$$", r"$m$ end mass, kg; $m_s$ spring mass, kg; $k$ N/m")],
        given=[r"$\omega_n=10$ rad/s", r"$k=10^6$ N/m", r"$m_s=90$ kg"], find=["end mass m"],
        check=[ck("k/w^2", "1e6/10**2", mtot), ck("m", "1e6/10**2-90/3", m_end), ck("back wn", "sqrt(1e6/(9970+90/3))", 10)])
S["23-1c"] = sol_23_1c()
S["19-1h"] = sol_23_1c()
S["19-1h"]["repeat"] = R("exact", "23-1c", "Identical question and data.")

# ================================================================= 23-1d / 18-1a
def sol_bar():
    return E("u1-t2", "theory", R(),
        "A rigid bar pinned at one end carries a spring at the far end and a spring-mass at an intermediate point. Reduce to one stiffness and find $\\omega_n$.",
        "Spring 1 acts at the far end, so referred to the mass point its stiffness is multiplied by $(\\text{lever ratio})^2$. It is then in series with spring 2.",
        [st("Figure: bar pinned at C (A in 18-1a). Mass spring $k_2$ is at B, distance $a$ from the pin (b in 18-1a). Spring $k_1$ is at the far end D, distance $l$ from the pin."),
         st("Rotate the bar by $\\theta$. The point B moves $a\\theta$ and D moves $l\\theta$. WHY: arc = radius times angle."),
         st("Spring $k_1$ force at D is $k_1l\\theta$, moment about pin $k_1l^2\\theta$. Referred to B (force at B = moment/a):", r"$$k_{1B}=k_1\frac{l^2}{a^2}$$"),
         st("At B, $k_{1B}$ and $k_2$ act one after the other on the mass. WHY: the same force goes through both, so they are in series.", r"$$\frac1{k_{eq}}=\frac1{k_2}+\frac{a^2}{k_1l^2}\ \Rightarrow\ k_{eq}=\frac{k_1k_2l^2}{k_2a^2+k_1l^2}$$"),
         st("Natural frequency.", r"$$\omega_n=\sqrt{\frac{k_{eq}}m}=\sqrt{\frac{k_1k_2l^2}{m\,(k_2a^2+k_1l^2)}}$$"),
         st("CHECK: if $a=l$ (mass at the end) it becomes $\\sqrt{k_1k_2/(m(k_1+k_2))}$, two springs in series. If $k_1\\to\\infty$ it gives $\\sqrt{k_2/m}$.")],
        "omega_n = sqrt( k1 k2 l^2 / ( m (k2 a^2 + k1 l^2) ) ).", ["lever ratio l/a", "k1 referred to B = k1 (l/a)^2", "series with k2", "omega_n"],
        ["The far spring is on a long arm, so it feels stiffer at the mass point. Then it is in series with the mass spring."],
        "Draw the bar with a, l and the two springs. Slip: forgetting the square on l/a.",
        formulas=[F("Series with lever", r"$$\omega_n=\sqrt{\frac{k_1k_2l^2}{m(k_2a^2+k_1l^2)}}$$", r"$l$ distance of $k_1$ from pin, m; $a$ distance of the mass spring from pin, m; $k_1,k_2$ N/m; $m$ kg")],
        assumptions=["Bar massless and rigid, small rotation, mass hangs below B on spring k2 (gravity cancels at static position). Pin is C (23-1d) / A (18-1a); a = distance to B; l = bar length."],
        check=[ck("sample", "sqrt(1000*2000*1/(1*(2000*0.25+1000*1)))", sqrt(1000 * 2000 / (2000 * 0.25 + 1000))),
               ck("a=l case", "sqrt(1000*2000*1/(1*(2000*1+1000*1)))", sqrt(1000 * 2000 / 3000.0))],
        figureHint="Rigid bar pinned at one end, spring k1 at the far end to ceiling, spring k2 at B (distance a) carrying mass m below.")
S["23-1d"] = sol_bar()
S["23-1d"]["kind"] = "mixed"
S["18-1a"] = sol_bar()
S["18-1a"]["kind"] = "mixed"
S["18-1a"]["repeat"] = R("exact", "23-1d", "Same figure: bar pinned at one end, k1 at the far end, k2 and mass at an intermediate point (b from the pin there, a in 23-1d).")
S["18-1a"]["solution"]["steps"][0]["say"] = "Figure: rod AC pinned at A. Mass spring $k_2$ is at B, distance $b$ from A. Spring $k_1$ is at C, distance $L$ from A. (Use $a\\to b$, $l\\to L$ from the 23-1d result.)"
S["18-1a"]["solution"]["steps"][3]["latex"] = r"$$\frac1{k_{eq}}=\frac1{k_2}+\frac{b^2}{k_1L^2}\ \Rightarrow\ k_{eq}=\frac{k_1k_2L^2}{k_2b^2+k_1L^2}$$"
S["18-1a"]["solution"]["steps"][4]["latex"] = r"$$\omega_n=\sqrt{\frac{k_1k_2L^2}{m\,(k_2b^2+k_1L^2)}}$$"
S["18-1a"]["solution"]["answer"] = "omega_n = sqrt( k1 k2 L^2 / ( m (k2 b^2 + k1 L^2) ) )."

# ================================================================= 23-1e
k = 100; c = 2; m = 1
wn = sqrt(k / m); cc = 2 * sqrt(k * m); z = c / cc
dd = 2 * pi * z / sqrt(1 - z * z)
wd = wn * sqrt(1 - z * z)
ratio = exp(3 * dd)
S["23-1e"] = E("u1-t3", "numerical", R("concept", "25-1c", "Same log-decrement relation, used in the forward direction."),
    "Find damping ratio, log decrement, the amplitude after 3 full cycles, and the damped frequency.",
    "Each full cycle multiplies the amplitude by $e^{-\\delta}$. After 3 cycles it is $e^{-3\\delta}$ times the start.",
    [st("Given: $k=100$ N/m, $c=2$ N s/m, $m=1$ kg."),
     st("Natural frequency and critical damping. WHY: needed for $\\zeta$.", r"$$\omega_n=\sqrt{k/m}=" + g(wn) + r"\ \text{rad/s},\quad c_c=2\sqrt{km}=" + g(cc) + r"\ \text{N s/m}$$"),
     st("Damping ratio.", r"$$\zeta=\frac c{c_c}=\frac{2}{" + g(cc) + "}=" + g(z) + r"\ (<1,\ \text{under-damped})$$"),
     st("Logarithmic decrement. WHY: log of the ratio of successive peaks.", r"$$\delta=\frac{2\pi\zeta}{\sqrt{1-\zeta^2}}=" + g(dd) + "$$"),
     st("After 3 complete oscillations. WHY: peaks one cycle apart differ by $e^{\\delta}$, so $x_0/x_3=e^{3\\delta}$.", r"$$\frac{x_0}{x_3}=e^{3\delta}=e^{" + g(3 * dd) + "}=" + g(ratio) + r",\quad \frac{x_3}{x_0}=" + g(1 / ratio) + r"$$"),
     st("Decrease in amplitude.", r"$$\frac{x_0-x_3}{x_0}=1-" + g(1 / ratio) + "=" + g((1 - 1 / ratio) * 100) + r"\ \%$$"),
     st("Damped frequency of oscillation.", r"$$\omega_d=\omega_n\sqrt{1-\zeta^2}=" + g(wd) + r"\ \text{rad/s},\quad f_d=\frac{\omega_d}{2\pi}=" + g(wd / 2 / pi) + r"\ \text{Hz}$$"),
     st("CHECK: $\\omega_d<\\omega_n$ (" + g(wd) + "<10); amplitude after 3 cycles is a small fraction (about " + g(100 / ratio) + " percent) because $\\zeta=0.1$ is not tiny.")],
    "Amplitude falls by %s %% (x3 = %s of the start); f_d = %s Hz (omega_d = %s rad/s)." % (g((1 - 1 / ratio) * 100), g(1 / ratio), g(wd / 2 / pi), g(wd)),
    ["omega_n, c_c, zeta", "delta", "x0/x3 = exp(3 delta)", "omega_d and f_d"],
    ["Every cycle the peak is multiplied by 0.53 (e to the minus 0.63). After three cycles about one-seventh is left."],
    "Use e^(3 delta), not 3 times the single-cycle drop.",
    formulas=[F_zeta, F_ld, F_wd, F("Amplitude after n cycles", r"$$\frac{x_0}{x_n}=e^{n\delta}$$", r"$x_0$ start amplitude; $x_n$ after $n$ full cycles; $\delta$ log decrement")],
    given=[r"$k=100$ N/m", r"$c=2$ N s/m", r"$m=1$ kg", "n = 3 cycles"], find=["percentage decrease after 3 cycles", r"$f_d$"],
    check=[ck("zeta", "2/(2*sqrt(100*1))", z), ck("delta", "2*pi*0.1/sqrt(1-0.1**2)", dd), ck("ratio", "exp(3*2*pi*0.1/sqrt(1-0.1**2))", ratio),
           ck("decrease %", "(1-1/exp(3*2*pi*0.1/sqrt(1-0.1**2)))*100", (1 - 1 / ratio) * 100), ck("wd", "10*sqrt(1-0.1**2)", wd)])

# ================================================================= 19-1a
S["19-1a"] = E("u1-t2", "mixed", R("concept", "24-1a", "Series-parallel spring reduction, the same rules as 24-1a."),
    "Part 1: the combined torsional stiffness at the disc. Part 2: the single stiffness $k_{eq}$ of the spring network.",
    "Springs that share the same twist (or stretch) add. Springs that carry the same torque (or force) add as reciprocals. A linear spring $k$ acting at radius $R$ gives torsional stiffness $kR^2$.",
    [st("Figure 1: shaft segments $k_1,k_2,k_3$ are in series between the left wall and the disc. WHY: the same torque passes through each.", r"$$\frac1{k_{t,s}}=\frac1{k_1}+\frac1{k_2}+\frac1{k_3}$$"),
     st("Springs $k_5,k_6$ pull on the rim at radius $R$: a force $kR\\theta$ times arm $R$. WHY: torque from a linear spring = force x radius.", r"$$k_{t5}=k_5R^2,\qquad k_{t6}=k_6R^2$$"),
     st("$k_4$ is the shaft on the right of the disc, fixed at its far end. All of $k_{t,s}$, $k_4$, $k_{t5}$, $k_{t6}$ resist the same disc rotation, so they are in parallel. WHY: the disc has one common twist.",
        r"$$k_{t,eq}=\frac{1}{\frac1{k_1}+\frac1{k_2}+\frac1{k_3}}+k_4+(k_5+k_6)R^2$$"),
     st("Figure 2: top pair of $k$ springs in parallel: $k+k=2k$. Lower pair in series: $\\frac{1}{1/k+1/k}=k/2$. The top pair and lower pair both go from the wall to the same node, so they are in parallel.", r"$$k_A=2k+\frac k2=\frac{5k}2$$"),
     st("Right-hand pair of $k$ springs, in parallel: $2k$. It is in series with $k_A$. WHY: the force $F$ goes through both blocks one after the other.", r"$$\frac1{k_{eq}}=\frac{2}{5k}+\frac1{2k}=\frac{9}{10k}\ \Rightarrow\ k_{eq}=\frac{10k}{9}=" + g(10 / 9) + "k$$"),
     st("CHECK: a series result must be below the smaller of its two parts ($2k$ and $2.5k$). $1.111k<2k$. True.")],
    "Fig 1: k_t,eq = 1/(1/k1 + 1/k2 + 1/k3) + k4 + (k5 + k6) R^2.  Fig 2: k_eq = 10k/9 = 1.111 k.",
    ["series for k1,k2,k3", "k R^2 for linear springs on the rim", "parallel at the disc", "Fig 2: 2k + k/2 = 5k/2, then series with 2k", "10k/9"],
    ["Two quick rules: same twist or stretch means parallel (add); same torque or force means series (reciprocals)."],
    "Draw the equivalent chain after each step. Slip: forgetting the R^2 on k5 and k6.",
    formulas=[F("Parallel and series", r"$$k_{par}=\sum k_i,\qquad \frac1{k_{ser}}=\sum\frac1{k_i}$$", r"$k_i$ stiffnesses, N/m or N m/rad"),
              F("Linear spring at radius R", r"$$k_t=kR^2$$", r"$k$ N/m; $R$ radius at which the spring acts, m")],
    assumptions=["Figure 1: k1, k2, k3 shaft segments in series from the left wall; k4 is the shaft to the right of the disc fixed at its far end; k5, k6 act on the rim at radius R. All parallel at the disc.",
                 "Figure 2 read as: wall to a node through (two k in parallel) in parallel with (two k in series); then two k in parallel to F."],
    check=[ck("top pair + series pair", "2+1/(1/1+1/1)", 2.5), ck("keq/k", "1/(1/2.5+1/2)", 10 / 9)],
    figureHint="Redraw Fig 2 as: [2k parallel k/2] in series with [2k]; and Fig 1 as k1-k2-k3 in series, parallel with k4, k5R^2, k6R^2.")

# ================================================================= 19-1b
S["19-1b"] = E("u1-t2", "mixed", R("concept", "24-1d", "Rigid-bar spring reduction, solved by energy at the force point."),
    "A massless bar hinged at O carries two springs and a force $F$ at A. Find the single spring at A that gives the same $F$-$x$ relation.",
    "A spring at distance $s$ from the hinge moves $x\\,s/s_A$ when A moves $x$. Equate the work done at A to the energy stored in both springs.",
    [st("Read from the figure: A is at distance $l/2$ from O. Spring $k_2$ (on the A side) is at distance $l/4$ from O, spring $k_1=2k$ at distance $l/4$ on the other side of O. $k_2$ read as $k$."),
     st("Spring displacements. WHY: the rigid bar rotates about O, so displacement is proportional to distance from O.", r"$$x_2=x\,\frac{l/4}{l/2}=\frac x2,\qquad x_1=\frac x2$$"),
     st("Energy at A equals energy in the springs. WHY: one rigid motion, one stored energy.", r"$$\tfrac12k_ex^2=\tfrac12k_2\left(\tfrac x2\right)^2+\tfrac12k_1\left(\tfrac x2\right)^2\ \Rightarrow\ k_e=\frac{k_1+k_2}{4}$$"),
     st("Put $k_1=2k$, $k_2=k$.", r"$$k_e=\frac{2k+k}{4}=\frac{3k}4=0.75k$$"),
     st("CHECK: moments about O: $F\\frac l2=k_2x_2\\frac l4+k_1x_1\\frac l4$ gives $F=\\frac{(k_1+k_2)x}{4}$. Same. The result is below $k_1+k_2$ because the springs sit closer to the hinge than A.")],
    "k_e = (k1 + k2)/4 = 3k/4.", ["spring displacements x/2", "energy or moment balance", "k_e = (k1+k2)/4", "3k/4"],
    ["Springs near the hinge hardly stretch, so they count for less (distance ratio squared)."], "Write the distance ratio first.",
    formulas=[F("Energy equivalence", r"$$\tfrac12k_ex^2=\sum\tfrac12k_ix_i^2$$", r"$x$ displacement at A, m; $x_i$ displacement of spring i, m")],
    assumptions=["Figure blurry: k1 = 2k, k2 = k, springs at l/4 either side of O, A at l/2 from O (read from the scan)."],
    check=[ck("ke/k", "(2+1)/4", 0.75)])

# ================================================================= 19-1c
T1 = 0.5
k4a = 4; k4b = 4 + 4 / 3
T2 = T1 * sqrt(k4a / (4 + 4 / 3))
S["19-1c"] = E("u1-t2", "numerical", R(),
    "Cutting a spring raises its stiffness: stiffness is inversely proportional to length. Find the new period.",
    "A shorter piece of the same spring is stiffer. Two springs on either side of the mass are in parallel.",
    [st("A spring of stiffness $k$ and length $l$: a piece of length $l_1$ has stiffness $k\\,l/l_1$. WHY: the same load stretches fewer coils."),
     st("Case (a): each half has $2k$. Both act on the mass in parallel. WHY: both are stretched or squeezed together.", r"$$k_a=2k+2k=4k$$"),
     st("Case (b): $l/4$ piece has $4k$ and $3l/4$ piece has $\\frac43k$.", r"$$k_b=4k+\tfrac43k=\tfrac{16}3k$$"),
     st("Period $T=2\\pi\\sqrt{m/k}$ so $T\\propto1/\\sqrt k$.", r"$$\frac{T_b}{T_a}=\sqrt{\frac{k_a}{k_b}}=\sqrt{\frac{4}{16/3}}=" + g(sqrt(0.75)) + "$$"),
     st("New period.", r"$$T_b=0.5\times" + g(sqrt(0.75)) + "=" + g(T2) + r"\ \text{s}$$"),
     st("CHECK: stiffer system so shorter period: $0.433<0.5$.")],
    "T_b = %s s." % g(T2), ["stiffness inversely with length", "k_a = 4k, k_b = 16k/3", "T ratio = sqrt(k_a/k_b)", "0.433 s"],
    ["Cut-length rule: half the length means double the stiffness."], "Both springs act in parallel.",
    formulas=[F("Period", r"$$T=2\pi\sqrt{m/k}$$", r"$T$ s; $m$ kg; $k$ N/m")],
    given=[r"$T_a=0.5$ s"], find=[r"$T_b$"],
    check=[ck("ka", "2+2", 4), ck("kb", "4+4/3", 16 / 3), ck("Tb", "0.5*sqrt(4/(4+4/3))", T2)])

# ================================================================= 19-1d
S["19-1d"] = E("u1-t2", "theory", R(),
    "Does the natural frequency of a spring-mass system change on the moon?", "$\\omega_n=\\sqrt{k/m}$ has no $g$ in it.",
    [st("$\\omega_n=\\sqrt{k/m}$. WHY: gravity only shifts the static equilibrium; it does not appear in the equation of motion about equilibrium."),
     st("$k$ and $m$ (mass, not weight) are the same on the moon."),
     st("So the natural frequency stays 10 Hz. Only the static deflection $mg/k$ is smaller on the moon.", r"$$f_n=10\ \text{Hz (unchanged)}$$"),
     st("CHECK: frequency has $k$ and $m$ only; a pendulum would change with $g$ but this does not.")],
    "No change: still 10 Hz.", ["formula without g", "same k and m", "static deflection differs"],
    ["Weight pulls the spring down but the spring still has the same stiffness."], "Say mass, not weight.")

# ================================================================= 19-1e and m26a-2b
mm = 50; kk = 5000
cc = 2 * sqrt(kk * mm); wn = sqrt(kk / mm)
def ratios(cv):
    z = cv / cc
    return z, wn * sqrt(1 - z * z), 2 * pi * z / sqrt(1 - z * z)
z1, wd1, dd1 = ratios(100)
z2, wd2, dd2 = ratios(cc / 2)
S["19-1e"] = E("u1-t3", "numerical", R(),
    "Find $c_c$, then $\\omega_d$ and $\\delta$ for $c=100$ N s/m.", "All three come from $\\zeta=c/c_c$.",
    [st("Given: $m=50$ kg, $k=5000$ N/m, $c=100$ N s/m (handwritten on the paper)."),
     st("(a) Critical damping. WHY: smallest damping for no oscillation.", r"$$c_c=2\sqrt{km}=2\sqrt{5000\times50}=" + g(cc) + r"\ \text{N s/m}$$"),
     st("Natural frequency and damping ratio.", r"$$\omega_n=\sqrt{5000/50}=" + g(wn) + r"\ \text{rad/s},\quad \zeta=\frac{100}{" + g(cc) + "}=" + g(z1) + "$$"),
     st("(b) Damped natural frequency. WHY: damping lowers the frequency slightly.", r"$$\omega_d=\omega_n\sqrt{1-\zeta^2}=" + g(wd1) + r"\ \text{rad/s}\ (" + g(wd1 / 2 / pi) + r"\ \text{Hz})$$"),
     st("(c) Logarithmic decrement.", r"$$\delta=\frac{2\pi\zeta}{\sqrt{1-\zeta^2}}=" + g(dd1) + "$$"),
     st("CHECK: $\\zeta<1$, $\\omega_d<\\omega_n$, and $\\delta\\approx2\\pi\\zeta=" + g(2 * pi * z1) + "$ for small $\\zeta$.")],
    "c_c = %s N s/m; omega_d = %s rad/s; delta = %s." % (g(cc), g(wd1), g(dd1)), ["c_c", "zeta", "omega_d", "delta"],
    ["Light damping (10 percent): frequency drops only half a percent."], "Mention c = 100 is read from the handwritten note.",
    formulas=[F_zeta, F_wd, F_ld], given=[r"$m=50$ kg", r"$k=5000$ N/m", r"$c=100$ N s/m"], find=[r"$c_c$", r"$\omega_d$", r"$\delta$"],
    assumptions=["The printed value of c is missing; the handwritten c = 100 N s/m is used."],
    check=[ck("cc", "2*sqrt(5000*50)", cc), ck("wd", "sqrt(5000/50)*sqrt(1-0.1**2)", wd1), ck("delta", "2*pi*0.1/sqrt(1-0.1**2)", dd1)])
S["m26a-2b"] = E("u1-t3", "numerical", R("concept", "19-1e", "Same system; here $c=c_c/2$ instead of 100 N s/m."),
    "Find $c_c$, then $\\omega_d$ and $\\delta$ when $c=c_c/2$.", "$c=c_c/2$ means $\\zeta=0.5$ exactly.",
    [st("Given: $m=50$ kg, $k=5000$ N/m."),
     st("(i) Critical damping.", r"$$c_c=2\sqrt{km}=" + g(cc) + r"\ \text{N s/m}$$"),
     st("(ii) $c=c_c/2=" + g(cc / 2) + "$ N s/m so $\\zeta=0.5$. WHY: $\\zeta=c/c_c$.",
        r"$$\omega_d=\omega_n\sqrt{1-\zeta^2}=" + g(wn) + r"\sqrt{1-0.25}=" + g(wd2) + r"\ \text{rad/s}\ (" + g(wd2 / 2 / pi) + r"\ \text{Hz})$$"),
     st("(iii) Logarithmic decrement.", r"$$\delta=\frac{2\pi(0.5)}{\sqrt{1-0.25}}=" + g(dd2) + "$$"),
     st("CHECK: $\\omega_d=0.866\\omega_n$, as $\\sqrt{0.75}=0.866$. $e^{\\delta}=" + g(exp(dd2)) + "$ so each peak is about 1/37 of the last.")],
    "c_c = %s N s/m; omega_d = %s rad/s (%s Hz); delta = %s." % (g(cc), g(wd2), g(wd2 / 2 / pi), g(dd2)),
    ["c_c", "zeta = 0.5", "omega_d", "delta"], ["With half critical damping the peaks fall very fast."], "State zeta = 0.5 first.",
    formulas=[F_zeta, F_wd, F_ld], given=[r"$m=50$ kg", r"$k=5000$ N/m", r"$c=c_c/2$"], find=[r"$c_c$", r"$\omega_d$", r"$\delta$"],
    check=[ck("cc", "2*sqrt(5000*50)", cc), ck("wd", "10*sqrt(1-0.25)", wd2), ck("delta", "2*pi*0.5/sqrt(0.75)", dd2)])

# ================================================================= 18-1b
dl = 2 * log(4)
z = dl / sqrt(4 * pi ** 2 + dl ** 2)
wd = 2 * pi / 2
wn = wd / sqrt(1 - z * z)
kk = 200 * wn ** 2
cv = 2 * z * 200 * wn
S["18-1b"] = E("u1-t3", "numerical", R("concept", "25-1c", "Design version: find $c$ and $k$ from required decay and period."),
    "Choose $k$ and $c$ of the shock absorber so that the damped period is 2 s and amplitude falls to one quarter in half a cycle.",
    "Half a cycle shrinks the amplitude by 4. A full cycle shrinks it by $4^2=16$. That fixes $\\delta$, then $\\zeta$, then $\\omega_n$ from the damped period.",
    [st("Given: $m=200$ kg, $T_d=2$ s, $x_{1.5}=x_1/4$."),
     st("Log decrement per full cycle. WHY: the decay factor in half a cycle is 4, so in a full cycle $4\\times4=16$.", r"$$\delta=\ln\frac{x_1}{x_2}=\ln16=2\ln4=" + g(dl) + "$$"),
     st("Damping ratio.", r"$$\zeta=\frac{\delta}{\sqrt{4\pi^2+\delta^2}}=" + g(z) + "$$"),
     st("Damped frequency from the period. WHY: $\\omega_d=2\\pi/T_d$.", r"$$\omega_d=\frac{2\pi}{2}=" + g(wd) + r"\ \text{rad/s}$$"),
     st("Natural frequency. WHY: $\\omega_d=\\omega_n\\sqrt{1-\\zeta^2}$.", r"$$\omega_n=\frac{\omega_d}{\sqrt{1-\zeta^2}}=" + g(wn) + r"\ \text{rad/s}$$"),
     st("Stiffness. WHY: $\\omega_n^2=k/m$.", r"$$k=m\omega_n^2=200\times" + g(wn ** 2) + "=" + g(kk) + r"\ \text{N/m}$$"),
     st("Damping coefficient. WHY: $c=\\zeta c_c=2\\zeta m\\omega_n$.", r"$$c=2\zeta m\omega_n=2\times" + g(z) + r"\times200\times" + g(wn) + "=" + g(cv) + r"\ \text{N s/m}$$"),
     st("CHECK: put back $2\\pi\\zeta/\\sqrt{1-\\zeta^2}=" + g(2 * pi * z / sqrt(1 - z * z)) + "=\\delta$ and $\\omega_n\\sqrt{1-\\zeta^2}=" + g(wn * sqrt(1 - z * z)) + "=\\pi$.")],
    "k = %s N/m; c = %s N s/m (zeta = %s)." % (g(kk), g(cv), g(z)), ["delta = 2 ln 4", "zeta", "omega_d = pi", "omega_n", "k", "c"],
    ["The factor 4 is per half cycle, so use 16 per cycle."], "Do not take ln 4 as the log decrement.",
    formulas=[F_ld, F_zeta, F_wd, F("Stiffness and damping", r"$$k=m\omega_n^2,\quad c=2\zeta m\omega_n$$", r"$m$ kg; $\omega_n$ rad/s")],
    given=[r"$m=200$ kg", r"$T_d=2$ s", r"$x_{1.5}=x_1/4$"], find=["k", "c"],
    assumptions=["The system is the single shock absorber with total stiffness k and damping c; the half-cycle amplitude ratio of 4 means 16 per full cycle."],
    check=[ck("delta", "2*log(4)", dl), ck("zeta", "2*log(4)/sqrt(4*pi**2+(2*log(4))**2)", z), ck("wn", "pi/sqrt(1-0.4037127519**2)", wn),
           ck("k", "200*(pi/sqrt(1-0.4037127519**2))**2", kk), ck("c", "2*0.4037127519*200*(pi/sqrt(1-0.4037127519**2))", cv)])

# ================================================================= 18-1c
Js = pi * (0.05 ** 4 - 0.04 ** 4) / 32
Jb = pi * (0.04 ** 4 - 0.03 ** 4) / 32
ks = 80e9 * Js / 2; kb = 40e9 * Jb / 2
kt = ks + kb
wn = sqrt(kt / 1); T = 2 * pi / wn
S["18-1c"] = E("u1-t2", "numerical", R(),
    "A hollow shaft made of two bonded layers twists as one. Add the layer stiffnesses and find the time period.",
    "Both layers twist through the same angle, so their torsional stiffnesses add (parallel). Each layer's $J$ is a hollow-section polar moment.",
    [st("Given: $L=2$ m, ring $J=1$ kg m$^2$. Brass: $d_i=3$ cm, $d_o=4$ cm, $G_b=40$ GPa. Steel: $d_i=4$ cm, $d_o=5$ cm, $G_s=80$ GPa."),
     st("Polar moment of each layer. WHY: hollow circle = outer minus inner.",
        r"$$I_{p,s}=\frac{\pi(0.05^4-0.04^4)}{32}=" + ("%.4e" % Js) + r"\ \text{m}^4,\quad I_{p,b}=\frac{\pi(0.04^4-0.03^4)}{32}=" + ("%.4e" % Jb) + r"\ \text{m}^4$$"),
     st("Layer stiffness. WHY: $k=GI_p/L$ for each layer.", r"$$k_s=\frac{80\times10^9\times" + ("%.4e" % Js) + r"}{2}=" + g(ks) + r",\quad k_b=\frac{40\times10^9\times" + ("%.4e" % Jb) + r"}{2}=" + g(kb) + r"\ \text{N m/rad}$$"),
     st("Total stiffness. WHY: same twist, torques add (parallel).", r"$$k_t=k_s+k_b=" + g(kt) + r"\ \text{N m/rad}$$"),
     st("Natural frequency and period. WHY: $J\\ddot\\theta+k_t\\theta=0$.", r"$$\omega_n=\sqrt{\frac{k_t}{J}}=" + g(wn) + r"\ \text{rad/s},\quad T=\frac{2\pi}{\omega_n}=" + g(T) + r"\ \text{s}$$"),
     st("CHECK: steel carries most of the stiffness (" + g(ks / kt * 100) + " percent); $T=1/f$ with $f=" + g(wn / 2 / pi) + "$ Hz.")],
    "k_t = %s N m/rad; T = %s s." % (g(kt), g(T)), ["J of each layer", "k = G J / L", "parallel sum", "T = 2 pi / omega_n"],
    ["A composite shaft is like two shafts twisted together, so the stiffnesses add."], "Do not add the diameters or the G values.",
    formulas=[F("Hollow shaft", r"$$I_p=\frac{\pi(d_o^4-d_i^4)}{32},\quad k=\frac{GI_p}{L}$$", r"$d_o,d_i$ outer and inner diameters, m; $G$ Pa; $L$ m"), F("Parallel torsion", r"$$k_t=k_s+k_b$$", r"")],
    given=[r"$L=2$ m", r"$J=1$ kg m$^2$", r"steel $G=80$ GPa, 4 to 5 cm", r"brass $G=40$ GPa, 3 to 4 cm"], find=[r"$k_t$", "T"],
    assumptions=["G and diameters are the handwritten values on the paper; the brass tube is the inner layer and the steel tube is bonded around it, so both twist through the same angle."],
    check=[ck("Js", "pi*(0.05**4-0.04**4)/32", Js, Js * 1e-3), ck("ks", "80e9*(pi*(0.05**4-0.04**4)/32)/2", ks), ck("kb", "40e9*(pi*(0.04**4-0.03**4)/32)/2", kb),
           ck("kt", "80e9*(pi*(0.05**4-0.04**4)/32)/2+40e9*(pi*(0.04**4-0.03**4)/32)/2", kt), ck("T", "2*pi/sqrt(17926.713)", T)])

# ================================================================= m26a-1a
T0 = 0.21
Ta = T0 / sqrt(1.5); Tb = T0 / sqrt(0.5)
S["m26a-1a"] = E("u1-t2", "numerical", R(),
    "Period changes with stiffness as $T\\propto1/\\sqrt k$. Find it for $1.5k$ and $0.5k$.", "$T=2\\pi\\sqrt{m/k}$ with the same mass.",
    [st("Given: $T_0=0.21$ s. WHY: $T=2\\pi\\sqrt{m/k}$, $m$ unchanged so $T_2/T_1=\\sqrt{k_1/k_2}$."),
     st("(i) $k$ increased by 50 percent: $k_2=1.5k$.", r"$$T=T_0\sqrt{\frac{k}{1.5k}}=0.21\times" + g(1 / sqrt(1.5)) + "=" + g(Ta) + r"\ \text{s}$$"),
     st("(ii) $k$ decreased by 50 percent: $k_2=0.5k$.", r"$$T=0.21\sqrt{\frac{1}{0.5}}=0.21\times" + g(sqrt(2)) + "=" + g(Tb) + r"\ \text{s}$$"),
     st("CHECK: stiffer spring gives a shorter period (" + g(Ta) + "<0.21); softer gives longer (" + g(Tb) + ">0.21).")],
    "(i) %s s; (ii) %s s." % (g(Ta), g(Tb)), ["T proportional to 1/sqrt(k)", "0.1715 s", "0.2970 s"],
    ["A stiffer spring snaps back faster."], "Use the ratio, no need for m.",
    formulas=[F("Period", r"$$T=2\pi\sqrt{m/k}$$", r"$T$ s; $m$ kg; $k$ N/m")],
    given=[r"$T_0=0.21$ s"], find=["new period for 1.5k and 0.5k"],
    check=[ck("T 1.5k", "0.21/sqrt(1.5)", Ta), ck("T 0.5k", "0.21/sqrt(0.5)", Tb)])

# ================================================================= m26a-1b
Vm = 10.0; Tp = 2.0; x0 = 2.0
w = 2 * pi / Tp; Xa = Vm / w; v0 = w * sqrt(Xa ** 2 - x0 ** 2); amax = w ** 2 * Xa; phi = asin(x0 / Xa)
S["m26a-1b"] = E("u1-t1", "numerical", R("concept", "24-2a", "Same SHM relations, from different given quantities."),
    "Use the SHM relations $v_{max}=\\omega X$ and $a_{max}=\\omega^2X$ to find amplitude, initial velocity, peak acceleration and phase.",
    "In SHM with $x=X\\sin(\\omega t+\\phi)$, speed and acceleration are $\\omega$ and $\\omega^2$ times $X$ at their peaks.",
    [st("Given: $v_{max}=10$ cm/s, $T=2$ s, $x_0=2$ cm at $t=0$."),
     st("Circular frequency. WHY: $\\omega=2\\pi/T$.", r"$$\omega=\frac{2\pi}{2}=" + g(w) + r"\ \text{rad/s}$$"),
     st("(i) Amplitude. WHY: $v_{max}=\\omega X$.", r"$$X=\frac{v_{max}}{\omega}=\frac{10}{" + g(w) + "}=" + g(Xa) + r"\ \text{cm}$$"),
     st("(ii) Initial velocity. WHY: $v^2=\\omega^2(X^2-x^2)$ from energy.", r"$$v_0=\omega\sqrt{X^2-x_0^2}=" + g(w) + r"\sqrt{" + g(Xa ** 2) + "-4}=" + g(v0) + r"\ \text{cm/s}$$"),
     st("(iii) Maximum acceleration. WHY: differentiate $x$ twice.", r"$$a_{max}=\omega^2X=" + g(w ** 2) + r"\times" + g(Xa) + "=" + g(amax) + r"\ \text{cm/s}^2$$"),
     st("(iv) Phase angle. WHY: $x_0=X\\sin\\phi$ at $t=0$ for $x=X\\sin(\\omega t+\\phi)$.", r"$$\phi=\sin^{-1}\frac{x_0}{X}=\sin^{-1}\frac{2}{" + g(Xa) + "}=" + g(degrees(phi)) + r"^\circ=" + g(phi) + r"\ \text{rad}$$"),
     st("CHECK: $a_{max}=\\omega v_{max}=" + g(w * Vm) + "$, matches; $x_0<X$ as required.")],
    "X = %s cm; v0 = %s cm/s; a_max = %s cm/s^2; phi = %s deg." % (g(Xa), g(v0), g(amax), g(degrees(phi))),
    ["omega = pi", "X = v_max / omega", "v0 = omega sqrt(X^2 - x0^2)", "a_max = omega^2 X", "phi = asin(x0 / X)"],
    ["The mass released at 2 cm still has speed, so it is not at its extreme."], "State the form x = X sin(wt + phi) you use for phi.",
    formulas=[F("SHM", r"$$x=X\sin(\omega t+\phi),\ v^2=\omega^2(X^2-x^2),\ a_{max}=\omega^2X$$", r"$X$ amplitude, cm; $\omega$ rad/s; $\phi$ phase, rad")],
    given=[r"$v_{max}=10$ cm/s", r"$T=2$ s", r"$x_0=2$ cm"], find=["X", r"$v_0$", r"$a_{max}$", r"$\phi$"],
    assumptions=["Printed '10 cm/s' read as the maximum velocity; phase defined for x = X sin(wt + phi); the initial velocity is taken positive (moving away from the centre)."],
    check=[ck("omega", "2*pi/2", w), ck("X", "10/pi", Xa), ck("v0", "pi*sqrt((10/pi)**2-4)", v0), ck("amax", "pi**2*(10/pi)", amax),
           ck("phi deg", "degrees(asin(2/(10/pi)))", degrees(phi))])

# ================================================================= m25a-1
S["m25a-1"] = E("u1-t2", "theory", R("concept", "25-1d", "Lever with spring and mass at different distances, same method."),
    "A rigid bar with a spring at the mid-point and the mass at the end. Find $\\omega_n$.", "Moments about the hinge give the equation of motion directly.",
    [st("Bar massless, hinged at O. Spring $k$ at Q, distance $a$ from O. Mass $m$ at P, distance $2a$ from O. Small $\\theta$."),
     st("Displacements: spring end $a\\theta$, mass $2a\\theta$. WHY: arc = radius x angle."),
     st("Moment equation about O. WHY: Newton for rotation, $J_O\\ddot\\theta=-$ spring moment.", r"$$m(2a)^2\ddot\theta+(ka\theta)a=0\ \Rightarrow\ 4ma^2\ddot\theta+ka^2\theta=0$$"),
     st("Natural frequency.", r"$$\omega_n=\sqrt{\frac{k}{4m}}$$"),
     st("CHECK: equivalent stiffness at P is $k(a/2a)^2=k/4$, same $\\sqrt{k/4m}$. Units: rad/s.")],
    "omega_n = sqrt(k / 4m).", ["displacements", "moment equation", "omega_n = sqrt(k/4m)"],
    ["Spring at half radius counts a quarter."], "The a^2 cancels, so a does not appear.",
    formulas=[F_wn], check=[ck("k=400,m=1", "sqrt(400/(4*1))", 10)])
S["m25a-1"]["kind"] = "mixed"

# ================================================================= m19a-2
lrod = 1.0
wr = sqrt(3 * G_ / (2 * lrod))
S["m19a-2"] = E("u1-t2", "theory", R(),
    "A uniform rod swings about one end (a physical pendulum). Derive $\\omega_n$ from the equation of motion.", "Weight gives a restoring moment about the pivot; the rod's inertia about the end is $ml^2/3$.",
    [st("Let $\\theta$ be the angle from the vertical, $O$ the pivot. The centre of mass is at $l/2$ from O. WHY: uniform rod."),
     st("Moment of inertia about O. WHY: parallel axis theorem: $ml^2/12+m(l/2)^2$.", r"$$I_O=\frac{ml^2}{3}$$"),
     st("Restoring moment of the weight. WHY: weight acts at the centre of mass, arm $\\frac l2\\sin\\theta$.", r"$$-mg\frac l2\sin\theta$$"),
     st("Equation of motion about O, small $\\theta$ ($\\sin\\theta\\approx\\theta$). WHY: gives the standard form $\\ddot\\theta+\\omega_n^2\\theta=0$.", r"$$\frac{ml^2}{3}\ddot\theta+\frac{mgl}{2}\theta=0$$"),
     st("Natural frequency.", r"$$\omega_n=\sqrt{\frac{3g}{2l}},\qquad f_n=\frac1{2\pi}\sqrt{\frac{3g}{2l}},\qquad T=2\pi\sqrt{\frac{2l}{3g}}$$"),
     st("CHECK: same as a simple pendulum of length $\\frac23l$. For $l=1$ m, $\\omega_n=" + g(wr) + "$ rad/s. Mass cancels.")],
    "omega_n = sqrt(3g / 2l); equivalent simple pendulum length 2l/3.", ["I_O = ml^2/3", "restoring moment mg(l/2)theta", "equation of motion", "omega_n"],
    ["The rod swings like a simple pendulum two thirds of its length."], "Say 'small angle' when sin theta = theta.",
    formulas=[F("Physical pendulum", r"$$\omega_n=\sqrt{\frac{mg\,d}{I_O}}$$", r"$d$ distance from pivot to centre of mass, m; $I_O$ inertia about the pivot, kg m$^2$")],
    check=[ck("l=1", "sqrt(3*9.81/(2*1))", wr)])
S["m19a-2"]["kind"] = "mixed"

# ================================================================= m19a-3
f1 = 12; f2 = 10
w1 = 2 * pi * f1; w2 = 2 * pi * f2
M = 2 / ((f1 / f2) ** 2 - 1)
K = M * w1 ** 2
S["m19a-3"] = E("u1-t2", "numerical", R(),
    "Two frequencies with and without a 2 kg extra mass give two equations for $k$ and $M$.", "$\\omega_n^2=k/M$ so the ratio of squared frequencies equals the ratio of masses.",
    [st("Given: $f_1=12$ Hz with mass $M$, $f_2=12-2=10$ Hz with mass $M+2$."),
     st("Both frequencies share the same $k$. WHY: only the mass changed.", r"$$k=M(2\pi f_1)^2=(M+2)(2\pi f_2)^2$$"),
     st("Ratio of masses.", r"$$\frac{M+2}{M}=\left(\frac{f_1}{f_2}\right)^2=\left(\frac{12}{10}\right)^2=1.44$$"),
     st("Solve for $M$.", r"$$M=\frac{2}{1.44-1}=" + g(M) + r"\ \text{kg}$$"),
     st("Then $k$.", r"$$k=M\omega_1^2=" + g(M) + r"\times(2\pi\times12)^2=" + g(K) + r"\ \text{N/m}$$"),
     st("CHECK: $k/(M+2)=" + g(K / (M + 2)) + "=(2\\pi\\times10)^2=" + g(w2 ** 2) + "$. Matches.")],
    "M = %s kg; k = %s N/m." % (g(M), g(K)), ["k = M w1^2", "mass ratio 1.44", "M = 4.545 kg", "k = 25840 N/m"],
    ["Adding mass lowers the frequency; the drop tells how big M is."], "Convert Hz to rad/s before using k = M w^2.",
    formulas=[F_wn], given=[r"$f_1=12$ Hz", r"$f_2=10$ Hz", r"$\Delta m=2$ kg"], find=["k", "M"],
    check=[ck("M", "2/((12/10)**2-1)", M), ck("k", "2/((12/10)**2-1)*(2*pi*12)**2", K), ck("back f2", "sqrt(25840.42/(4.5454545+2))/(2*pi)", 10, 0.01)])

# ================================================================= m18a-2
S["m18a-2"] = E("u1-t2", "theory", R("concept", "m19a-2", "Same physical pendulum; here a general body pivoted at distance D from its centre of mass."),
    "A rigid body hung from a pivot at distance $D$ from its centre of mass swings under gravity. Find its frequency.", "Use the moment equation about the pivot. The inertia about the pivot comes from the parallel axis theorem.",
    [st("Let $I_G$ be the moment of inertia about the centre of mass G, $M$ the mass, O the pivot, $OG=D$, $\\theta$ the angle from the vertical."),
     st("Inertia about the pivot. WHY: parallel axis theorem.", r"$$I_O=I_G+MD^2=M(k_G^2+D^2)$$"),
     st("Restoring moment of the weight about O. WHY: weight acts at G with arm $D\\sin\\theta$.", r"$$-MgD\sin\theta\approx-MgD\theta$$"),
     st("Equation of motion for small $\\theta$.", r"$$I_O\ddot\theta+MgD\theta=0$$"),
     st("Natural frequency.", r"$$\omega_n=\sqrt{\frac{MgD}{I_O}}=\sqrt{\frac{gD}{k_G^2+D^2}},\qquad f_n=\frac{\omega_n}{2\pi}$$"),
     st("CHECK: simple pendulum ($k_G=0$, all mass at G): $\\omega_n=\\sqrt{g/D}$. A uniform rod pivoted at its end ($k_G^2=l^2/12$, $D=l/2$) gives $\\sqrt{3g/2l}$, as in m19a-2.")],
    "omega_n = sqrt(M g D / I_O) = sqrt(g D / (k_G^2 + D^2)).", ["parallel axis", "moment equation", "omega_n"],
    ["The mass cancels, so heavy and light bodies of the same shape swing at the same rate."], "Draw the body with O and G. State I_G is the inertia about the centre of mass.",
    formulas=[F("Compound pendulum", r"$$\omega_n=\sqrt{\frac{MgD}{I_G+MD^2}}$$", r"$M$ kg; $g$ m/s$^2$; $D$ pivot to centre of mass, m; $I_G$ inertia about G, kg m$^2$")],
    assumptions=["Moment of inertia about G is not given, so it is kept as I_G (or radius of gyration k_G)."],
    check=[ck("rod l=1", "sqrt(9.81*0.5/((1/12)+0.25))", sqrt(9.81 * 0.5 / (1 / 12 + 0.25))), ck("simple D=1", "sqrt(9.81*1/(0+1))", sqrt(9.81))])
S["m18a-2"]["kind"] = "mixed"

# ================================================================= m18a-3
S["m18a-3"] = E("u1-t3", "theory", R(),
    "Define logarithmic decrement and derive $\\delta=2\\pi\\zeta/\\sqrt{1-\\zeta^2}$.", "Under-damped peaks form a geometric series; the decrement is the log of the ratio.",
    [st("Definition: logarithmic decrement is the natural logarithm of the ratio of two successive peak amplitudes of free damped vibration.", r"$$\delta=\ln\frac{x_1}{x_2}$$"),
     st("Under-damped motion (WHY: $\\zeta<1$ gives oscillation).", r"$$x=Xe^{-\zeta\omega_nt}\sin(\omega_dt+\phi)$$"),
     st("Successive peaks are one damped period apart, $\\tau_d=2\\pi/\\omega_d$. The sine factor is the same, so the ratio is the exponential factor alone.", r"$$\frac{x_1}{x_2}=\frac{e^{-\zeta\omega_nt_1}}{e^{-\zeta\omega_n(t_1+\tau_d)}}=e^{\zeta\omega_n\tau_d}$$"),
     st("Take the log.", r"$$\delta=\zeta\omega_n\tau_d=\zeta\omega_n\frac{2\pi}{\omega_n\sqrt{1-\zeta^2}}=\frac{2\pi\zeta}{\sqrt{1-\zeta^2}}$$"),
     st("For small $\\zeta$ ($\\zeta<0.2$): $\\delta\\approx2\\pi\\zeta$. Inverse relation: $\\zeta=\\delta/\\sqrt{4\\pi^2+\\delta^2}$."),
     st("Over $n$ cycles: $\\delta=\\frac1n\\ln\\frac{x_0}{x_n}$. WHY: measuring over many cycles reduces reading error."),
     st("CHECK: $\\zeta=0$ gives $\\delta=0$ (no decay). $\\delta$ has no unit.")],
    "delta = ln(x1/x2) = 2 pi zeta / sqrt(1 - zeta^2) ~ 2 pi zeta.", ["definition", "x = X e^(-zeta wn t) sin", "ratio = e^(zeta wn tau_d)", "final formula", "small zeta form"],
    ["The decrement is the decay per cycle in log form, a direct measure of the damping."], "Write x = X e^(-zeta wn t) sin(wd t + phi) at the start.",
    formulas=[F_ld], check=[ck("zeta=0.1", "2*pi*0.1/sqrt(1-0.01)", 2 * pi * 0.1 / sqrt(0.99)), ck("approx", "2*pi*0.1", 2 * pi * 0.1, 0.03)])
S["m18a-3"]["kind"] = "mixed"
S["m18a-3"]["check"][1]["tol"] = 0.03

_fh = {"24-1a": "Wall, two springs k/2 in parallel, then spring k in series, then mass m.",
       "24-1e": "L-shaped arm pivoted at O, m2 with k2 at a, k3 at b, m1 with k1 at c.",
       "19-1b": "Bar hinged at O, force F and x at A, springs k2 and k1 at l/4 either side of O.",
       "m25a-1": "Bar OP hinged at O, spring k at Q (distance a), mass m at P (distance 2a).",
       "m19a-2": "Uniform rod length l hung from one end O, angle theta from the vertical, weight mg at l/2.",
       "m18a-2": "Body pivoted at O, centre of mass G at distance D below O, angle theta.",
       "m18a-3": "Decaying x(t) curve with peaks x1 and x2 one damped period apart."}
for _k, _v in _fh.items():
    S[_k]["solution"]["figureHint"] = _v
with open(os.path.join(OUT, "pyq-solutions.json"), "w", encoding="utf8") as f:
    json.dump(S, f, ensure_ascii=False, indent=1)
print("pyq entries", len(S))

# ---- part 2 of gen_u1.py: unit.json and topic files (executed from gen_u1.py)

def FM(i, name, latex, when, syms, cond="", mistakes=None):
    return {"id": i, "name": name, "latex": latex,
            "symbols": [{"sym": a, "meaning": b, "unit": c} for a, b, c in syms],
            "when": when, "conditions": cond, "mistakes": mistakes or []}


def poly(pts, stroke="#1a3a8a", w=2):
    return '<polyline fill="none" stroke="%s" stroke-width="%d" points="%s"/>' % (stroke, w, " ".join("%.1f,%.1f" % p for p in pts))


# ---------------- figures
def svg_beats():
    pts = []; env1 = []; env2 = []
    for i in range(0, 601):
        t = i / 600
        y = cos(2 * pi * 22 * t) * cos(2 * pi * 2 * t)
        pts.append((20 + 600 * t, 100 - 70 * y))
        env1.append((20 + 600 * t, 100 - 70 * abs(cos(2 * pi * 2 * t))))
        env2.append((20 + 600 * t, 100 + 70 * abs(cos(2 * pi * 2 * t))))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 220" font-family="Arial" font-size="13"><rect width="660" height="220" fill="#fff"/>'
            '<text x="330" y="18" text-anchor="middle" font-weight="bold">Beating: sum of two close frequencies</text>'
            + poly(pts) + poly(env1, "#c00", 1) + poly(env2, "#c00", 1) +
            '<line x1="20" y1="100" x2="620" y2="100" stroke="#999"/><text x="330" y="205" text-anchor="middle">time t (red dotted envelope: 2X cos((w2-w1)t/2); one beat period between two swells)</text></svg>')


def svg_smd():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 260" font-family="Arial" font-size="13"><rect width="520" height="260" fill="#fff"/>'
            '<text x="260" y="18" text-anchor="middle" font-weight="bold">Spring-mass system and its equivalent</text>'
            '<line x1="40" y1="40" x2="200" y2="40" stroke="#000" stroke-width="3"/>'
            '<polyline fill="none" stroke="#000" stroke-width="2" points="120,40 120,60 108,70 132,86 108,102 132,118 108,134 132,150 120,158 120,170"/>'
            '<rect x="90" y="170" width="60" height="40" fill="#cde"/><text x="120" y="195" text-anchor="middle">m</text>'
            '<text x="150" y="105">k</text><text x="120" y="235" text-anchor="middle">x(t): m x\'\' + k x = 0</text>'
            '<text x="360" y="60" text-anchor="middle">parallel: k = k1 + k2</text>'
            '<polyline fill="none" stroke="#000" stroke-width="2" points="280,80 300,80 306,70 316,90 326,70 336,90 342,80 380,80"/>'
            '<polyline fill="none" stroke="#000" stroke-width="2" points="280,115 300,115 306,105 316,125 326,105 336,125 342,115 380,115"/>'
            '<text x="360" y="155" text-anchor="middle">series: 1/k = 1/k1 + 1/k2</text>'
            '<polyline fill="none" stroke="#000" stroke-width="2" points="260,185 275,185 280,175 288,195 296,175 304,195 310,185 330,185 335,175 343,195 351,175 359,195 365,185 380,185"/>'
            '<text x="360" y="230" text-anchor="middle">w_n = sqrt(k_eq / m_eq)</text></svg>')


def svg_damping():
    pc = []; pu = []; po = []; env = []
    z = 0.15; wn = 2 * pi * 1.5
    wd = wn * sqrt(1 - z * z)
    for i in range(0, 501):
        t = i / 500 * 3
        pu.append((30 + 190 * t, 130 - 80 * exp(-z * wn * t) * cos(wd * t)))
        env.append((30 + 190 * t, 130 - 80 * exp(-z * wn * t)))
        pc.append((30 + 190 * t, 130 - 80 * (1 + wn * t) * exp(-wn * t)))
        po.append((30 + 190 * t, 130 - 80 * (1.4 * exp(-1.2 * wn * t) - 0.4 * exp(-5 * wn * t))))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 230" font-family="Arial" font-size="13"><rect width="620" height="230" fill="#fff"/>'
            '<text x="310" y="18" text-anchor="middle" font-weight="bold">Free motion for different damping ratios</text>'
            '<line x1="30" y1="130" x2="610" y2="130" stroke="#999"/>' + poly(pu) + poly(env, "#c00", 1) + poly(pc, "#080") + poly(po, "#a60") +
            '<text x="400" y="45" fill="#1a3a8a">under-damped (zeta&lt;1), red = envelope</text><text x="400" y="62" fill="#080">critical (zeta=1)</text>'
            '<text x="400" y="79" fill="#a60">over-damped (zeta&gt;1)</text><text x="320" y="215" text-anchor="middle">time t</text></svg>')


def fig(i, svg, alt, cap, expl):
    return {"id": i, "kind": "svg", "svg": svg, "alt": alt, "caption": cap, "explain": expl, "source": "own drawing"}


def mcq(i, q, opts, ans, why):
    return {"id": i, "marks": 1, "q": q, "options": opts, "answer": ans, "why": why}


def sh(i, marks, q, a):
    return {"id": i, "marks": marks, "q": q, "a": a}


# ---------------- topic 1
t1 = {
    "id": "u1-t1", "unit": "u1", "order": 1, "title": "Harmonic motion, beats and Fourier analysis", "priority": "medium",
    "intro": {"what": "Simple harmonic motion (SHM) is motion like $x=X\\sin\\omega t$. Peak speed is $\\omega X$ and peak acceleration is $\\omega^2X$. Two close frequencies added give beats. Any periodic motion can be written as a sum of harmonics (Fourier series).",
              "why": "This topic gives the 2-mark questions (beats, SHM numbers) and the base for everything else in the unit.",
              "learn": ["read $\\omega$, $T$, $f$ and amplitude from $x(t)$", "use $v_{max}=\\omega X$, $a_{max}=\\omega^2X$", "explain beats and write $f_b=|f_2-f_1|$", "state the Fourier series idea in 3 lines"]},
    "beginner": [
        {"h": "What harmonic motion looks like", "body": ["Take a point moving round a circle at steady speed. Its shadow on a straight line moves in SHM. If the circle has radius $X$ and turns at $\\omega$ rad/s, the shadow is $x=X\\sin\\omega t$.", "$\\omega$ is in rad/s. The time for one turn is the period $T=2\\pi/\\omega$ in seconds. The number of turns each second is $f=1/T$ in Hz. So $\\omega=2\\pi f$."]},
        {"h": "Velocity and acceleration", "body": ["Differentiate $x=X\\sin\\omega t$: $v=\\omega X\\cos\\omega t$ and $a=-\\omega^2X\\sin\\omega t=-\\omega^2x$. Velocity leads displacement by 90 degrees, acceleration is opposite to displacement (180 degrees).", "Largest values: $x_{max}=X$, $v_{max}=\\omega X$, $a_{max}=\\omega^2X$. Also $v^2=\\omega^2(X^2-x^2)$."]},
        {"h": "Beats", "body": ["Add two waves of nearly the same frequency. At times they add up (loud) and at times they cancel (quiet). The loud-quiet cycle is a beat.", "The beat frequency is $f_b=|f_2-f_1|$. If a 256 Hz fork and a 260 Hz fork sound together you hear 4 beats each second."]},
        {"h": "Non-harmonic periodic motion", "body": ["A periodic motion that repeats but is not a pure sine (a saw-tooth, a square wave) is a sum of harmonics: $x(t)=\\frac{a_0}{2}+\\sum(a_n\\cos n\\omega t+b_n\\sin n\\omega t)$. This is the Fourier series.", "The coefficients are found by integrating over one period. Harmonic analysis means finding these coefficients. Each harmonic is a separate SHM, so vibration of any periodic force can be handled one harmonic at a time."]}],
    "figures": [fig("u1-f1", svg_beats(), "Beating waveform with envelope", "Sum of two close frequencies: the amplitude swells and fades.", ["Fast ripples are the mean frequency.", "The red curve is the envelope $2X\\cos((\\omega_2-\\omega_1)t/2)$.", "The gap between two swells is one beat period."])],
    "definitions": {"dense": "SHM is motion whose acceleration is proportional to the displacement and opposite to it, $\\ddot x=-\\omega^2x$. Beating is the periodic swelling of the sum of two harmonic motions of nearby frequency, beat frequency $|f_2-f_1|$. Fourier series expresses a periodic function as a sum of harmonics.",
                    "book": "$x=X\\sin(\\omega t+\\phi)$; $T=2\\pi/\\omega$; $f=1/T$; $f_b=|f_2-f_1|$.", "simple": "A point turning round a circle, seen from the side. Two close notes together give a wobbling loudness.", "real": "A swing, a tuning fork, a guitar being tuned."},
    "formulas": [
        FM("u1-t1-F1", "SHM relations", r"$$x=X\sin(\omega t+\phi),\ v_{max}=\omega X,\ a_{max}=\omega^2X,\ v^2=\omega^2(X^2-x^2)$$", "Any SHM number.", [(r"$X$", "amplitude", "m"), (r"$\omega$", "circular frequency", "rad/s"), (r"$\phi$", "phase", "rad")], "Pure sine motion.", ["using Hz instead of rad/s"]),
        FM("u1-t1-F2", "Period, frequency", r"$$T=\frac{2\pi}\omega,\ f=\frac1T,\ \omega=2\pi f,\ N=\frac{60\omega}{2\pi}\text{ rpm}$$", "Converting between forms.", [(r"$T$", "period", "s"), (r"$f$", "frequency", "Hz")], "", ["forgetting 2 pi"]),
        FM("u1-t1-F3", "Beat frequency", r"$$f_b=|f_2-f_1|$$", "Two close frequencies.", [(r"$f_b$", "beat frequency", "Hz")], "Nearly equal frequencies.", ["adding the frequencies"])],
    "exam": {"two": "Beat frequency and number of beats in a given time; read T, omega, f from x(t); SHM peak velocity or acceleration.",
             "three": "Derive the sum of two close harmonics and name the envelope; state the Fourier series with the coefficient formulas.",
             "seven": "Explain beating with the sum formula and a diagram; or harmonic analysis of a given periodic motion.",
             "mistakes": ["writing f_b as the sum", "mm and m mixed", "rad/s and Hz mixed", "no diagram for beating"]},
    "recall": {"short": [sh("u1-t1-s1", 2, "State the beat frequency of 256 Hz and 260 Hz forks.", "4 Hz, from |260 - 256|."),
                         sh("u1-t1-s2", 2, "What are the peak velocity and acceleration of x = X sin(omega t)?", "omega X and omega^2 X."),
                         sh("u1-t1-s3", 3, "State the Fourier series of a periodic motion.", "x(t) = a0/2 + sum (a_n cos n w t + b_n sin n w t), with the coefficients found by integrating over one period.")],
               "mcq": [mcq("u1-t1-m1", "x = 18 cos 8t. The period is", ["8 s", "0.785 s", "1.273 s", "18 s"], 1, ["8 is omega, not T.", "Correct: 2 pi / 8.", "That is f in Hz.", "18 is the amplitude."]),
                       mcq("u1-t1-m2", "In SHM the acceleration is", ["in phase with displacement", "opposite to displacement", "90 degrees ahead of displacement", "constant"], 1, ["It is out of phase.", "Correct: a = -omega^2 x.", "That is velocity.", "It varies."]),
                       mcq("u1-t1-m3", "Beats come from", ["two equal frequencies", "two very different frequencies", "two close frequencies", "damping"], 2, ["Equal frequencies give no beat.", "Different frequencies give a steady sum, no slow swell.", "Correct.", "Beats are not about damping."])]},
    "summary": {"takeaways": ["x = X sin(wt + phi), T = 2 pi / w, f = 1/T.", "Peak velocity is wX and peak acceleration is w^2 X.", "Acceleration is -w^2 x, always against the displacement.", "Beat frequency = |f2 - f1|; the envelope is 2X cos((w2-w1)t/2).", "Any periodic motion is a sum of harmonics (Fourier series)."],
                "oneMinute": "SHM: x = X sin wt, v = wX cos wt, a = -w^2 x. Beats: f_b = |f2 - f1|. Fourier: periodic = sum of harmonics."},
    "pyqRefs": ["25-1a", "24-1b", "24-2a", "24-2b", "19-1g", "m26a-1b"]}

# ---------------- topic 2
t2 = {
    "id": "u1-t2", "unit": "u1", "order": 2, "title": "Undamped free vibration: natural frequency by equilibrium, energy and Rayleigh methods", "priority": "high",
    "intro": {"what": "A system with one degree of freedom (DOF, one coordinate describes the motion) vibrates freely at its natural frequency $\\omega_n=\\sqrt{k_{eq}/m_{eq}}$. The task is always: find $k_{eq}$ and $m_{eq}$ for the coordinate you pick.",
              "why": "Every year the 7-mark long part and most 3-mark parts are of this kind: levers, pulleys, bars with springs, torsional shafts, spring with mass.",
              "learn": ["write the equation of motion by Newton (equilibrium) or by energy", "combine springs in series and parallel, and refer them across a lever", "torsional systems: $k_t=GI_p/L$, $\\omega_n=\\sqrt{k_t/J}$", "spring-mass correction $m+m_s/3$, and pendulums"]},
    "beginner": [
        {"h": "What natural frequency is", "body": ["If you pull a mass on a spring and let go, it moves back and forth at one fixed rate that depends only on the system. That rate is the natural frequency.", "For a mass $m$ on a spring $k$: $m\\ddot x+kx=0$, so $\\omega_n=\\sqrt{k/m}$ rad/s, $f_n=\\omega_n/2\\pi$ Hz, $T=2\\pi/\\omega_n$. Gravity only shifts the equilibrium, so $g$ is not in $\\omega_n$ (a spring-mass is the same on the moon)."]},
        {"h": "Three ways to get the equation", "body": ["1. Newton: $\\sum F=m\\ddot x$ (or $\\sum M=J\\ddot\\theta$ for rotation), measured from the static equilibrium position.", "2. Energy: total energy is constant, so $T_{max}=U_{max}$ (this is also the Rayleigh method). Write $T=\\tfrac12m_{eq}\\dot q^2$, $U=\\tfrac12k_{eq}q^2$, then $\\omega_n^2=k_{eq}/m_{eq}$.", "3. Equivalent system: refer all springs and masses to one point, then use $\\sqrt{k_{eq}/m_{eq}}$."]},
        {"h": "Equivalent springs", "body": ["Parallel springs (same displacement): add, $k=k_1+k_2$. Series springs (same force): add reciprocals, $1/k=1/k_1+1/k_2$.", "Rigid bar or lever: a spring at distance $s$ from the hinge acts at a point at distance $s_0$ with stiffness $k(s/s_0)^2$. A cut spring: stiffness is inversely proportional to its length. A linear spring acting at radius $R$ gives a torsional stiffness $kR^2$."]},
        {"h": "Torsional systems and stepped shafts", "body": ["A shaft is a torsion spring: $k_t=GI_p/L$, with $I_p=\\pi d^4/32$ for a solid shaft or $\\pi(d_o^4-d_i^4)/32$ for a hollow one. A disc of inertia $J$ on it gives $\\omega_n=\\sqrt{k_t/J}$, with $J=mk_G^2$.", "Shafts in series (same torque): $1/k_t=\\sum1/k_{t,i}$. Layers of one shaft (same twist): $k_t=\\sum k_{t,i}$. A stepped shaft can be replaced by one shaft of equivalent length $L_e=\\sum L_i(I_{p,0}/I_{p,i})$ (reference diameter shaft with the same $G$)."]},
        {"h": "Effect of spring mass and pendulums", "body": ["A spring of mass $m_s$ adds $m_s/3$ to the moving mass (Rayleigh): $\\omega_n=\\sqrt{k/(m+m_s/3)}$.", "Simple pendulum: $\\omega_n=\\sqrt{g/l}$. Physical (compound) pendulum: $\\omega_n=\\sqrt{MgD/I_O}$, $I_O=I_G+MD^2$. Uniform rod hung at one end: $\\sqrt{3g/2l}$."]}],
    "figures": [fig("u1-f2", svg_smd(), "Spring-mass and equivalent springs", "Spring-mass system, springs in parallel and series.", ["Left: one mass on one spring, $m\\ddot x+kx=0$.", "Parallel springs share the displacement and add.", "Series springs share the force and their flexibilities add."])],
    "definitions": {"dense": "Natural frequency is the frequency at which a system vibrates freely after a disturbance, $\\omega_n=\\sqrt{k_{eq}/m_{eq}}$. Rayleigh's method equates maximum kinetic and potential energy of a conservative system.",
                    "book": "$m\\ddot x+kx=0$; $\\omega_n=\\sqrt{k/m}$; $T_{max}=U_{max}$.", "simple": "How fast it swings by itself when you let go.", "real": "A child's swing, a car body on its springs, a guitar string."},
    "formulas": [
        FM("u1-t2-F1", "Natural frequency", r"$$\omega_n=\sqrt{\frac{k_{eq}}{m_{eq}}},\ \ f_n=\frac{\omega_n}{2\pi},\ \ T=\frac{2\pi}{\omega_n}$$", "Any undamped one-DOF system.", [(r"$k_{eq}$", "equivalent stiffness", "N/m or N m/rad"), (r"$m_{eq}$", "equivalent mass or inertia", "kg or kg m^2")], "Small oscillation about equilibrium.", ["mixing rad/s and Hz"]),
        FM("u1-t2-F2", "Parallel and series springs", r"$$k_{par}=\sum k_i,\ \ \frac1{k_{ser}}=\sum\frac1{k_i}$$", "Network of springs.", [(r"$k_i$", "stiffness", "N/m")], "", ["adding series springs directly"]),
        FM("u1-t2-F3", "Torsional shaft", r"$$k_t=\frac{GI_p}{L},\ I_p=\frac{\pi d^4}{32},\ \omega_n=\sqrt{\frac{k_t}J}$$", "Rod and disc.", [(r"$G$", "modulus of rigidity", "Pa"), (r"$L$", "length", "m"), (r"$J$", "disc inertia", "kg m^2")], "", ["d in mm not m", "using d^4/64"]),
        FM("u1-t2-F4", "Rayleigh spring mass", r"$$\omega_n=\sqrt{\frac{k}{m+m_s/3}}$$", "Heavy spring.", [(r"$m_s$", "spring mass", "kg")], "Uniform spring.", ["using full m_s"]),
        FM("u1-t2-F5", "Lever referral", r"$$k_{ref}=k\left(\frac{s}{s_0}\right)^2$$", "Spring on a rigid bar.", [(r"$s$", "distance of the spring from the hinge", "m"), (r"$s_0$", "distance of the point of reference", "m")], "Small rotation.", ["missing the square"]),
        FM("u1-t2-F6", "Compound pendulum", r"$$\omega_n=\sqrt{\frac{MgD}{I_G+MD^2}}$$", "Pendulum with a body.", [(r"$D$", "pivot to centre of mass", "m")], "Small angle.", ["forgetting I_G"])],
    "exam": {"two": "Equivalent spring of a small network and its natural frequency; torsional stiffness and frequency of a rod with a disc.",
             "three": "Series-parallel networks with a lever; frequency with spring mass; cut spring period.",
             "seven": "A lever or stepped pulley or bar with springs: write displacements, T and U, equation of motion, $\\omega_n$ and a CHECK.",
             "mistakes": ["missing the square on lever arm ratios", "mm not changed to m", "series springs added directly", "using the full spring mass instead of m_s/3"]},
    "recall": {"short": [sh("u1-t2-s1", 2, "State the natural frequency of a spring mass system and say whether it changes on the moon.", "sqrt(k/m); no change, g is not in the formula."),
                         sh("u1-t2-s2", 3, "Give the equivalent mass of a spring in a spring-mass system.", "m_s / 3 (Rayleigh), so omega_n = sqrt(k / (m + m_s/3))."),
                         sh("u1-t2-s3", 2, "Equivalent stiffness of two springs in series.", "1/k = 1/k1 + 1/k2, same force through both."),
                         sh("u1-t2-s4", 3, "Write the natural frequency of a disc on a round rod in torsion.", "omega_n = sqrt(k_t / J), k_t = G pi d^4 / (32 L).")],
               "mcq": [mcq("u1-t2-m1", "A spring is cut to half its length. Its stiffness becomes", ["k/2", "k", "2k", "4k"], 2, ["Shorter springs are stiffer.", "It changes.", "Correct: stiffness is inversely proportional to length.", "That is for a quarter."]),
                       mcq("u1-t2-m2", "A spring with k = 100 on a lever arm r, mass at 2r. Equivalent stiffness at the mass is", ["400", "200", "100", "25"], 3, ["The spring is on the shorter arm so it is weaker.", "Not a factor 2.", "That is the spring value.", "Correct: 100 x (1/2)^2 = 25."]),
                       mcq("u1-t2-m3", "Rayleigh's effective mass of a uniform spring is", ["m_s", "m_s/2", "m_s/3", "m_s/4"], 2, ["Not the full mass.", "Not one half.", "Correct.", "Not one quarter."])]},
    "summary": {"takeaways": ["omega_n = sqrt(k_eq / m_eq) for any one-DOF undamped system.", "Parallel springs add; series springs add as reciprocals.", "A lever refers stiffness with the square of the distance ratio.", "Torsion: k_t = G Ip / L; omega_n = sqrt(k_t / J).", "Spring mass adds m_s/3; physical pendulum uses I_O = I_G + M D^2."],
                "oneMinute": "Pick a coordinate. Write T and U in it. omega_n^2 = coefficient of U / coefficient of T. Check: units and a limiting case."},
    "pyqRefs": ["25-1b", "25-1d", "25-1e", "24-1a", "24-1c", "24-1d", "24-1e", "23-1c", "23-1d", "19-1a", "19-1b", "19-1c", "19-1d", "19-1h", "18-1a", "18-1c", "m26a-1a", "m25a-1", "m19a-2", "m19a-3", "m18a-2"]}

# ---------------- topic 3
t3 = {
    "id": "u1-t3", "unit": "u1", "order": 3, "title": "Damped free vibration: viscous, Coulomb and structural damping", "priority": "high",
    "intro": {"what": "Damping takes energy out. With viscous damping ($c\\dot x$) the equation is $m\\ddot x+c\\dot x+kx=0$. Its behaviour is set by the damping ratio $\\zeta=c/c_c$. Under-damped motion decays in a sine times an exponential, and the logarithmic decrement measures the decay.",
              "why": "Every paper has a damping question: define $\\zeta$, classify, log decrement numerical, or a design with period and decay.",
              "learn": ["$\\zeta$, $c_c$ and the three cases", "$\\omega_d$ and the logarithmic decrement", "Coulomb (dry friction) damping: linear decay", "structural (hysteretic) damping in brief"]},
    "beginner": [
        {"h": "Equation and the damping ratio", "body": ["$m\\ddot x+c\\dot x+kx=0$. Try $x=e^{st}$: $ms^2+cs+k=0$, so $s=-\\zeta\\omega_n\\pm\\omega_n\\sqrt{\\zeta^2-1}$.", "Critical damping $c_c=2\\sqrt{km}=2m\\omega_n$. Damping ratio $\\zeta=c/c_c$ (no unit)."]},
        {"h": "Three cases", "body": ["Over-damped $\\zeta>1$: two real roots, slow return, no oscillation. Critically damped $\\zeta=1$: fastest return without overshoot. Under-damped $\\zeta<1$: $x=Xe^{-\\zeta\\omega_nt}\\sin(\\omega_dt+\\phi)$ with $\\omega_d=\\omega_n\\sqrt{1-\\zeta^2}$.", "Applications of critical damping: door closers, instrument pointers, gun recoil, shock absorbers."]},
        {"h": "Logarithmic decrement", "body": ["Successive peaks are $\\tau_d=2\\pi/\\omega_d$ apart, so $x_1/x_2=e^{\\zeta\\omega_n\\tau_d}$ and $\\delta=\\ln(x_1/x_2)=2\\pi\\zeta/\\sqrt{1-\\zeta^2}\\approx2\\pi\\zeta$.", "Over $n$ cycles $\\delta=\\frac1n\\ln(x_0/x_n)$. Use it to find $\\zeta$ from a measured decay, then $c=\\zeta c_c$."]},
        {"h": "Coulomb and structural damping", "body": ["Coulomb damping is dry friction $F=\\mu N$ opposing the motion. The amplitude falls by a fixed amount each half cycle, $4\\mu N/k$ per full cycle (a straight-line envelope), the frequency is unchanged ($\\omega_n=\\sqrt{k/m}$) and the motion stops at a non-zero position when $|x|<\\mu N/k$.", "Structural (hysteretic) damping comes from internal friction in the material. Its force is proportional to displacement and in phase with velocity; the energy lost per cycle is independent of frequency, $\\Delta W=\\pi\\beta kX^2$ (with $\\beta$ the structural damping factor)."]}],
    "figures": [fig("u1-f3", svg_damping(), "Free motion for three damping cases", "Under-, critically and over-damped response.", ["Blue: oscillation inside the red envelope $e^{-\\zeta\\omega_nt}$.", "Green: critical damping, quickest return with no overshoot.", "Orange: over-damped, slow creep back."])],
    "definitions": {"dense": "Damping ratio $\\zeta=c/c_c$; logarithmic decrement $\\delta=\\ln(x_n/x_{n+1})=2\\pi\\zeta/\\sqrt{1-\\zeta^2}$. Under-damped $\\zeta<1$, critical $\\zeta=1$, over-damped $\\zeta>1$.",
                    "book": "$m\\ddot x+c\\dot x+kx=0$; $c_c=2\\sqrt{km}$.", "simple": "How strongly the motion is braked compared with the least brake that stops it swinging.", "real": "Door closer, car shock absorber, galvanometer."},
    "formulas": [
        FM("u1-t3-F1", "Damping ratio, critical damping", r"$$\zeta=\frac{c}{c_c},\ c_c=2\sqrt{km}$$", "Classification.", [(r"$c$", "damping coefficient", "N s/m")], "", ["c_c without the 2"]),
        FM("u1-t3-F2", "Damped frequency", r"$$\omega_d=\omega_n\sqrt{1-\zeta^2}$$", "Under-damped.", [(r"$\omega_d$", "damped natural frequency", "rad/s")], "zeta < 1", ["using omega_n"]),
        FM("u1-t3-F3", "Logarithmic decrement", r"$$\delta=\ln\frac{x_n}{x_{n+1}}=\frac{2\pi\zeta}{\sqrt{1-\zeta^2}},\ \zeta=\frac{\delta}{\sqrt{4\pi^2+\delta^2}}$$", "Decay numericals.", [(r"$\delta$", "logarithmic decrement", "-")], "", ["half cycle taken as full"]),
        FM("u1-t3-F4", "Coulomb damping", r"$$\Delta x_{cycle}=\frac{4\mu N}{k},\ \omega_n=\sqrt{k/m}$$", "Dry friction.", [(r"$\mu$", "friction coefficient", "-"), (r"$N$", "normal force", "N")], "", ["thinking the decay is exponential"])],
    "exam": {"two": "Define damping ratio and classify; applications of critical damping; compute c_c, omega_d, delta.",
             "three": "Log decrement from a peak ratio then c; amplitude after n cycles.",
             "seven": "Design with a period and a decay (find k and c), or derive delta = 2 pi zeta / sqrt(1 - zeta^2).",
             "mistakes": ["using half-cycle ratio as the full cycle", "c_c = 2 k m", "omega_d with no sqrt", "no check zeta < 1"]},
    "recall": {"short": [sh("u1-t3-s1", 2, "Define the damping ratio.", "zeta = c / c_c, the actual damping over critical damping."),
                         sh("u1-t3-s2", 2, "Name two uses of critical damping.", "Door closers and instrument pointers."),
                         sh("u1-t3-s3", 3, "State the logarithmic decrement and its small zeta form.", "delta = ln(x1/x2) = 2 pi zeta / sqrt(1 - zeta^2), about 2 pi zeta."),
                         sh("u1-t3-s4", 3, "How does Coulomb damping differ from viscous damping?", "Amplitude falls linearly, 4 mu N / k per cycle, frequency unchanged, motion stops at a finite position.")],
               "mcq": [mcq("u1-t3-m1", "zeta = 1 means the system is", ["undamped", "under-damped", "critically damped", "over-damped"], 2, ["That is zeta = 0.", "That is zeta < 1.", "Correct.", "That is zeta > 1."]),
                       mcq("u1-t3-m2", "Peaks fall by a ratio 1.5 each cycle, so delta is", ["1.5", "ln 1.5", "e^1.5", "1/1.5"], 1, ["1.5 is the ratio.", "Correct: delta = ln of the ratio.", "That is not the definition.", "Not the log."]),
                       mcq("u1-t3-m3", "The envelope of Coulomb-damped free vibration is", ["exponential", "a straight line", "a parabola", "constant"], 1, ["That is viscous.", "Correct: constant decay per cycle.", "No.", "That is undamped."])]},
    "summary": {"takeaways": ["zeta = c / c_c with c_c = 2 sqrt(km).", "zeta < 1 oscillates at w_d = w_n sqrt(1 - zeta^2); zeta >= 1 does not oscillate.", "delta = ln(x1/x2) = 2 pi zeta / sqrt(1 - zeta^2).", "Amplitude after n cycles: x_n = x_0 e^(-n delta).", "Coulomb damping: straight-line decay, 4 mu N / k per cycle."],
                "oneMinute": "Find zeta from c or from delta. Then c_c, w_d, and amplitude after n cycles = e^(-n delta). Check zeta < 1."},
    "pyqRefs": ["25-1c", "23-1a", "23-1b", "23-1e", "19-1e", "19-1f", "18-1b", "m26a-2b", "m18a-3"]}

# ---------------- unit.json
def NT(i, name, formula, asked, how):
    return {"id": i, "name": name, "formula": formula, "asked": asked, "how": how}


unit = {
    "id": "u1", "no": 1, "title": "SDOF free vibration",
    "syllabus": "Harmonic motion, beats, natural frequency (equilibrium, energy, Rayleigh), equivalent springs and shafts, viscous / Coulomb / structural damping, log decrement",
    "blurb": "A single-DOF system, with or without damping, vibrates at its own natural frequency. Find the equivalent stiffness and mass, then $\\omega_n=\\sqrt{k/m}$; add damping and the decay is measured by the logarithmic decrement.",
    "weight": "Q1 slot: 14 marks (2 + 2 + 3 + a 7-mark long part with OR in 2023-2025 papers)",
    "topicOrder": ["u1-t1", "u1-t2", "u1-t3"],
    "numericalTypes": [
        NT("N1", "Natural frequency of lever, pulley or bar system", r"$\omega_n=\sqrt{k_{eq}/m_{eq}}$ with $T=\tfrac12m_{eq}\dot q^2$, $U=\tfrac12k_{eq}q^2$", ["25-1d", "25-1e", "24-1e", "23-1d", "18-1a", "m25a-1"], "Displacements = distance x theta; write T and U (or the moment equation); omega_n; CHECK a limit."),
        NT("N2", "Equivalent spring (series, parallel, lever, cut spring)", r"$k_{par}=\sum k_i,\ 1/k_{ser}=\sum1/k_i$", ["24-1a", "24-1d", "19-1a", "19-1b", "19-1c", "m26a-1a"], "Name series or parallel for each step, draw the reduced chain, then omega_n."),
        NT("N3", "Torsional rod and disc, composite shaft", r"$k_t=GI_p/L,\ \omega_n=\sqrt{k_t/J}$", ["25-1b", "24-1c", "18-1c"], "I_p in m^4, k_t, J = m k_G^2, omega_n. Layers in parallel, segments in series."),
        NT("N4", "Spring mass and mass change", r"$\omega_n=\sqrt{k/(m+m_s/3)}$, $\omega^2=k/m$", ["23-1c", "19-1h", "m19a-3"], "Write the equation for each case and solve the two equations."),
        NT("N5", "Damped free vibration, log decrement", r"$\delta=\ln(x_n/x_{n+1})=2\pi\zeta/\sqrt{1-\zeta^2}$", ["25-1c", "23-1e", "19-1e", "18-1b", "m26a-2b"], "zeta from delta or c; c_c = 2 sqrt(km); omega_d; amplitude after n cycles is e^(-n delta)."),
        NT("N6", "SHM numbers", r"$v_{max}=\omega X,\ a_{max}=\omega^2X$", ["24-2a", "24-2b", "m26a-1b", "25-1a"], "Convert units first, then omega, then peak values.")],
    "revision": {
        "formulas": [
            {"name": "SHM", "latex": r"$x=X\sin(\omega t+\phi),\ v_{max}=\omega X,\ a_{max}=\omega^2X$", "symbols": "X amplitude m; omega rad/s"},
            {"name": "Natural frequency", "latex": r"$\omega_n=\sqrt{k_{eq}/m_{eq}},\ f_n=\omega_n/2\pi$", "symbols": "k N/m, m kg"},
            {"name": "Torsion", "latex": r"$k_t=GI_p/L,\ I_p=\pi d^4/32,\ \omega_n=\sqrt{k_t/J}$", "symbols": "G Pa, d m, L m, J kg m^2"},
            {"name": "Springs", "latex": r"$k_{par}=\sum k,\ 1/k_{ser}=\sum1/k$", "symbols": "k N/m"},
            {"name": "Spring mass", "latex": r"$m_{eq}=m+m_s/3$", "symbols": "m_s spring mass"},
            {"name": "Damping ratio", "latex": r"$\zeta=c/c_c,\ c_c=2\sqrt{km}$", "symbols": "c N s/m"},
            {"name": "Damped frequency", "latex": r"$\omega_d=\omega_n\sqrt{1-\zeta^2}$", "symbols": "rad/s"},
            {"name": "Log decrement", "latex": r"$\delta=2\pi\zeta/\sqrt{1-\zeta^2}=\ln(x_n/x_{n+1})$", "symbols": "no unit"},
            {"name": "Beat frequency", "latex": r"$f_b=|f_2-f_1|$", "symbols": "Hz"}],
        "definitions": [
            {"term": "Degree of freedom (DOF)", "def": "Number of independent coordinates needed to describe the motion."},
            {"term": "Natural frequency", "def": "Frequency of free vibration of an undamped system, $\\sqrt{k/m}$."},
            {"term": "Damping ratio", "def": "$\\zeta=c/c_c$, actual damping over critical damping."},
            {"term": "Logarithmic decrement", "def": "Natural log of the ratio of successive peak amplitudes."},
            {"term": "Beats", "def": "Periodic swelling of the sum of two harmonic motions of nearby frequency."}],
        "mustDraw": [
            {"title": "Beating with envelope", "hint": "two close waves, the sum, dotted envelope"},
            {"title": "Free vibration for zeta < 1, = 1, > 1", "hint": "x(t) curves, mark the exponential envelope"},
            {"title": "Lever and equivalent system", "hint": "bar, pivot, spring, mass, distances, small angle theta"}],
        "twoMarkers": [
            {"q": "What is the beat frequency?", "a": "|f2 - f1|."},
            {"q": "Natural frequency on the moon?", "a": "Unchanged: sqrt(k/m) has no g."},
            {"q": "Define the damping ratio.", "a": "zeta = c / c_c."},
            {"q": "Name two uses of critical damping.", "a": "Door closers and instrument pointers."},
            {"q": "Effective mass of a spring?", "a": "m_s / 3."}],
        "sevenMarkers": [
            {"title": "Natural frequency of a lever, pulley or bar system", "steps": ["Pick the coordinate theta", "Displacements = distance x theta", "T and U in theta (or moments about the pivot)", "(I + sum m d^2) theta'' + (sum k d^2) theta = 0", "omega_n = sqrt(ratio)", "CHECK: limiting case and units"], "keywords": ["small oscillation", "static equilibrium", "equivalent system"]},
            {"title": "Damped design (find k and c)", "steps": ["delta from the decay ratio", "zeta = delta / sqrt(4 pi^2 + delta^2)", "omega_d = 2 pi / T_d", "omega_n = omega_d / sqrt(1 - zeta^2)", "k = m omega_n^2, c = 2 zeta m omega_n", "CHECK: back-substitute delta"], "keywords": ["log decrement", "critical damping"]},
            {"title": "Derive delta = 2 pi zeta / sqrt(1 - zeta^2)", "steps": ["x = X e^(-zeta wn t) sin(wd t + phi)", "peaks one damped period apart", "x1/x2 = e^(zeta wn tau_d)", "delta = zeta wn 2 pi / wd", "small zeta: 2 pi zeta"], "keywords": ["successive peaks"]}],
        "checklist": ["Units: m not mm; rad/s vs Hz", "Write the equation of motion before the formula", "Draw the system with the distances", "State assumptions: small oscillation, gravity cancels at equilibrium", "End with a CHECK line"]},
    "map": [
        {"h": "Equivalent system and natural frequency", "sub": ["lever, pulley, bar: 25-1d, 25-1e, 24-1e, 23-1d, 18-1a, m25a-1", "springs: 24-1a, 24-1d, 19-1a, 19-1b, 19-1c", "torsion: 25-1b, 24-1c, 18-1c"]},
        {"h": "Damped free vibration", "sub": ["log decrement: 25-1c, 23-1e, 18-1b, m18a-3", "zeta, c_c, omega_d: 19-1e, m26a-2b, 23-1a, 19-1f"]},
        {"h": "SHM and beats", "sub": ["beats: 24-1b, 19-1g, 25-1a", "SHM numbers: 24-2a, 24-2b, m26a-1b"]}]}

for tt, nm in ((t1, "topic-1.json"), (t2, "topic-2.json"), (t3, "topic-3.json")):
    with open(os.path.join(OUT, nm), "w", encoding="utf8") as f:
        json.dump(tt, f, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "unit.json"), "w", encoding="utf8") as f:
    json.dump(unit, f, ensure_ascii=False, indent=1)
print("unit and topics written")
