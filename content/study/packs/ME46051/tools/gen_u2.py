"""ME46051 unit 2 driver: writes units/u2/unit.json, topic-1..4.json and pyq-solutions.json.
Needs gen_u2_sol.py (solutions) and gen_u2_top.py (topics) in the same folder. Run: python -I tools/gen_u2.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_u2_sol as S
import gen_u2_top as T

OUT = os.path.join(os.path.dirname(HERE), "units", "u2")
os.makedirs(OUT, exist_ok=True)


def dump(name, d):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


unit = {
    "id": "u2", "no": 2, "title": "Forced vibration, whirling, measurement",
    "syllabus": "Forced vibration with and without damping, unbalance, transmissibility, support motion, isolation, whirling of shafts and critical speed, vibration measuring instruments",
    "blurb": "A machine pushed by a harmonic force or a moving support: how big the vibration is, how much of it reaches the floor, when a rotating shaft whirls wildly, and how instruments measure it.",
    "weight": "Q2 slot: 14 marks (2 + 2 + 3 + a 7-mark long part with OR in 2023-2025 papers)",
    "topicOrder": ["u2-t1", "u2-t2", "u2-t3", "u2-t4"],
    "numericalTypes": [
        {"id": "N1", "name": "SDOF forced amplitude, resonance, damping ratio (force on the mass)",
         "formula": r"$X=\dfrac{F_0/k}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$, undamped $X=\dfrac{F_0}{|k-m\omega^2|}$",
         "asked": ["25-2d", "24-2c", "24-2e", "23-2d", "19-2a", "18-2b", "18-2c", "m26a-2a", "m25a-3", "m19b-1", "m18b-2"],
         "how": "Convert Hz or rpm to rad/s, springs in parallel add, find omega_n, r and zeta, then X. For two amplitudes divide the equations so F0/k cancels. A negative k - m omega^2 means 180 degrees phase."},
        {"id": "N2", "name": "Support motion and transmissibility (vehicle on a road, isolators)",
         "formula": r"$TR=\dfrac{\sqrt{1+(2\zeta r)^2}}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$, $\omega=\dfrac{2\pi v}{\lambda}$",
         "asked": ["25-2c", "23-2e", "19-2b", "18-2a", "18-3a", "m18b-1"],
         "how": "k to N/m, v to m/s, omega = 2 pi v/lambda, r = omega/omega_n, then X = Y x TR. Critical speed is v = omega_n lambda/(2 pi)."},
        {"id": "N3", "name": "Critical speed and whirl amplitude of a shaft with a disc",
         "formula": r"$\omega_c=\sqrt{k/m}$, $\dfrac{y}{e}=\dfrac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$",
         "asked": ["25-2e", "m25a-2", "18-3c"],
         "how": "I = pi d^4/64, k = 48EI/L^3 (pinned) or 192EI/L^3 (fixed), omega_c = sqrt(k/m), N = 60 omega/(2 pi). Whirl y from r and zeta. Stress from M = F L/4 with F = k y."},
        {"id": "N4", "name": "Seismic instrument (vibration pick-up)",
         "formula": r"$\dfrac{Z}{Y}=\dfrac{r^2}{|1-r^2|}$ (undamped), accelerometer $Z=a/\omega_n^2$",
         "asked": ["18-5a", "m26b-1b"],
         "how": "Find omega_n, r. Y = Z(1 - r^2)/r^2, acceleration = omega^2 Y. Read the question for relative or absolute displacement."},
    ],
    "revision": {
        "formulas": [
            {"name": "Natural frequency", "latex": r"$\omega_n=\sqrt{k/m},\ \ f_n=\omega_n/2\pi$", "symbols": "k N/m, m kg, omega_n rad/s"},
            {"name": "Magnification factor", "latex": r"$M=\dfrac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$", "symbols": "r = omega/omega_n, zeta = c/(2 sqrt(km)); X = (F0/k) M"},
            {"name": "Phase angle", "latex": r"$\tan\phi=\dfrac{2\zeta r}{1-r^2}$", "symbols": "0, 90, 180 degrees below, at and above resonance"},
            {"name": "Peak amplitude", "latex": r"$r=\sqrt{1-2\zeta^2},\ \ X_{max}=\dfrac{F_0/k}{2\zeta\sqrt{1-\zeta^2}}$", "symbols": "zeta below 0.707"},
            {"name": "Undamped amplitude", "latex": r"$X=\dfrac{F_0}{|k-m\omega^2|}$", "symbols": "negative bracket: 180 degrees phase"},
            {"name": "Transmissibility", "latex": r"$TR=\dfrac{\sqrt{1+(2\zeta r)^2}}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$", "symbols": "equals 1 at r = sqrt 2; isolation for r above sqrt 2"},
            {"name": "Road frequency", "latex": r"$\omega=\dfrac{2\pi v}{\lambda},\ \ v_c=\dfrac{\omega_n\lambda}{2\pi}$", "symbols": "v m/s (km/h / 3.6), lambda m"},
            {"name": "Whirl", "latex": r"$\dfrac{y}{e}=\dfrac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$", "symbols": "undamped r^2/(1 - r^2); critical speed sqrt(k/m)"},
            {"name": "Seismic instrument", "latex": r"$\dfrac{Z}{Y}=\dfrac{r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}$", "symbols": "r >> 1 vibrometer, r << 1 accelerometer Z = a/omega_n^2"},
            {"name": "Quality factor", "latex": r"$Q=\dfrac{1}{2\zeta}=\dfrac{\omega_n}{\omega_2-\omega_1}$", "symbols": "half-power frequencies omega_1, omega_2"},
        ],
        "definitions": [
            {"term": "Resonance", "def": "Exciting frequency equals the natural frequency (r = 1): large amplitude, 90 degrees phase."},
            {"term": "Transmissibility", "def": "Ratio of transmitted force (or body motion) to the applied force (or base motion)."},
            {"term": "Critical speed of a shaft", "def": "Shaft speed equal to its bending natural frequency; whirl amplitude is largest."},
            {"term": "Whirling", "def": "Rotation of the bent shaft about the bearing axis."},
            {"term": "Phase reversal", "def": "Above the critical speed the centre of gravity lies between the shaft centre and the bearing axis."},
            {"term": "Quality factor", "def": "Peak amplification Q = 1/(2 zeta)."},
            {"term": "Seismic instrument", "def": "Mass-spring-damper in a case on the body; the relative motion is read."},
            {"term": "Vibrometer / accelerometer", "def": "Seismic instrument used at r >> 1 (reads displacement) / r << 1 (reads acceleration)."},
        ],
        "mustDraw": [
            {"title": "Magnification factor against r for several zeta", "hint": "peak near r = 1, all curves start at 1, fall below 1 after r = 1.4"},
            {"title": "Transmissibility curve", "hint": "all curves cross TR = 1 at r = 1.414; shade the isolation region"},
            {"title": "Whirling disc: O, S, G", "hint": "bearing axis O, shaft centre S at y, centre of gravity G at e beyond S"},
            {"title": "Seismic instrument", "hint": "case on the body, mass m, spring k, damper c, relative motion z"},
        ],
        "twoMarkers": [
            {"q": "Phase angle of an undamped system before, at and after resonance?", "a": "0, 90 and 180 degrees."},
            {"q": "Define quality factor.", "a": "Q = peak amplitude / static deflection = 1/(2 zeta) = omega_n/(omega_2 - omega_1)."},
            {"q": "Give the force transmissibility.", "a": "TR = sqrt(1 + (2 zeta r)^2)/sqrt((1 - r^2)^2 + (2 zeta r)^2)."},
            {"q": "What is phase reversal in whirling?", "a": "Above the critical speed G lies between O and S, 180 degrees change from below."},
            {"q": "When does a seismic instrument read acceleration?", "a": "r much below 1: Z = a/omega_n^2."},
            {"q": "Where is TR = 1 for all damping?", "a": "r = sqrt 2."},
        ],
        "sevenMarkers": [
            {"title": "Peak amplitude of a damped system (24-2d)", "steps": ["X = (F0/k)/sqrt(...)", "minimise D = (1 - r^2)^2 + 4 zeta^2 r^2", "dD/dr = 0 gives r = sqrt(1 - 2 zeta^2)", "X_max = (F0/k)/(2 zeta sqrt(1 - zeta^2))"], "keywords": ["derivative", "sqrt(1 - 2 zeta^2)", "zeta < 0.707"]},
            {"title": "Damped whirl derivation (19-2c)", "steps": ["O, S, G figure", "x and y equations", "complex variable", "R = e r^2/sqrt(...)", "phase and limits"], "keywords": ["eccentricity", "self-centring", "phase reversal"]},
            {"title": "Vehicle on a sine road (23-2e)", "steps": ["k in N/m", "omega_n", "v_c = omega_n lambda/2 pi", "X = Y TR at r = 1", "X at the given speed"], "keywords": ["transmissibility", "critical speed", "2 pi v/lambda"]},
            {"title": "Seismic instrument (m26b-1a)", "steps": ["sketch", "equation for z", "Z/Y and phi", "vibrometer r >> 1", "accelerometer r << 1"], "keywords": ["relative motion", "omega_n", "pick-up"]},
        ],
        "checklist": [
            "Convert Hz, rpm, km/h, kgf and cm first",
            "Springs in parallel: stiffnesses add",
            "Write r and zeta before any amplitude",
            "State the sign (phase) of the response above resonance",
            "Draw the O, S, G or seismic instrument figure in theory questions",
            "Every number with its unit, and a CHECK line at the end",
        ],
    },
    "map": [
        {"h": "Force on the mass, amplitude and damping ratio: 11 times", "sub": ["25-2d, m18b-2: undamped engine on springs", "24-2e, 18-2b: damping ratio from two amplitudes", "24-2d: derive the peak"]},
        {"h": "Support motion and isolation: 6 times", "sub": ["23-2e = 19-2b: vehicle on a sine road", "18-2a: machine on a moving base", "25-2c, 23-2b: force transmissibility"]},
        {"h": "Whirling: 6 times", "sub": ["25-2e, m25a-2: critical speed", "19-2c: derive damped whirl", "23-2a: phase reversal", "18-3c: stress and power"]},
        {"h": "Measuring instruments: 6 times", "sub": ["23-2c, 18-5b, m26b-1a: seismic instrument", "18-5a, m26b-1b: pick-up numericals", "24-3c: sensors"]},
    ],
}

dump("unit.json", unit)
for i, t in enumerate(T.TOPICS, 1):
    dump(f"topic-{i}.json", t)
dump("pyq-solutions.json", S.SOL)
print("wrote", len(S.SOL), "solutions and", len(T.TOPICS), "topics")
