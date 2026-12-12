"""Generator for ME46051 unit u4 (Vibration monitoring and sound fundamentals).
Writes unit.json, topic-1..3.json, pyq-solutions.json into packs/ME46051/units/u4/.
Every number was computed in a scratch python run (see checks)."""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "units", "u4")
os.makedirs(OUT, exist_ok=True)


def S(say, latex=""):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


def F(name, latex, where):
    return {"name": name, "latex": latex, "where": where}


def C(name, py, expect, tol=0.01):
    return {"name": name, "py": py, "expect": expect, "tol": tol}


def rep(t="none", of=None, note=""):
    return {"type": t, "of": of, "note": note}


def sol(asks, steps, answer, checklist, why, terms=None, given=None, find=None, formulas=None,
        assumptions=None, explain=None, examTip="", figureHint=""):
    d = {"asks": asks}
    if terms:
        d["terms"] = terms
    if given:
        d["given"] = given
    if find:
        d["find"] = find
    if formulas:
        d["formulas"] = formulas
    d["why"] = why
    d["steps"] = steps
    d["answer"] = answer
    d["checklist"] = checklist
    if assumptions:
        d["assumptions"] = assumptions
    if explain:
        d["explain"] = explain
    if examTip:
        d["examTip"] = examTip
    if figureHint:
        d["figureHint"] = figureHint
    return d


def T(t, d):
    return {"t": t, "d": d}


# ---------------------------------------------------------------- shared formulas
FL_SPL = F("Sound pressure level", r"$$L_p=10\log_{10}\frac{p^2}{p_0^2}=20\log_{10}\frac{p}{p_0},\quad p_0=20\ \mu\mathrm{Pa}=2\times10^{-5}\ \mathrm{Pa}$$",
           "L_p sound pressure level (dB); p rms sound pressure (Pa); p_0 reference pressure at the threshold of hearing at 1 kHz (Pa)")
FL_SIL = F("Sound intensity level", r"$$L_I=10\log_{10}\frac{I}{I_0},\quad I_0=10^{-12}\ \mathrm{W/m^2}$$",
           "L_I sound intensity level (dB); I intensity, power per unit area (W/m^2); I_0 reference intensity (W/m^2)")
FL_SWL = F("Sound power level", r"$$L_W=10\log_{10}\frac{W}{W_0},\quad W_0=10^{-12}\ \mathrm{W}$$",
           "L_W sound power level (dB); W acoustic power radiated by the source (W); W_0 reference power (W)")
FL_ISL = F("Inverse square law (point source, free field)", r"$$I=\frac{W}{4\pi r^2},\quad L_2=L_1-20\log_{10}\frac{r_2}{r_1}$$",
           "W source power (W); r distance from the source (m); L_1, L_2 levels at r_1 and r_2 (dB)")

# ---------------------------------------------------------------- figures (own SVG)
AX = 'font-family="sans-serif" font-size="11"'


def svg_wrap(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" {AX}>'
            f'<rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>')


def box(x, y, w, h, label, fill="#eef3fb"):
    lines = label.split("|")
    t = "".join(f'<text x="{x+w/2}" y="{y+h/2+4-(len(lines)-1)*7+i*14}" text-anchor="middle">{l}</text>' for i, l in enumerate(lines))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="#345" />{t}'


def arrow(x1, y1, x2, y2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#345" stroke-width="1.5"/>'
            f'<polygon points="{x2},{y2} {x2-7},{y2-4} {x2-7},{y2+4}" fill="#345"/>')


def fig_daq():
    b = ""
    xs = [10, 130, 260, 390, 510, 640]
    labs = ["Machine|(vibrating)", "Transducer|accelerometer|(sensor)", "Signal conditioner|amplifier + filter|(anti-alias LPF)",
            "ADC|sample and hold,|quantiser", "Computer or|FFT analyser", "Display,|storage, report"]
    ws = [100, 105, 110, 100, 105, 100]
    for i in range(6):
        b += box(xs[i], 60, ws[i], 60, labs[i])
        if i < 5:
            b += arrow(xs[i] + ws[i], 90, xs[i + 1], 90)
    b += '<text x="10" y="30" font-size="13" font-weight="bold">Vibration data acquisition system</text>'
    b += '<text x="130" y="150" fill="#555">physical signal to electrical</text><text x="390" y="150" fill="#555">analogue to digital</text><text x="520" y="150" fill="#555">spectrum, trend, decision</text>'
    return svg_wrap(750, 170, b)


def fig_time_freq():
    pts = []
    for i in range(0, 301):
        t = i / 300
        y = 1.0 * math.sin(2 * math.pi * 3 * t) + 0.5 * math.sin(2 * math.pi * 9 * t)
        pts.append(f"{40 + t*300:.1f},{110 - y*45:.1f}")
    b = '<text x="40" y="22" font-weight="bold">Time domain: x(t) vs t</text>'
    b += '<line x1="40" y1="110" x2="345" y2="110" stroke="#999"/><line x1="40" y1="45" x2="40" y2="175" stroke="#999"/>'
    b += f'<polyline fill="none" stroke="#c0392b" stroke-width="1.5" points="{" ".join(pts)}"/>'
    b += '<text x="300" y="195">time t (s)</text><text x="45" y="42">amplitude</text>'
    b += '<text x="420" y="22" font-weight="bold">Frequency domain: X(f) vs f (FFT)</text>'
    b += '<line x1="420" y1="175" x2="735" y2="175" stroke="#999"/><line x1="420" y1="45" x2="420" y2="175" stroke="#999"/>'
    b += '<line x1="480" y1="175" x2="480" y2="65" stroke="#1f6fb2" stroke-width="4"/><line x1="600" y1="175" x2="600" y2="120" stroke="#1f6fb2" stroke-width="4"/>'
    b += '<text x="470" y="60">f1 (1x rpm)</text><text x="585" y="112">f2 (3x rpm)</text><text x="650" y="195">frequency f (Hz)</text><text x="425" y="42">amplitude</text>'
    b += '<text x="40" y="215" fill="#555">Two sine waves added: the waveform hides them, the spectrum shows each as one line.</text>'
    return svg_wrap(750, 230, b)


def fig_inverse_square():
    b = '<text x="20" y="22" font-weight="bold">Point source in a free field: same power through a larger area</text>'
    b += '<circle cx="120" cy="150" r="5" fill="#c0392b"/><text x="105" y="175">source W</text>'
    b += '<circle cx="120" cy="150" r="50" fill="none" stroke="#1f6fb2" stroke-width="1.5"/><circle cx="120" cy="150" r="100" fill="none" stroke="#1f6fb2" stroke-width="1.5"/>'
    b += '<line x1="120" y1="150" x2="170" y2="150" stroke="#345"/><text x="136" y="144">r</text>'
    b += '<line x1="120" y1="150" x2="120" y2="50" stroke="#345" stroke-dasharray="4"/><text x="124" y="95">2r</text>'
    b += '<text x="260" y="80">Area of sphere = 4 pi r^2</text><text x="260" y="105">Double r: area x 4, so I falls to 1/4</text>'
    b += '<text x="260" y="130">I = W / (4 pi r^2), p proportional to 1/r</text><text x="260" y="155" font-weight="bold">Level falls by 20 log 2 = 6.02 dB</text>'
    b += '<text x="260" y="180" fill="#555">per doubling of distance (free field only)</text>'
    return svg_wrap(620, 215, b)


def fig_contours():
    import bisect
    fq = [20, 31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 12500]
    # shape (dB above the 1 kHz value) of the 40 phon curve, read as a sketch from the textbook chart
    shape40 = [59, 44, 26, 15, 8, 3, 0, -1, -4, 13, 15]
    def curve(phon):
        k = 0.55 + 0.45 * min(phon, 100) / 100.0  # curves flatten at high loudness
        k = 1.0 - (phon - 40) * 0.004 if phon >= 40 else 1.0
        return [phon + s * k for s in shape40]
    x0, x1, y0, y1 = 60, 560, 30, 330
    def X(f):
        return x0 + (math.log10(f) - math.log10(20)) / (math.log10(16000) - math.log10(20)) * (x1 - x0)
    def Y(db):
        return y1 - (db + 10) / 140.0 * (y1 - y0)
    b = '<text x="60" y="20" font-weight="bold">Equal loudness contours (sketch, shape only)</text>'
    b += f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#999"/>'
    for f, l in [(20, "20"), (100, "100"), (1000, "1k"), (10000, "10k")]:
        b += f'<line x1="{X(f):.0f}" y1="{y0}" x2="{X(f):.0f}" y2="{y1}" stroke="#ddd"/><text x="{X(f)-6:.0f}" y="{y1+14}">{l}</text>'
    for db in range(0, 121, 20):
        b += f'<line x1="{x0}" y1="{Y(db):.0f}" x2="{x1}" y2="{Y(db):.0f}" stroke="#ddd"/><text x="30" y="{Y(db)+4:.0f}">{db}</text>'
    cols = {0: "#555", 20: "#2a7", 40: "#1f6fb2", 60: "#8a3fb0", 80: "#d68910", 100: "#c0392b"}
    for ph, col in cols.items():
        if ph == 0:
            sh = [75, 59, 32, 15, 5, 1, 0, -2, -6, 11, 14]
            vals = [4 + s for s in sh]
        else:
            vals = curve(ph)
        pts = " ".join(f"{X(f):.1f},{Y(v):.1f}" for f, v in zip(fq, vals))
        b += f'<polyline fill="none" stroke="{col}" stroke-width="1.8" points="{pts}"/>'
        lab = "threshold" if ph == 0 else f"{ph} phon"
        b += f'<text x="{X(1000)+5:.0f}" y="{Y(ph if ph else 4)-4:.0f}" fill="{col}">{lab}</text>' if ph in (0, 40, 80) else ""
    b += f'<text x="{(x0+x1)/2-60:.0f}" y="{y1+32}">frequency f (Hz), log scale</text>'
    b += '<text x="5" y="22" transform="rotate(-90 12 150)" >SPL (dB)</text>'
    b += f'<text x="{X(2800):.0f}" y="{Y(-3):.0f}" fill="#555" font-size="10">dip near 3-4 kHz: ear most sensitive</text>'
    b += f'<text x="{X(22):.0f}" y="{Y(100):.0f}" fill="#555" font-size="10">low f: ear needs far more SPL</text>'
    return svg_wrap(600, 370, b)


def fig_fields():
    b = '<text x="20" y="22" font-weight="bold">SPL against distance from a source in a room</text>'
    x0, y0, x1, y1 = 60, 40, 560, 270
    b += f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#555"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#555"/>'
    b += f'<polyline fill="none" stroke="#c0392b" stroke-width="2.2" points="70,70 100,60 130,85 160,100 190,125 220,150 250,175 280,196 310,208 340,212 560,213"/>'
    b += '<line x1="130" y1="40" x2="130" y2="270" stroke="#999" stroke-dasharray="4"/><line x1="300" y1="40" x2="300" y2="270" stroke="#999" stroke-dasharray="4"/>'
    b += '<text x="70" y="290">NEAR field</text><text x="68" y="304" fill="#555">erratic, no 1/r law</text>'
    b += '<text x="165" y="290">FAR / FREE / DIRECT field</text><text x="165" y="304" fill="#555">-6 dB per doubling of r</text>'
    b += '<text x="350" y="290">REVERBERANT (diffuse) field</text><text x="350" y="304" fill="#555">SPL nearly constant</text>'
    b += '<text x="300" y="36" fill="#555">critical distance</text><text x="14" y="160" transform="rotate(-90 20 160)">SPL (dB)</text>'
    b += '<text x="400" y="140" fill="#555">distance r from source (log scale) to the right</text>'
    return svg_wrap(620, 320, b)


FIGS = {
    "u4-f1": ("svg", fig_daq(), "Block diagram of a vibration data acquisition system",
              "Block diagram: machine, transducer, signal conditioner, ADC, computer or FFT analyser, display and storage. Draw this for the 5 and 7 mark data acquisition questions.",
              ["The transducer (accelerometer) turns vibration into a small electrical signal.",
               "The signal conditioner amplifies it and a low-pass filter removes frequencies above half the sampling rate (anti-aliasing).",
               "The ADC (analogue to digital converter) samples at fs and rounds each sample to a number.",
               "The computer or FFT analyser turns the record into a spectrum, which is displayed and stored."]),
    "u4-f2": ("svg", fig_time_freq(), "Time domain waveform and frequency domain spectrum of the same signal",
              "The same signal in the time domain (left) and in the frequency domain (right, after FFT).",
              ["Left: the sum of a 1x component and a 3x component looks like a messy wave.",
               "Right: the FFT splits it into two lines, one per sine wave, with height equal to amplitude.",
               "Time domain is good for impacts, peaks and crest factor; frequency domain tells which part of the machine is at fault."]),
    "u4-f3": ("svg", fig_inverse_square(), "Inverse square law: spherical spreading from a point source",
              "A point source radiates through spheres of radius r and 2r. The area grows four times, so intensity falls to a quarter.",
              ["The same power W passes through every sphere around the source.",
               "Area of a sphere is 4 pi r^2, so I = W / (4 pi r^2).",
               "Doubling r makes the area 4 times larger, so I falls to I/4 and the level falls by 10 log 4 = 6.02 dB."]),
    "u4-f4": ("svg", fig_contours(), "Equal loudness contours (sketch)",
              "Equal loudness contours: each curve is one phon value, joined through the SPL at 1 kHz equal to that number. Shape is a sketch from the standard chart.",
              ["Each curve joins pure tones that sound equally loud. Its label in phon equals the SPL in dB at 1 kHz.",
               "The lowest curve is the threshold of hearing; the curves are closest at 2 to 5 kHz, where the ear is most sensitive.",
               "At low frequency the curves rise steeply: a 100 Hz tone needs much more SPL than a 1 kHz tone to sound equally loud.",
               "At high loudness the curves flatten, so the ear is less frequency-dependent when the sound is loud."]),
    "u4-f5": ("svg", fig_fields(), "Sound fields: near, far (free, direct) and reverberant",
              "SPL against distance from a source in a room: near field, then the far or free field where SPL falls 6 dB per doubling, then the reverberant field where SPL stays almost constant.",
              ["Very close to the source (near field) SPL jumps about and the 1/r law fails.",
               "Further out the direct sound dominates and SPL falls 6 dB per doubling of distance (free field behaviour).",
               "Beyond the critical distance reflections from walls dominate; the SPL levels off (reverberant field)."]),
}


def figure(fid):
    kind, svg, alt, cap, expl = FIGS[fid]
    return {"id": fid, "kind": kind, "svg": svg, "alt": alt, "caption": cap, "explain": expl}


# ================================================================ PYQ SOLUTIONS
P = {}

# ---------- shared theory step lists
NYQ_STEPS = [
    S("Nyquist (sampling) theorem: to rebuild a signal from its samples without error, the sampling frequency must be at least twice the highest frequency present in the signal.",
      r"$$f_s\ge 2f_{max}$$"),
    S("Here f_s = sampling frequency (samples per second) and f_max = highest frequency of interest. Half of f_s, f_s/2, is the Nyquist (folding) frequency. WHY: a sine needs at least two samples per cycle (one on the rise, one on the fall) to be recognised."),
    S("If f_s < 2 f_max, a high frequency appears as a false low frequency. This error is called aliasing. WHY: samples of a fast wave fall on the same points as a slower wave."),
    S("Cure: pass the signal through an analogue low-pass (anti-aliasing) filter with cut-off about f_max before the ADC, and in practice sample at 2.5 to 2.56 times f_max (not exactly 2), because real filters do not cut off sharply."),
    S("Record length T = N / f_s, time resolution (sampling interval) dt = 1 / f_s, frequency resolution df = 1 / T = f_s / N.",
      r"$$T=\frac{N}{f_s},\quad \Delta t=\frac{1}{f_s},\quad \Delta f=\frac{1}{T}$$"),
]
NYQ_CHECK = "CHECK: f_s at least 2 f_max; aliasing means a false lower frequency; df = 1/T, so a longer record gives finer frequency resolution."

SIG_STEPS = [
    S("Definition: the vibration signature of a machine is its vibration record (time waveform and, mainly, the frequency spectrum) when it runs normally. A healthy-machine signature is stored as the baseline (reference)."),
    S("Principle: every machine part vibrates at its own frequency (for example 1 x rpm for the shaft). A developing fault changes the amplitude or adds new frequency lines, so the signature changes before the machine fails. Machine condition monitoring is comparing today's signature with the baseline."),
    S("Procedure: (1) take baseline readings at fixed bearing points (horizontal, vertical, axial) at known speed and load; (2) repeat at regular intervals; (3) take the FFT of each record; (4) compare spectra and plot the trend of important peaks against time; (5) identify the fault from the frequency; (6) plan the repair before breakdown."),
    S("Frequency clues to the fault (N = running speed in rev/s):"),
    S("Unbalance: large peak at 1 x N, mainly radial.     Misalignment: 2 x N (and 1 x N), high in the axial direction.     Looseness: 1 x N with many harmonics (2x, 3x ...) and sub-harmonics (0.5 x).",
      r"$$f_{unbalance}=1\times N,\quad f_{misalignment}=2\times N$$"),
    S("Gear fault: gear mesh frequency (number of teeth x N) with side bands spaced at N.     Rolling bearing defect: high frequency peaks at the bearing defect frequencies (outer race, inner race, ball) with side bands.     Oil whirl: about 0.42 to 0.48 x N.",
      r"$$f_{gear\ mesh}=Z\times N$$"),
    S("Severity: compare the rms velocity with the zones of ISO 10816 (A good, B acceptable, C unsatisfactory, D danger). Trend rising fast means act now."),
    S("Advantages: no shutdown needed, fault found early, planned maintenance saves cost and prevents accidents. CHECK: baseline taken at healthy state; each fault has its own frequency; trend and severity decide the action."),
]

DEF_SPL = S("Sound pressure level (SPL): ten times the log of the ratio of mean square sound pressure to the reference value, L_p = 20 log10 (p / p0), with p0 = 20 micro-pascal (2 x 10^-5 Pa), the pressure at the threshold of hearing at 1 kHz. Unit: dB (decibel). WHY: the ear senses pressure over a ratio of a million to one, so a log scale is used.",
            r"$$L_p=10\log_{10}\frac{p^2}{p_0^2}=20\log_{10}\frac{p}{p_0}$$")
DEF_SWL = S("Sound power level (SWL): L_W = 10 log10 (W / W0), W = acoustic power radiated by the source in watts, W0 = 10^-12 W. It describes the source itself and does not depend on distance or room. Unit: dB.",
            r"$$L_W=10\log_{10}\frac{W}{W_0},\ W_0=10^{-12}\ \mathrm{W}$$")
DEF_SIL = S("Sound intensity level (SIL): L_I = 10 log10 (I / I0), I = sound power passing through unit area normal to the direction of travel (W/m^2), I0 = 10^-12 W/m^2. Unit: dB. In a free field L_I is nearly equal to L_p because I = p^2/(rho c).",
            r"$$L_I=10\log_{10}\frac{I}{I_0},\ I_0=10^{-12}\ \mathrm{W/m^2}$$")
DEF_ISL = S("Inverse square law: in a free field, the intensity from a point source is inversely proportional to the square of the distance (I = W / 4 pi r^2); sound pressure is inversely proportional to the distance, p proportional to 1/r. Level falls 6 dB for every doubling of distance.",
            r"$$I\propto\frac{1}{r^2},\ p\propto\frac1r,\ \Delta L=-20\log_{10}\frac{r_2}{r_1}$$")
DEF_AUD = S("Audible frequency range: the human ear hears pure tones from about 20 Hz to 20 kHz (20 000 Hz); below is infrasound, above is ultrasound. Most sensitive at 2 to 5 kHz; speech lies in 250 Hz to 4 kHz.")
DEF_THR = S("Threshold of hearing: p = 20 micro-pascal (2 x 10^-5 Pa) at 1 kHz, that is 0 dB. Threshold of pain (sensation of pain): about p = 20 Pa, that is 120 dB. Pressure ratio = 20 / 20e-6 = 10^6, and 20 log10 (10^6) = 120 dB. WHY: 120 dB is where the sound starts to hurt and can damage the ear.",
            r"$$L_p=20\log_{10}\frac{20}{20\times10^{-6}}=120\ \mathrm{dB}$$")
DEF_NEAR = S("Near sound field: the region close to the source (within about a wavelength or the size of the source) where sound pressure and particle velocity are not in phase and SPL changes sharply from point to point. The inverse square law does not hold, so measurements here are avoided.")
DEF_FREE = S("Free sound field: a region with no reflecting surface (open air far from the ground, or an anechoic chamber) where sound spreads freely in all directions, only the direct wave exists, and the inverse square law holds (-6 dB per doubling of distance).")
DEF_REV = S("Reverberant sound field: in an enclosed room with hard walls, the reflected sound is stronger than the direct sound; waves travel in all directions with equal energy (diffuse field), so SPL is nearly the same at all points and does not fall with distance.")
DEF_ANE = S("Anechoic chamber: a room whose walls, floor and ceiling are covered with wedge-shaped sound absorbers (glass wool, foam) that absorb nearly all (more than 99 percent) of the sound, so there are no reflections and a free field is created inside. Used for accurate source power and noise tests.")
DEF_ACC = S("Accelerometer sensitivity: output of the accelerometer per unit acceleration, for example mV/g or pC/g (charge) or mV per (m/s^2). Sensitivity = output / input. A common value is 10 or 100 mV/g.",
            r"$$S_a=\frac{\text{electrical output}}{\text{acceleration}}\ \ (\mathrm{mV/g\ or\ pC/g})$$")
DEF_HAM = S("Impact hammer sensitivity: output voltage of the force transducer in the hammer tip per unit force, in mV/N (or mV/lbf). Used to measure the impact force that excites the structure in modal testing.",
            r"$$S_h=\frac{\text{output voltage}}{\text{impact force}}\ \ (\mathrm{mV/N})$$")

DEF_NOTE = "CHECK: write the symbol, the formula, the reference value and the unit for every level; reference values are 20 micro-pascal, 10^-12 W/m^2 and 10^-12 W."

P["25-4b"] = {
    "topic": "u4-t3", "kind": "numerical",
    "repeat": rep("none", None, "Head question of the phon-to-sone conversion. Loudness doubling per 10 phon is the only fact needed."),
    "solution": sol(
        asks="A tone at 50 phon is the reference. Another sound is four times as loud. Find its loudness in sones and its loudness level in phon.",
        terms=[T("Phon", "Unit of loudness level. A sound is X phon if it is as loud as a 1 kHz tone of X dB SPL."),
               T("Sone", "Unit of loudness. 1 sone = loudness of a 1 kHz tone at 40 dB (40 phon). Loudness doubles for every 10 phon."),
               T("SPL", "Sound pressure level in dB.")],
        given=[r"$L_{N1}=50\ \mathrm{phon}$ at 1 kHz", r"$N_2=4N_1$"],
        find=["loudness N_2 in sones", "loudness level L_N2 in phon"],
        formulas=[F("Phon to sone", r"$$N=2^{(L_N-40)/10}$$", "N loudness (sone); L_N loudness level (phon)"),
                  F("Sone to phon", r"$$L_N=40+10\log_2 N=40+33.22\log_{10}N$$", "N loudness (sone); L_N loudness level (phon)")],
        why="Loudness is how big the sound feels, loudness level is the dB of the equal 1 kHz tone. By definition 40 phon is 1 sone, and every +10 phon doubles the loudness. So 'four times as loud' means two doublings, that is +20 phon.",
        steps=[
            S("Step I: loudness of the first sound. WHY: the sone scale starts at 1 sone for 40 phon and doubles every 10 phon.", r"$$N_1=2^{(50-40)/10}=2^{1}=2\ \mathrm{sone}$$"),
            S("Step II: the second sound is four times as loud. WHY: ratio of loudness is a plain ratio of sones.", r"$$N_2=4N_1=4\times2=8\ \mathrm{sone}$$"),
            S("Step III: loudness level of the second sound. WHY: invert the sone formula, 8 = 2^3 means three doublings from 40 phon.", r"$$L_{N2}=40+10\log_2 8=40+10\times3=70\ \mathrm{phon}$$"),
            S("Step IV: same answer from base-10 log. WHY: log2 N = 3.322 log10 N.", r"$$L_{N2}=40+33.22\log_{10}8=40+33.22(0.9031)=70.0\ \mathrm{phon}$$"),
            S("CHECK: 'four times as loud' = two doublings = 2 x 10 = +20 phon, and 50 + 20 = 70 phon. Sones 2 to 8 is 4 times, correct.")],
        answer=r"$N_2=8$ sone, loudness level $=70$ phon (a rise of 20 phon).",
        checklist=["Formula N = 2^((L_N - 40)/10)", "N1 = 2 sone", "N2 = 8 sone", "L_N2 = 70 phon", "Stating 'each 10 phon doubles the loudness'"],
        assumptions=["The question asks the loudness level 'in sones'. Sones measure loudness and phon measure loudness level, so both are given: 8 sone and 70 phon."],
        explain=["A phon is a dB value at 1 kHz.", "A sone is a count of how loud it feels: 1 sone, 2 sone, 4 sone ...", "Four times as loud is two doublings, so add 10 phon twice."],
        examTip="Write N = 2^((L_N-40)/10) first. The sone and the phon answers both go in the box."),
    "check": [C("N1 sone", "2**((50-40)/10)", 2.0, 1e-9), C("N2 sone", "4*2**((50-40)/10)", 8.0, 1e-9),
              C("LN2 phon log2", "40+10*log(8)/log(2)", 70.0, 1e-6), C("LN2 phon log10", "40+33.22*log10(8)", 70.0, 0.01)],
}

P["25-4c"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("none", None, "Head question for FFT. 24-3a asks the same with 'applications'."),
    "solution": sol(
        asks="Define FFT analysis and say, in three or four points, how it helps in machine health monitoring.",
        terms=[T("FFT", "Fast Fourier Transform: a quick computer method of the DFT (Discrete Fourier Transform)."),
               T("Spectrum", "Graph of vibration amplitude against frequency.")],
        why="A raw vibration record (amplitude against time) mixes the effect of many parts. The FFT splits it into single frequencies, so each peak can be linked to one machine part and one fault.",
        steps=[
            S("FFT (Fast Fourier Transform) is a fast algorithm for the Discrete Fourier Transform. It converts a sampled time-domain signal x(t) into a frequency-domain spectrum X(f), showing amplitude (and phase) at each frequency. WHY: any periodic signal is a sum of sine waves (Fourier)."),
            S("Speed: DFT needs about N^2 operations for N samples; FFT needs only about N log2 N. For N = 1024 this is 1 048 576 against 10 240, about 100 times faster. WHY: it reuses the repeated sine and cosine products.",
              r"$$N^2=1024^2=1\,048\,576,\quad N\log_2N=1024\times10=10\,240$$"),
            S("Use in machine health monitoring: each fault produces its own frequency (unbalance 1 x rpm, misalignment 2 x rpm, gear mesh = teeth x rpm, bearing defect frequencies). A peak in the spectrum tells which part is faulty."),
            S("Spectra taken at regular intervals are compared with the healthy baseline; growth of a peak over time is a trend that shows how fast the fault grows, so repair can be planned. Also gives natural frequencies and resonance."),
            S("CHECK: FFT = time to frequency; N log2 N operations; peak frequency identifies the fault, peak height shows its severity.")],
        answer="FFT converts the vibration time record into a frequency spectrum quickly (N log2 N). Fault frequencies (1x, 2x, gear mesh, bearing) show up as peaks, so faults are located and trended.",
        checklist=["Definition: time domain to frequency domain", "Speed advantage N log2 N", "Fault frequencies as peaks", "Trend against baseline", "Figure: waveform and spectrum"],
        figureHint="Draw u4-f2: waveform on the left, spectrum with two lines on the right.",
        examTip="3 marks: definition (1) plus two or three machine points (2)."),
    "check": [C("DFT ops", "1024**2", 1048576, 0.5), C("FFT ops", "1024*log(1024)/log(2)", 10240, 0.5)],
}

P["24-3a"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("concept", "25-4c", "Same FFT question, this time asking for 'applications'. Marks are not visible on the scan; write about 3 to 4 points."),
    "solution": sol(
        asks="Define FFT analysis and list its applications.",
        why="The FFT is the tool that turns a measured record into a spectrum. Applications are everything you can read from a spectrum.",
        steps=[
            S("FFT analysis: the Fast Fourier Transform is a fast algorithm for the DFT. It converts a time-domain signal (amplitude against time) into a frequency-domain spectrum (amplitude and phase against frequency). WHY: Fourier showed any signal is a sum of sine waves."),
            S("Computation: N samples need about N log2 N operations instead of N^2, so real-time analysers are possible."),
            S("Application 1: machine condition monitoring and fault diagnosis (unbalance, misalignment, looseness, bearing and gear faults) from peak frequencies."),
            S("Application 2: finding natural frequencies and resonance, and modal analysis (FRF = output spectrum / input spectrum)."),
            S("Application 3: noise analysis, octave band analysis and finding the source of noise; vibration isolation and control checks."),
            S("Application 4: filtering, signal processing, structural health monitoring, speech and acoustics. CHECK: FFT = time to frequency; each application reads the spectrum.")],
        answer="FFT converts time-domain data to a frequency spectrum quickly. Applications: machine fault diagnosis, natural frequency and modal analysis, noise analysis, signal processing.",
        checklist=["Definition", "Fast algorithm N log2 N", "At least three applications"],
        assumptions=["Marks are cut off on the scan. About 3 to 4 marks assumed."]),
}

P["25-4d"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("none", None, "Head of the data acquisition question. m26a-3a (5 marks) is the same with a block diagram."),
    "solution": sol(
        asks="Explain, in order, the whole process of machine vibration data acquisition (7 marks). Draw the block diagram.",
        terms=[T("DAQ", "Data acquisition: measuring, conditioning, digitising and storing the vibration signal."),
               T("ADC", "Analogue to digital converter."), T("Aliasing", "False low frequency created when sampling is too slow.")],
        why="The sensor gives a weak analogue voltage. To analyse it on a computer it must be amplified, filtered, sampled and turned into numbers. Each block exists to keep the signal true to the machine.",
        steps=[
            S("Step 1: plan the measurement. Decide the quantity (displacement, velocity or acceleration), the measuring points (bearing housings, horizontal, vertical, axial), the speed and load, and the frequency range f_max. WHY: the instrument choice follows from the range."),
            S("Step 2: transducer. A sensor (accelerometer, velocity pick-up, proximity probe) is mounted rigidly (stud, adhesive or magnet) at the point. It changes vibration into an electrical signal (charge or voltage). WHY: computers read electrical signals, not motion."),
            S("Step 3: signal conditioning. A charge amplifier or pre-amplifier raises the weak signal and matches impedance. A low-pass (anti-aliasing) filter removes frequencies above f_s/2, and a high-pass filter removes drift. WHY: unwanted frequencies would be folded into the record as false ones."),
            S("Step 4: sampling and ADC. The sampling frequency is chosen by the Nyquist theorem, f_s at least 2 f_max (in practice 2.56 f_max). Sample and hold takes the instant value; the quantiser rounds it to an n-bit number. For a 12-bit ADC of range 10 V the step is 10 / 4096 = 2.44 mV.",
              r"$$f_s\ge2f_{max},\quad q=\frac{V_{range}}{2^{n}}=\frac{10}{2^{12}}=2.44\ \mathrm{mV}$$"),
            S("Step 5: record. N samples are stored. Record length T = N / f_s and frequency resolution df = 1 / T; a window function (Hanning) reduces leakage, and several records are averaged to reduce noise.",
              r"$$T=\frac{N}{f_s},\ \ \Delta f=\frac1T$$"),
            S("Step 6: processing. The computer or FFT analyser gives the spectrum, overall rms value, and orbit or phase if needed."),
            S("Step 7: display and storage. Spectrum, waveform and trend plots are displayed, saved and compared with the baseline and the ISO severity limits."),
            S("Step 8: calibration and interpretation. The chain is calibrated (known shaker, calibrator); the engineer finds the fault frequency and decides repair. CHECK: sensor, conditioner with anti-alias filter, ADC at f_s at least 2 f_max, FFT, display. The order of blocks is the order of the signal.")],
        answer="Machine, transducer, signal conditioner (amplifier and anti-aliasing filter), ADC (Nyquist f_s at least 2 f_max), computer or FFT analyser, display and storage; then compare with baseline.",
        checklist=["Block diagram with all six blocks", "Sensor type and mounting", "Anti-aliasing filter", "Nyquist sampling and ADC resolution", "Record length and resolution", "FFT processing and storage"],
        figureHint="Draw u4-f1: Machine -> Transducer -> Signal conditioner -> ADC -> Computer/FFT analyser -> Display.",
        explain=["Sensor = ear of the system.", "Conditioner = makes the signal clean and strong.", "ADC = converts to numbers.", "FFT = reads the numbers as frequencies."],
        examTip="Start with the block diagram, then one line per block with its WHY."),
    "check": [C("ADC step mV", "10/2**12*1000", 2.44140625, 0.001)],
}

P["m26a-3a"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("concept", "25-4d", "Same data acquisition process, 5 marks: add the importance of vibration measurement."),
    "solution": sol(
        asks="State why vibration measurement is important, then explain a data acquisition system with a block diagram.",
        why="First show why we measure (reasons, 2 marks), then the chain of blocks that does it (3 marks).",
        steps=[
            S("Importance of vibration measurement: (1) condition monitoring and early fault detection (unbalance, misalignment, bearing wear) to avoid breakdown; (2) finding natural frequencies and resonance; (3) checking vibration severity against standards (ISO 10816) for safety and life; (4) checking design (validating models) and the effect of isolation; (5) quality control and reducing noise."),
            S("Data acquisition system (DAQ): the chain that measures the vibration and converts it into numbers for analysis. Blocks in order:"),
            S("1. Transducer (accelerometer, velocity or displacement pick-up): converts vibration to an electrical signal."),
            S("2. Signal conditioner: amplifier plus filter (anti-aliasing low-pass), raises and cleans the signal."),
            S("3. ADC: samples at f_s at least 2 f_max (Nyquist) and converts each sample to a number.",
              r"$$f_s\ge 2f_{max}$$"),
            S("4. Computer or FFT analyser: stores the record and gives the spectrum, rms and trend."),
            S("5. Display, storage and report: waveform, spectrum, comparison with baseline. CHECK: sensor -> conditioner -> ADC -> computer -> display; the filter comes before the ADC.")],
        answer="Vibration measurement is needed for monitoring, resonance and safety. DAQ = transducer, signal conditioner, ADC, computer/FFT analyser, display and storage.",
        checklist=["Importance (3 to 5 reasons)", "Block diagram", "Function of each block", "Nyquist at the ADC"],
        figureHint="Draw u4-f1 (six boxes in a row with arrows)."),
}

P["24-4a"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": rep("none", None, "Head question for sampling numbers. 19-4a repeats the Nyquist statement."),
    "solution": sol(
        asks="State the Nyquist theorem. Then, for vibration up to 5 kHz with 10 000 samples in a run, find the minimum sampling frequency, record length, time resolution and frequency resolution.",
        terms=[T("Sampling frequency f_s", "Number of samples taken per second (Hz)."),
               T("Record length T", "Total time of one run."),
               T("Time resolution", "Time between two samples, dt."),
               T("Frequency resolution", "Spacing between two lines of the FFT spectrum, df.")],
        given=[r"$f_{max}=5\ \mathrm{kHz}=5000\ \mathrm{Hz}$", r"$N=10\,000$ samples"],
        find=["minimum f_s", "record length T", "time resolution dt", "frequency resolution df"],
        formulas=[F("Nyquist criterion", r"$$f_s\ge2f_{max}$$", "f_s sampling frequency (Hz); f_max highest frequency of interest (Hz)"),
                  F("Record length", r"$$T=\frac{N}{f_s}$$", "N number of samples; f_s sampling frequency (Hz); T in s"),
                  F("Time resolution", r"$$\Delta t=\frac{1}{f_s}$$", "dt time between samples (s)"),
                  F("Frequency resolution", r"$$\Delta f=\frac1T=\frac{f_s}{N}$$", "df spacing of spectrum lines (Hz); T record length (s)")],
        why="The theorem fixes the slowest allowed sampling. The record length then follows from how many samples are taken at that speed. A long record gives close spectrum lines (fine df), and a high f_s gives a small dt.",
        steps=[
            S("Step I: Nyquist theorem. A signal can be fully recovered from its samples only if the sampling frequency is at least twice the highest frequency in the signal. WHY: two samples per cycle are the least needed to see a wave; fewer causes aliasing (false low frequency).",
              r"$$f_s\ge2f_{max}$$"),
            S("Step II (i): minimum sampling frequency. WHY: put the maximum frequency in the criterion.",
              r"$$f_{s,min}=2\times5000=10\,000\ \mathrm{Hz}=10\ \mathrm{kHz}$$"),
            S("Step III (ii): record length. WHY: N samples at f_s samples per second take N / f_s seconds.",
              r"$$T=\frac{N}{f_s}=\frac{10\,000}{10\,000}=1\ \mathrm{s}$$"),
            S("Step IV (iii): time resolution. WHY: it is the gap between two samples, the reciprocal of f_s.",
              r"$$\Delta t=\frac{1}{f_s}=\frac{1}{10\,000}=1\times10^{-4}\ \mathrm{s}=0.1\ \mathrm{ms}$$"),
            S("Step V: frequency resolution. WHY: a record of length T can only separate lines 1/T apart (T = 1 s resolves 1 Hz).",
              r"$$\Delta f=\frac1T=\frac{1}{1}=1\ \mathrm{Hz}$$"),
            S("Remark (practice): real filters are not sharp, so f_s is taken as 2.56 f_max = 12.8 kHz; then T = 0.78125 s, dt = 78.1 microseconds and df = 1.28 Hz for the same N. The question asks the minimum, so the answer above stands.",
              r"$$f_s=2.56(5000)=12\,800\ \mathrm{Hz},\ T=0.78125\ \mathrm{s},\ \Delta f=1.28\ \mathrm{Hz}$$"),
            S("CHECK: dt x f_s = 1; df x T = 1; N = T / dt = 1 / 0.0001 = 10 000, matches the given N. The spectrum goes from 0 to f_s/2 = 5 kHz in steps of 1 Hz, which is 5000 lines = N/2.")],
        answer="f_s,min = 10 kHz; T = 1 s; dt = 0.1 ms (1e-4 s); df = 1 Hz.",
        checklist=["Nyquist statement with f_s at least 2 f_max", "f_s = 10 kHz", "T = N / f_s = 1 s", "dt = 0.1 ms", "df = 1 Hz", "Mention of aliasing"],
        assumptions=["The minimum f_s (exactly 2 f_max) is used for T, dt and df, because the question asks for the minimum and the 10 000 samples are taken in the run at that rate. The 2.56 f_max practical value is shown only as a remark."],
        explain=["Sample twice per cycle of the fastest wave you care about.", "More samples at a fixed rate means a longer record.", "A longer record separates frequencies better."],
        examTip="Write the theorem first (it earns marks), then four one-line parts with units."),
    "check": [C("fs min", "2*5000", 10000, 1e-9), C("T", "10000/(2*5000)", 1.0, 1e-9), C("dt", "1/(2*5000)", 1e-4, 1e-9),
              C("df", "1/(10000/(2*5000))", 1.0, 1e-9), C("practical df", "12800/10000", 1.28, 1e-9), C("practical T", "10000/12800", 0.78125, 1e-9)],
}

P["23-3a"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("none", None, "Asked once (4 marks). Related to FFT questions 25-4c and 24-3a."),
    "solution": sol(
        asks="Explain how time-domain and frequency-domain analyses help in vibration signal analysis, with diagrams.",
        terms=[T("Time domain", "Signal drawn as amplitude against time."), T("Frequency domain", "Signal drawn as amplitude against frequency (spectrum).")],
        why="The same signal can be looked at two ways. Time domain shows when things happen. Frequency domain shows what frequencies are present. Faults are easier to name in the second.",
        steps=[
            S("Time domain: the signal is plotted as amplitude x(t) against time t, as the transducer gives it. It shows the waveform, peak value, rms value, crest factor and impacts or transients (bearing spall hits, looseness)."),
            S("Use of time domain: quick check of overall level (peak, peak to peak, rms), beating, modulation, impact repetition, and phase between two signals. WHY: it keeps the timing information."),
            S("Frequency domain: the FFT converts x(t) into a spectrum X(f), amplitude against frequency. Each sine component appears as one line, so a complex wave is separated into single frequencies."),
            S("Use of frequency domain: each fault has its own frequency (unbalance 1 x rpm, misalignment 2 x rpm, gear mesh, bearing defect frequencies), so the spectrum shows which part is faulty and how large. Also gives natural frequencies and resonance. WHY: the spectrum separates sources that are mixed together in the waveform."),
            S("Both together: the time record tells there is a problem (impacts, level rise); the spectrum tells where. CHECK: time domain = amplitude vs time; frequency domain = amplitude vs frequency; the FFT links the two.")],
        answer="Time domain shows waveform, peaks, rms and impacts; frequency domain (FFT) shows the frequency content and so identifies the faulty part. Use both.",
        checklist=["Definition of each domain", "Use of each", "Diagram: waveform and spectrum", "FFT as the link"],
        figureHint="Draw u4-f2: left a two-sine waveform x(t) against t, right the spectrum with two vertical lines.",
        assumptions=["Marks printed as 4."]),
}

P["23-4a"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("none", None, "Head of vibration signature analysis. 19-4a repeats it with the Nyquist theorem."),
    "solution": sol(
        asks="Write a note on vibration signature analysis in machine condition monitoring (7 marks).",
        terms=[T("Signature", "The vibration spectrum of a machine at a given condition."), T("Baseline", "Signature taken when the machine is healthy."),
               T("Condition monitoring", "Checking machine health from measurements while it runs.")],
        why="Faults change the vibration before the machine fails. If you know what 'normal' looks like (the signature), any change flags a fault, and the frequency of the change names the fault.",
        steps=SIG_STEPS,
        answer="Signature analysis compares the present vibration spectrum with the healthy baseline. Frequencies (1x, 2x, mesh, bearing) name the fault; trend and ISO zones give severity.",
        checklist=["Definition of signature and baseline", "Procedure (measure, FFT, compare, trend)", "Fault frequency table", "Severity or standard", "Advantages", "Spectrum sketch"],
        figureHint="Draw a spectrum (amplitude against frequency) with peaks at 1x, 2x and 3x rpm, and a second dotted spectrum of the baseline below.",
        examTip="For 7 marks write: definition, why, procedure, 5 fault frequencies, severity, advantages."),
}

P["19-4a"] = {
    "topic": "u4-t1", "kind": "theory",
    "repeat": rep("concept", "24-4a", "Nyquist statement (see 24-4a) joined to a signature analysis note (see 23-4a)."),
    "solution": sol(
        asks="State the Nyquist theorem, then write a note on vibration signature analysis (7 marks, about 3 + 4).",
        why="Part one is the rule for choosing the sampling rate. Part two is how the sampled spectrum is used to watch machine health.",
        steps=NYQ_STEPS[:4] + [S("Example: for vibration up to 5 kHz, f_s is at least 2 x 5000 = 10 kHz (practical 12.8 kHz).", r"$$f_s\ge2\times5000=10\,000\ \mathrm{Hz}$$"),
                               S("Part B: vibration signature analysis.")] + SIG_STEPS,
        answer="Nyquist: f_s at least 2 f_max to avoid aliasing. Signature analysis: compare today's spectrum with the healthy baseline; fault frequencies name the fault.",
        checklist=["Nyquist statement", "Aliasing and anti-alias filter", "Signature and baseline definition", "Procedure", "Fault frequencies", "Severity"],
        figureHint="A spectrum sketch with 1x, 2x, 3x peaks (see u4-f2 for the style)."),
    "check": [C("example fs", "2*5000", 10000, 1e-9)],
}

P["m26a-3b"] = {
    "topic": "u4-t1", "kind": "numerical",
    "repeat": rep("none", None, "Strain gauge numerical on a pressure vessel; stress analysis then gauge factor. Not repeated elsewhere."),
    "solution": sol(
        asks="A strain gauge is stuck on a thin cylindrical pressure vessel in the hoop direction. Find the change in its resistance.",
        terms=[T("Gauge factor GF", "Fractional change of resistance per unit strain, GF = (dR/R) / strain."),
               T("Hoop (circumferential) stress", "Stress around the circumference of the cylinder, sigma_c = p d / 2t."),
               T("Longitudinal stress", "Stress along the axis, sigma_l = p d / 4t.")],
        given=[r"$d=500\ \mathrm{mm},\ t=5\ \mathrm{mm},\ p=2\ \mathrm{MPa}$", r"$R=120\ \Omega,\ GF=2.0$", r"$E=200\ \mathrm{GPa},\ \mu=0.3$"],
        find=["change in resistance dR"],
        formulas=[F("Hoop stress", r"$$\sigma_c=\frac{pd}{2t}$$", "p internal pressure (MPa); d internal diameter (mm); t wall thickness (mm)"),
                  F("Longitudinal stress", r"$$\sigma_l=\frac{pd}{4t}$$", "same symbols"),
                  F("Hoop strain (Hooke, two-dimensional)", r"$$\varepsilon_c=\frac{\sigma_c-\mu\sigma_l}{E}$$", "mu Poisson's ratio; E Young's modulus (MPa)"),
                  F("Gauge factor", r"$$GF=\frac{\Delta R/R}{\varepsilon}\ \Rightarrow\ \Delta R=GF\,\varepsilon\,R$$", "R nominal resistance (ohm); epsilon strain along the gauge")],
        why="The gauge only measures strain along its own direction. So find the stresses from the pressure, convert to hoop strain with Hooke's law (the axial stress also shortens the hoop by Poisson), and multiply by GF x R to get the resistance change.",
        steps=[
            S("Step I: hoop stress. WHY: pressure tries to split the shell along its length, giving hoop stress in the wall.",
              r"$$\sigma_c=\frac{pd}{2t}=\frac{2\times500}{2\times5}=100\ \mathrm{MPa}$$"),
            S("Step II: longitudinal stress. WHY: pressure on the end caps pulls the shell along its axis, half the hoop value.",
              r"$$\sigma_l=\frac{pd}{4t}=\frac{2\times500}{4\times5}=50\ \mathrm{MPa}$$"),
            S("Step III: hoop strain. WHY: the strain along the gauge is the hoop stress effect minus the Poisson contraction caused by the axial stress.",
              r"$$\varepsilon_c=\frac{100-0.3(50)}{200\times10^{3}}=\frac{85}{200\,000}=4.25\times10^{-4}\ (425\ \mu\varepsilon)$$"),
            S("Step IV: change in resistance. WHY: gauge factor links the fractional change in resistance to strain.",
              r"$$\Delta R=GF\,\varepsilon_c\,R=2.0\times4.25\times10^{-4}\times120=0.102\ \Omega$$"),
            S("CHECK: units are consistent (MPa over MPa gives a pure strain). dR/R = 8.5e-4, which is small, as expected; strain of 425 micro-strain is the usual size for a strain gauge; the answer 0.102 ohm is about 0.085 percent of 120 ohm.")],
        answer=r"$\sigma_c=100$ MPa, $\sigma_l=50$ MPa, $\varepsilon_c=4.25\times10^{-4}$, $\Delta R=0.102\ \Omega$ (increase).",
        checklist=["Hoop and longitudinal stress formulas", "Hoop strain with Poisson term", "GF formula", "dR = 0.102 ohm"],
        assumptions=["E = 200 GPa read from the scan (crease hides part of the line).", "Internal diameter 500 mm is used in pd/2t as given (thin-wall theory).", "The gauge aligned in the circumferential direction measures the hoop strain."],
        explain=["Stress tells how hard the metal is pulled.", "Strain is the stretch per unit length.", "The gauge wire stretches by the same strain, so its resistance rises by GF times strain."],
        examTip="Do not forget the Poisson term mu x sigma_l; without it you get 0.12 ohm (wrong)."),
    "check": [C("hoop stress", "2*500/(2*5)", 100, 1e-9), C("long stress", "2*500/(4*5)", 50, 1e-9),
              C("hoop strain", "(100-0.3*50)/200000", 4.25e-4, 1e-9), C("dR", "2.0*((100-0.3*50)/200000)*120", 0.102, 1e-6)],
}

# ---------- sound definitions
P["24-4b"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": rep("none", None, "Head of the seven-short-definitions question. 23-4b, 19-4b, m25b-2 and m19a-1 share most of these terms."),
    "solution": sol(
        asks="Define seven items: accelerometer sensitivity, impact hammer sensitivity, audible frequency range, threshold of hearing pressure, anechoic chamber, inverse square law, sound pressure level.",
        why="Seven short answers of one or two lines each. Give the definition, the unit and the key number for each.",
        steps=[DEF_ACC, DEF_HAM, DEF_AUD, DEF_THR, DEF_ANE, DEF_ISL, DEF_SPL, S(DEF_NOTE)],
        answer="(i) mV/g or pC/g; (ii) mV/N; (iii) 20 Hz to 20 kHz; (iv) 20 micro-pascal = 0 dB; (v) free-field room with absorbing wedges; (vi) p proportional to 1/r, -6 dB per doubling; (vii) L_p = 20 log (p / 20 micro-pascal).",
        checklist=["Seven separate numbered definitions", "Units for each", "20 Hz to 20 kHz", "20 micro-pascal", "6 dB per doubling", "Formula for SPL"],
        assumptions=["The question says 'threshold of bearing pressure'; it is read as 'threshold of hearing pressure'."],
        examTip="Number the seven parts (i) to (vii) and keep each to two lines."),
    "check": [C("pain dB", "20*log10(20/20e-6)", 120.0, 1e-6), C("6 dB", "20*log10(2)", 6.0206, 1e-3)],
}

P["23-4b"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": rep("concept", "24-4b", "Same list style: SPL, SWL, thresholds, audible range, plus near, free and reverberant fields."),
    "solution": sol(
        asks="Define or state: SPL, sound power level, sound pressure at threshold of hearing and pain, audible range, near field, free field, reverberant field.",
        why="Seven short items. For levels give the formula and reference; for fields give where it occurs and the main property.",
        steps=[DEF_SPL, DEF_SWL,
               S("Sound pressure at the threshold of hearing is 20 micro-pascal (2 x 10^-5 Pa), 0 dB; at the sensation (threshold) of pain about 20 Pa, 120 dB. WHY: the ear spans a pressure ratio of 10^6, which is a 120 dB range.",
                 r"$$L_p=20\log_{10}\frac{20}{20\times10^{-6}}=120\ \mathrm{dB}$$"),
               DEF_AUD, DEF_NEAR, DEF_FREE, DEF_REV, S(DEF_NOTE)],
        answer="SPL = 20 log (p/20 micro-pascal); SWL = 10 log (W/1e-12); threshold 20 micro-pascal (0 dB) and pain 20 Pa (120 dB); 20 Hz to 20 kHz; near, free and reverberant field as defined.",
        checklist=["SPL formula and p0", "SWL formula and W0", "20 micro-pascal and 20 Pa", "20 Hz to 20 kHz", "Near, free, reverberant fields", "Fields figure optional"],
        figureHint="Draw u4-f5: SPL against distance showing near field, free-field slope and flat reverberant region."),
    "check": [C("pain dB", "20*log10(20/20e-6)", 120.0, 1e-6)],
}

P["23-4c"] = {
    "topic": "u4-t2", "kind": "mixed",
    "repeat": rep("none", None, "Asked once: the 6 dB derivation. It is the proof of the inverse square law."),
    "solution": sol(
        asks="Define sound intensity level and prove that when the distance from a point source doubles, the level falls by 6 dB.",
        terms=[T("Sound intensity I", "Sound power passing per unit area normal to the wave direction, in W/m^2."),
               T("Point source", "A source small compared with the distance, radiating equally in all directions.")],
        given=[r"$r_2=2r_1$", r"$I_0=10^{-12}\ \mathrm{W/m^2}$"],
        find=["L_I1 - L_I2 for a doubling of distance"],
        formulas=[FL_SIL, F("Intensity from a point source (free field)", r"$$I=\frac{W}{4\pi r^2}$$", "W source power (W); 4 pi r^2 area of the sphere of radius r (m^2)")],
        why="A point source spreads the same power over bigger and bigger spheres. The area grows with r squared, so intensity falls with r squared. Taking the log of the ratio turns the factor 4 into 6 dB.",
        steps=[
            S("Definition: sound intensity level L_I = 10 log10 (I / I0), where I is the sound intensity (W/m^2) and I0 = 10^-12 W/m^2, the intensity at the threshold of hearing. Unit dB.",
              r"$$L_I=10\log_{10}\frac{I}{I_0}$$"),
            S("Step I: intensity at distance r. WHY: all the power W passes through a sphere of area 4 pi r^2 in a free field.",
              r"$$I_1=\frac{W}{4\pi r_1^2},\quad I_2=\frac{W}{4\pi r_2^2}$$"),
            S("Step II: ratio of intensities. WHY: W and 4 pi cancel.", r"$$\frac{I_2}{I_1}=\frac{r_1^2}{r_2^2}$$"),
            S("Step III: difference of levels. WHY: the difference of two logs is the log of the ratio, so I0 cancels.",
              r"$$L_{I2}-L_{I1}=10\log_{10}\frac{I_2}{I_1}=10\log_{10}\frac{r_1^2}{r_2^2}=-20\log_{10}\frac{r_2}{r_1}$$"),
            S("Step IV: put r2 = 2 r1.", r"$$L_{I2}-L_{I1}=-20\log_{10}2=-20(0.3010)=-6.02\ \mathrm{dB}$$"),
            S("Hence the level falls by 6 dB for each doubling of distance. In the same way, by 12 dB for 4 times the distance and by 20 dB for 10 times. Since p is proportional to 1/r, SPL falls by 6 dB as well."),
            S("CHECK: factor 4 in intensity = 10 log 4 = 6.02 dB; doubling r multiplies area by 4; the level change is negative, so the sound is quieter farther away.")],
        answer=r"$L_I=10\log_{10}(I/I_0)$; $\Delta L=-20\log_{10}2=-6.02\ \mathrm{dB}$, about 6 dB lower at double the distance.",
        checklist=["Definition with I0 = 1e-12 W/m^2", "I = W / 4 pi r^2", "Ratio and log", "Result 6.02 dB", "Figure of spheres"],
        figureHint="Draw u4-f3: a point source with two spheres of radius r and 2r.",
        explain=["Same power, four times the area.", "A quarter of the intensity.", "10 log (1/4) = -6 dB."],
        examTip="Write the derivation in the four steps and end with the number 6.02 dB."),
    "check": [C("6.02 dB", "-20*log10(2)", -6.0206, 1e-3), C("4x area", "10*log10(4)", 6.0206, 1e-3), C("10x dist", "-20*log10(10)", -20.0, 1e-9)],
}

P["19-4b"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": rep("concept", "24-4b", "SPL, SWL, SIL, inverse square law, audible range, free and reverberant fields."),
    "solution": sol(
        asks="Define or state: SPL, sound power level, sound intensity level, inverse square law, audible frequency range, free sound field, reverberant sound field.",
        why="Seven short answers: each with formula, reference value and unit, or a plain line for the fields.",
        steps=[DEF_SPL, DEF_SWL, DEF_SIL, DEF_ISL, DEF_AUD, DEF_FREE, DEF_REV, S(DEF_NOTE)],
        answer="L_p = 20 log (p/2e-5 Pa); L_W = 10 log (W/1e-12 W); L_I = 10 log (I/1e-12 W/m^2); 6 dB drop per doubling; 20 Hz to 20 kHz; free field = no reflections; reverberant = reflections dominate.",
        checklist=["Three levels with references", "Inverse square law with 6 dB", "20 Hz to 20 kHz", "Free and reverberant fields"],
        assumptions=["The scan labels the second item (b) in the list; read as (ii)."]),
    "check": [C("6 dB", "20*log10(2)", 6.0206, 1e-3)],
}

P["m25b-2"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": rep("concept", "24-4b", "MST version: SPL, audible range, SIL, SWL, thresholds of hearing and pain (10 marks, 2 each)."),
    "solution": sol(
        asks="Define five items (2 marks each): SPL, audible frequency range, sound intensity level, sound power level, sound pressure at the thresholds of hearing and pain.",
        why="Ten marks, five items. Two marks each means one formula or number plus the unit.",
        steps=[DEF_SPL, DEF_AUD, DEF_SIL, DEF_SWL, DEF_THR, S(DEF_NOTE)],
        answer="L_p = 20 log (p/20 micro-pascal); 20 Hz to 20 kHz; L_I = 10 log (I/1e-12); L_W = 10 log (W/1e-12); 20 micro-pascal (0 dB) and 20 Pa (120 dB).",
        checklist=["Five numbered answers", "Reference values", "Units in dB", "0 dB and 120 dB"]),
    "check": [C("pain dB", "20*log10(20/20e-6)", 120.0, 1e-6), C("p0 to W ratio dB", "10*log10(1e-6/1e-12)", 60.0, 1e-9)],
}

P["m19a-1"] = {
    "topic": "u4-t2", "kind": "theory",
    "repeat": rep("concept", "m25b-2", "Same list (SPL, SWL, SIL) with the audible pressure and frequency range first."),
    "solution": sol(
        asks="State the audible pressure range and frequency range for humans, then define SPL, SWL and SIL.",
        why="First the limits of hearing, then the three decibel levels, each with its reference value.",
        steps=[S("Audible pressure range: from 20 micro-pascal (2 x 10^-5 Pa, threshold of hearing at 1 kHz) to about 20 Pa (threshold of pain). The ratio is 10^6, which is 120 dB.",
                 r"$$20\ \mu\mathrm{Pa}\ \text{to}\ 20\ \mathrm{Pa}\ \Rightarrow\ 0\ \text{to}\ 120\ \mathrm{dB}$$"),
               DEF_AUD, DEF_SPL, DEF_SWL, DEF_SIL, S(DEF_NOTE)],
        answer="Pressure 20 micro-pascal to 20 Pa (0 to 120 dB); frequency 20 Hz to 20 kHz; SPL, SWL and SIL defined with references 2e-5 Pa, 1e-12 W and 1e-12 W/m^2.",
        checklist=["Pressure range", "Frequency range", "SPL formula", "SWL formula", "SIL formula"]),
    "check": [C("pain dB", "20*log10(20/20e-6)", 120.0, 1e-6)],
}

# ---------- loudness


def loud_steps(n):
    base = [
        S("Loudness is how strong a sound seems to the ear, a feeling measured in sones. Loudness level is the SPL in dB of a 1 kHz pure tone that sounds equally loud, measured in phon. WHY: the ear does not respond equally to all frequencies, so dB alone is not loudness."),
        S("Phon: the loudness level of any sound is X phon if it is as loud as a 1 kHz tone of X dB SPL. At 1 kHz, phon and dB are the same number (60 dB at 1 kHz is 60 phon)."),
        S("Sone: 1 sone is the loudness of a 1 kHz tone at 40 dB (40 phon). Loudness doubles for every rise of 10 phon. WHY: the ear judges a sound twice as loud for about +10 dB.",
          r"$$N=2^{(L_N-40)/10},\quad L_N=40+33.22\log_{10}N$$"),
        S("Equal loudness contours (Fletcher-Munson 1933; Robinson-Dadson 1956; now ISO 226): found by playing a 1 kHz reference tone and asking listeners to adjust tones of other frequencies until they sound equally loud. Each curve joins equally loud tones. Plot SPL (dB, vertical) against frequency (Hz, log scale)."),
        S("Draw and label the curves: 0 (threshold of hearing), 20, 40, 60, 80, 100 phon, with the top curve near the threshold of pain."),
        S("Explanation 1: each curve passes through its phon number as dB at 1 kHz (the 40 phon curve at 40 dB at 1 kHz)."),
        S("Explanation 2: the ear is least sensitive at low frequency. To sound equal to 40 dB at 1 kHz, a 100 Hz tone needs about 50 dB and a 20 to 30 Hz tone about 80 to 100 dB."),
        S("Explanation 3: the ear is most sensitive between 2 and 5 kHz (the curves dip near 3 to 4 kHz because of the ear canal resonance). Above 10 kHz sensitivity falls again."),
        S("Explanation 4: at high loudness (80 phon and above) the curves become flatter, so frequency matters less when the sound is loud; at low levels the bass drops away. This is why A-weighting (40 phon) and C-weighting (100 phon) are used in sound level meters."),
        S("Example: 60 phon = 2^((60-40)/10) = 4 sone; 80 phon = 16 sone. CHECK: 1 sone = 40 phon, +10 phon doubles the loudness, the curve is lowest near 3 to 4 kHz, and the 1 kHz point of each curve equals its phon value.",
          r"$$N_{60}=2^{2}=4\ \mathrm{sone},\quad N_{80}=2^{4}=16\ \mathrm{sone}$$"),
    ]
    return base[:n] if n < len(base) else base


LOUD_CHECK = [C("60 phon sone", "2**((60-40)/10)", 4.0, 1e-9), C("80 phon sone", "2**((80-40)/10)", 16.0, 1e-9), C("16 sone phon", "40+33.22*log10(16)", 80.0, 0.01)]


def loud_entry(pid, rp, asks, nsteps, marks_note, defs=True):
    return {
        "topic": "u4-t3", "kind": "theory", "repeat": rp,
        "solution": sol(
            asks=asks,
            terms=[T("Phon", "Unit of loudness level: dB SPL of the equally loud 1 kHz tone."), T("Sone", "Unit of loudness: 1 sone = 40 phon; +10 phon doubles it."),
                   T("Contour", "A curve joining points of equal loudness level.")],
            why="The ear hears 1 kHz and 100 Hz tones of the same dB as different loudness. The contours chart that difference, and phon and sone are the units built on the 1 kHz reference.",
            steps=loud_steps(nsteps),
            answer="Loudness level in phon (equal to dB at 1 kHz); loudness in sone (1 sone = 40 phon, doubling per +10 phon). The contours show low sensitivity at low frequency and the highest at 2 to 5 kHz.",
            checklist=["Definition of loudness and loudness level", "Phon and sone with the 40 phon = 1 sone link", "Contour plot with axes (frequency log, SPL) and labelled phon values", "Three or four explanation points", "Threshold of hearing curve"],
            figureHint="Draw u4-f4: x-axis frequency 20 Hz to 16 kHz on a log scale, y-axis SPL 0 to 120 dB, curves for threshold, 20, 40, 60, 80, 100 phon with the dip at 3 to 4 kHz.",
            assumptions=([marks_note] if marks_note else None),
            examTip="Draw the figure first, label axes and every curve in phon; then write the points."),
        "check": LOUD_CHECK,
    }


P["25-4e"] = loud_entry("25-4e", rep("none", None, "Head of the equal loudness contours question (7 marks, OR part). Repeated in 24-4c, 19-4c, 18-4b, m24b-2, m18b-3."),
                        "Explain the principle of equal loudness contours, plot the contours and explain them.", 10, "")
P["24-4c"] = loud_entry("24-4c", rep("concept", "25-4e", "Same contours question, with loudness and loudness level definitions added."),
                        "Define loudness and loudness level. Plot and discuss equal loudness contours.", 10, "")
P["19-4c"] = loud_entry("19-4c", rep("exact", "24-4c", "Same words as 24-4c (Define loudness and loudness level; plot and discuss equal loudness contours)."),
                        "Define loudness and loudness level. Plot and discuss equal loudness contours.", 10, "")
P["18-4b"] = loud_entry("18-4b", rep("concept", "25-4e", "Phon and sone plus the contours; the same method."),
                        "Explain phon and sone as units of loudness. Plot and explain the equal loudness contours.", 10, "")
P["m24b-2"] = loud_entry("m24b-2", rep("concept", "25-4e", "Short MST version: define phon and sone, plot contours (5 marks)."),
                         "Define phon and sone for loudness, and plot equal loudness contours.", 8,
                         "The mark on the scan is overwritten; 5 marks assumed, so the answer is trimmed to the main points.")
P["m18b-3"] = loud_entry("m18b-3", rep("concept", "25-4e", "Phon, sone and contours in brief."),
                         "Explain phon and sone and explain equal loudness contours in brief.", 8,
                         "Marks are not printed for this MST question; written in brief.")

ORDER = ["25-4b", "25-4c", "25-4d", "25-4e", "24-3a", "24-4a", "24-4b", "24-4c", "23-3a", "23-4a", "23-4b", "23-4c",
         "19-4a", "19-4b", "19-4c", "18-4b", "m26a-3a", "m26a-3b", "m25b-2", "m24b-2", "m19a-1", "m18b-3"]
P_ordered = {k: P[k] for k in ORDER}
assert set(P) == set(ORDER) and len(P) == 22

# ================================================================ TOPICS


def mcq(i, q, opts, ans, why):
    return {"id": i, "marks": 1, "q": q, "options": opts, "answer": ans, "why": why}


def sh(i, marks, q, a):
    return {"id": i, "marks": marks, "q": q, "a": a}


def fsym(sym, meaning, unit):
    return {"sym": sym, "meaning": meaning, "unit": unit}


def ex(i, level, q, given, find, why, steps, ans, check, src="practice example"):
    return {"id": i, "level": level, "question": q, "given": given, "find": find, "why": why, "steps": steps,
            "answer": {"text": ans}, "check": check, "source": src}


T1 = {
    "id": "u4-t1", "unit": "u4", "order": 1,
    "title": "Data acquisition, sampling, FFT and vibration monitoring",
    "priority": "high",
    "intro": {
        "what": "To watch a machine you measure its vibration with a sensor, clean the signal, convert it to numbers at a sampling rate fixed by the Nyquist theorem, then use the FFT to see which frequencies are present. Changes in the spectrum from a healthy baseline (the signature) show which part is failing.",
        "why": "This topic fills most of the Q4 slot in recent papers: FFT (3 marks, 2024 and 2025), data acquisition (7 marks, 2025), Nyquist numerical (7 marks, 2024), signature analysis (7 marks, 2023 and 2019).",
        "learn": ["write the Nyquist statement and compute f_s, T, dt and df", "draw the data acquisition block diagram and name each block's job",
                  "say what FFT does and why it speeds up the work", "list fault frequencies (1x, 2x, gear mesh, bearing) for signature analysis"]},
    "beginner": [
        {"h": "Why measure vibration at all", "body": [
            "Every rotating machine vibrates. When a part wears, loosens or goes out of balance, the vibration changes before the machine breaks. Reading the vibration is like a doctor reading a pulse.",
            "Condition monitoring means measuring regularly while the machine runs and acting on the changes, so repairs are planned and not forced."]},
        {"h": "From motion to numbers (data acquisition)", "body": [
            "A transducer, such as an accelerometer, changes motion into a small voltage. A signal conditioner amplifies it and a low-pass filter removes the high frequencies we do not want.",
            "An ADC (analogue to digital converter) then measures the voltage many times a second (sampling) and turns each reading into a number. The computer stores these numbers as a record."]},
        {"h": "How fast to sample (Nyquist)", "body": [
            "To see a wave you need at least two samples in each of its cycles. So the sampling frequency must be at least twice the highest frequency in the signal: f_s >= 2 f_max. This is the Nyquist theorem.",
            "If you sample too slowly, a fast wave looks like a slow one. This false picture is aliasing. A low-pass filter before the ADC prevents it. Practical engineers use 2.56 f_max.",
            "Three numbers come from the sampling: record length T = N / f_s, time step dt = 1 / f_s, frequency resolution df = 1 / T. A long record gives fine frequency steps."]},
        {"h": "FFT and signature analysis", "body": [
            "The FFT (Fast Fourier Transform) turns the time record into a spectrum: amplitude against frequency. Each peak belongs to one cause.",
            "Unbalance gives a peak at 1 x rpm. Misalignment gives 2 x rpm. A gear gives teeth x rpm with side bands. A damaged bearing gives high-frequency peaks. The signature of the healthy machine is stored, and later spectra are compared with it.",
            "Severity is judged against ISO 10816: measure the rms velocity (mm/s) and see which zone, A (good) to D (danger), it falls in."]},
    ],
    "figures": [figure("u4-f1"), figure("u4-f2")],
    "definitions": {
        "dense": "Data acquisition: transducer, signal conditioner (with anti-aliasing filter), ADC at f_s >= 2 f_max, computer/FFT analyser, display and storage. FFT converts the time record to a spectrum in N log2 N operations. Signature analysis compares the spectrum with a healthy baseline to find faults.",
        "book": "Nyquist theorem: a band-limited signal can be reconstructed from its samples if f_s >= 2 f_max. Aliasing occurs when f_s < 2 f_max. T = N/f_s; df = 1/T; dt = 1/f_s.",
        "simple": "Measure, clean, convert to numbers, split into frequencies, compare with the healthy machine.",
        "real": "A doctor takes an ECG (record), looks at its pattern (spectrum) and compares with a healthy heart (baseline)."},
    "formulas": [
        {"id": "u4-t1-F1", "name": "Nyquist criterion", "latex": r"$$f_s\ge2f_{max}$$", "symbols": [fsym(r"$f_s$", "sampling frequency", "Hz"), fsym(r"$f_{max}$", "highest frequency in the signal", "Hz")],
         "when": "Choosing the sampling rate.", "conditions": "Band-limited signal, anti-alias filter used.", "mistakes": ["using f_s = f_max", "forgetting the anti-aliasing filter"]},
        {"id": "u4-t1-F2", "name": "Record length, time and frequency resolution", "latex": r"$$T=\frac{N}{f_s},\ \ \Delta t=\frac1{f_s},\ \ \Delta f=\frac1T$$",
         "symbols": [fsym(r"$N$", "number of samples", "-"), fsym(r"$T$", "record length", "s"), fsym(r"$\Delta t$", "time between samples", "s"), fsym(r"$\Delta f$", "frequency line spacing", "Hz")],
         "when": "Any sampling numerical.", "conditions": "Uniform sampling.", "mistakes": ["dt = 1/T", "df = 1/dt (that is f_s, not df)"]},
        {"id": "u4-t1-F3", "name": "Gauge factor and strain", "latex": r"$$GF=\frac{\Delta R/R}{\varepsilon},\ \ \varepsilon=\frac{\sigma_c-\mu\sigma_l}{E}$$",
         "symbols": [fsym(r"$GF$", "gauge factor", "-"), fsym(r"$R$", "gauge resistance", "ohm"), fsym(r"$\varepsilon$", "strain", "-"), fsym(r"$\mu$", "Poisson's ratio", "-")],
         "when": "Resistance strain gauge (MST-1 2026).", "conditions": "Gauge aligned with the stress direction.", "mistakes": ["forgetting the Poisson term"]},
    ],
    "examples": [
        ex("u4-t1-e1", "easy", "Vibration up to 2 kHz is sampled with 4096 samples at the minimum Nyquist rate. Find f_s, T, dt and df. (Practice numbers, not from a paper.)",
           [{"sym": r"$f_{max}$", "val": "2000", "unit": "Hz"}, {"sym": r"$N$", "val": "4096", "unit": ""}], "f_s, T, dt, df",
           "Same four steps as 24-4a with different numbers.",
           [S("Nyquist.", r"$$f_s=2\times2000=4000\ \mathrm{Hz}$$"), S("Record length.", r"$$T=\frac{4096}{4000}=1.024\ \mathrm{s}$$"),
            S("Time step.", r"$$\Delta t=\frac1{4000}=0.25\ \mathrm{ms}$$"), S("Frequency step.", r"$$\Delta f=\frac1{1.024}=0.9766\ \mathrm{Hz}$$")],
           "f_s = 4000 Hz, T = 1.024 s, dt = 0.25 ms, df = 0.9766 Hz",
           [C("fs", "2*2000", 4000, 1e-9), C("T", "4096/4000", 1.024, 1e-9), C("dt", "1/4000", 2.5e-4, 1e-9), C("df", "1/(4096/4000)", 0.9765625, 1e-6)]),
        ex("u4-t1-e2", "exam", "Resolution needed: two lines 0.5 Hz apart must be separated at f_s = 2560 Hz. Find the least N. (Practice.)",
           [{"sym": r"$\Delta f$", "val": "0.5", "unit": "Hz"}, {"sym": r"$f_s$", "val": "2560", "unit": "Hz"}], "T and N",
           "df = 1/T gives T first, then N = T f_s.",
           [S("Record length.", r"$$T=\frac1{\Delta f}=2\ \mathrm{s}$$"), S("Samples.", r"$$N=Tf_s=2\times2560=5120$$"),
            S("CHECK: df = f_s / N = 2560 / 5120 = 0.5 Hz.")],
           "T = 2 s, N = 5120", [C("T", "1/0.5", 2.0, 1e-9), C("N", "2*2560", 5120, 1e-9), C("back df", "2560/5120", 0.5, 1e-9)]),
    ],
    "exam": {
        "two": "State the Nyquist theorem, or define aliasing, or give two uses of the FFT.",
        "three": "What is FFT analysis and how does it help machine health monitoring? (2025, 3 marks)",
        "seven": "Explain the complete process of machine vibration data acquisition with a block diagram (2025), or state Nyquist and find f_s, T, dt, df for given f_max and N (2024), or write a note on vibration signature analysis (2023, 2019).",
        "mistakes": ["not stating the theorem before the numbers", "mixing dt = 1/f_s with df = 1/T", "leaving out the anti-aliasing filter in the block diagram",
                     "writing 1x for misalignment (it is 2x)", "forgetting units on T, dt and df"]},
    "recall": {
        "short": [sh("u4-t1-s1", 2, "State the Nyquist theorem.", "The sampling frequency must be at least twice the highest frequency present: f_s >= 2 f_max, otherwise aliasing occurs."),
                  sh("u4-t1-s2", 2, "What is aliasing and how is it prevented?", "A false low frequency created by sampling too slowly. Prevent with an analogue low-pass filter before the ADC and f_s of about 2.56 f_max."),
                  sh("u4-t1-s3", 3, "What does FFT analysis do and how does it help machine health monitoring?", "It converts the time record to a frequency spectrum quickly (N log2 N). Peaks at 1x, 2x, mesh and bearing frequencies name the fault, and trends against a baseline show how fast it grows."),
                  sh("u4-t1-s4", 3, "Why is a healthy-machine baseline taken?", "Because a fault is a change from normal. The baseline spectrum is the reference; changes in amplitude or new lines show a fault.")],
        "mcq": [
            mcq("u4-t1-m1", "For vibration up to 5 kHz the minimum sampling frequency is", ["5 kHz", "10 kHz", "2.5 kHz", "20 kHz"], 1,
                ["Too slow: this is only one sample per cycle.", "Correct: 2 x 5 kHz = 10 kHz.", "Half of f_max, far too slow.", "Allowed, but not the minimum."]),
            mcq("u4-t1-m2", "Frequency resolution of a record of length T is", ["T", "1/T", "T squared", "f_s"], 1,
                ["T is time, not frequency.", "Correct: df = 1/T.", "No such relation.", "f_s is the sampling rate."]),
            mcq("u4-t1-m3", "A peak at twice the running speed (2x) mostly shows", ["unbalance", "misalignment", "oil whirl", "gear mesh"], 1,
                ["Unbalance gives 1x.", "Correct: misalignment gives 2x (and axial vibration).", "Oil whirl is about 0.42 to 0.48x.", "Gear mesh is teeth times speed."]),
            mcq("u4-t1-m4", "The anti-aliasing filter is placed", ["after the FFT", "before the ADC", "after the display", "inside the sensor only"], 1,
                ["Too late, aliasing has already happened.", "Correct: remove frequencies above f_s/2 before sampling.", "Display is the end.", "It is a separate low-pass stage in the conditioner."])],
        "numerical": [{"id": "u4-t1-n1", "marks": 3, "question": "A record has N = 8192 samples at f_s = 20.48 kHz. Find T and df. (Practice.)",
                       "steps": [S("Record length.", r"$$T=\frac{8192}{20480}=0.4\ \mathrm{s}$$"), S("Frequency resolution.", r"$$\Delta f=\frac1{0.4}=2.5\ \mathrm{Hz}$$")],
                       "answer": {"text": "T = 0.4 s, df = 2.5 Hz"}, "check": [C("T", "8192/20480", 0.4, 1e-9), C("df", "1/(8192/20480)", 2.5, 1e-9)]}]},
    "summary": {"takeaways": ["Chain: sensor, conditioner with anti-aliasing filter, ADC, FFT analyser, display.",
                              "Nyquist: f_s >= 2 f_max; practical f_s = 2.56 f_max.",
                              "T = N/f_s, dt = 1/f_s, df = 1/T.",
                              "FFT turns the time record into a spectrum in N log2 N operations.",
                              "Signature analysis compares spectra with a healthy baseline; 1x unbalance, 2x misalignment, mesh = Z x N."],
                "oneMinute": "Sensor, filter, ADC at twice the top frequency, FFT. T = N/f_s, df = 1/T. Peaks at 1x and 2x name unbalance and misalignment. Compare with the healthy baseline and ISO zones.",
                "mustDraw": ["u4-f1", "u4-f2"]},
    "pyqRefs": ["25-4c", "24-3a", "25-4d", "m26a-3a", "24-4a", "23-3a", "23-4a", "19-4a", "m26a-3b"],
}

T2 = {
    "id": "u4-t2", "unit": "u4", "order": 2,
    "title": "Sound and noise basics, decibels and the inverse square law",
    "priority": "high",
    "intro": {
        "what": "Noise is unwanted sound. Sound is a pressure wave; we describe it by its pressure p, intensity I (power per area) and power W, and we state each on a decibel (dB) scale against a reference: SPL (20 micro-pascal), SIL (1e-12 W/m^2), SWL (1e-12 W).",
        "why": "Every year there is one question of seven short definitions (2024, 2023, 2019, MST 2025, MST 2019) plus the 6 dB proof (2023). They are the easiest marks in the paper if the references are known.",
        "learn": ["write the three level formulas with their reference values", "state 20 Hz to 20 kHz and 20 micro-pascal to 20 Pa (0 to 120 dB)",
                  "prove that doubling the distance drops the level by 6 dB", "use the dB arithmetic: level = 10 log of a power ratio, 20 log of a pressure ratio"]},
    "beginner": [
        {"h": "Why a decibel scale", "body": [
            "The quietest sound we hear is 20 micro-pascal and the pain limit is 20 pascal: a ratio of one million. A log scale squeezes this to 0 to 120 dB.",
            "Decibel is always a ratio. dB = 10 log10 (power ratio) or 20 log10 (pressure ratio), because power goes as pressure squared."]},
        {"h": "The three levels", "body": [
            "SPL (sound pressure level) is what a microphone reads: L_p = 20 log10 (p / 2e-5 Pa). SIL (sound intensity level) uses intensity: L_I = 10 log10 (I / 1e-12 W/m^2). SWL (sound power level) belongs to the source: L_W = 10 log10 (W / 1e-12 W).",
            "In a free field at 20 C air, intensity I = p^2 / (rho c), with rho c = 415 rayl, so SPL and SIL are almost equal. Power W = I x area."]},
        {"h": "Decibel arithmetic you need", "body": [
            "Doubling the power adds 3 dB (10 log 2 = 3.01). Doubling the pressure adds 6 dB (20 log 2 = 6.02). Ten times the pressure adds 20 dB.",
            "Two equal 90 dB sources together give 90 + 3 = 93 dB, not 180 dB; levels are not added directly, powers are.",
            "Inverse square law: in a free field the intensity of a point source is W / (4 pi r^2). Double the distance and the area is 4 times larger, so the level drops 6 dB. For other distances use L2 = L1 - 20 log (r2 / r1)."]},
        {"h": "Ranges to remember", "body": [
            "Frequency: 20 Hz to 20 kHz audible; below is infrasound, above is ultrasound.",
            "Pressure: 20 micro-pascal (0 dB, threshold of hearing at 1 kHz) to 20 Pa (120 dB, threshold of pain)."]}],
    "figures": [figure("u4-f3")],
    "definitions": {
        "dense": "SPL L_p = 20 log10 (p / 20 micro-pascal); SIL L_I = 10 log10 (I / 1e-12 W/m^2); SWL L_W = 10 log10 (W / 1e-12 W). Audible 20 Hz to 20 kHz, 20 micro-pascal (0 dB) to 20 Pa (120 dB). Inverse square law: level falls 6 dB per doubling of distance.",
        "book": "Intensity of a point source in a free field I = W / 4 pi r^2 and I = p^2 / (rho c). Therefore L_p2 - L_p1 = -20 log10 (r2 / r1).",
        "simple": "A decibel says how many times bigger a sound is on a log scale; moving twice as far from a small source makes it 6 dB quieter.",
        "real": "Standing 10 m from a loudspeaker and then 20 m: you lose 6 dB; at 100 m you lose 20 dB."},
    "formulas": [
        {"id": "u4-t2-F1", "name": "Sound pressure level", "latex": r"$$L_p=20\log_{10}\frac{p}{p_0},\ \ p_0=20\ \mu\mathrm{Pa}$$", "symbols": [fsym(r"$p$", "rms sound pressure", "Pa"), fsym(r"$p_0$", "reference pressure", "Pa")],
         "when": "SPL from pressure, or pressure from SPL.", "conditions": "rms pressure.", "mistakes": ["10 log instead of 20 log for pressure"]},
        {"id": "u4-t2-F2", "name": "Intensity and power levels", "latex": r"$$L_I=10\log_{10}\frac{I}{I_0},\ \ L_W=10\log_{10}\frac{W}{W_0}$$", "symbols": [fsym(r"$I_0$", "reference intensity 1e-12", "W/m^2"), fsym(r"$W_0$", "reference power 1e-12", "W")],
         "when": "Definitions and intensity problems.", "conditions": "Free field for I = W / 4 pi r^2.", "mistakes": ["using 20 log for intensity"]},
        {"id": "u4-t2-F3", "name": "Inverse square law", "latex": r"$$L_2=L_1-20\log_{10}\frac{r_2}{r_1}$$", "symbols": [fsym(r"$r$", "distance from source", "m"), fsym(r"$L$", "level at that distance", "dB")],
         "when": "Level at another distance.", "conditions": "Point source in a free field (no reflections).", "mistakes": ["applying it in a reverberant room"]},
        {"id": "u4-t2-F4", "name": "Free-field level from power level", "latex": r"$$L_p=L_W-20\log_{10}r-11\ \mathrm{dB}$$", "symbols": [fsym(r"$L_W$", "source power level", "dB"), fsym(r"$r$", "distance", "m")],
         "when": "SPL at r from a point source of known power.", "conditions": "Free field, omnidirectional source.", "mistakes": ["forgetting the 11 dB (10 log 4 pi = 10.99)"]},
    ],
    "examples": [
        ex("u4-t2-e1", "easy", "A sound has p = 0.2 Pa. Find SPL. A second has p = 2 Pa. Find SPL and the difference. (Practice.)",
           [{"sym": r"$p_1$", "val": "0.2", "unit": "Pa"}, {"sym": r"$p_2$", "val": "2", "unit": "Pa"}], "L_p1, L_p2", "Use the 20 log formula; ten times the pressure is 20 dB.",
           [S("First sound.", r"$$L_{p1}=20\log_{10}\frac{0.2}{2\times10^{-5}}=80\ \mathrm{dB}$$"), S("Second sound.", r"$$L_{p2}=20\log_{10}\frac{2}{2\times10^{-5}}=100\ \mathrm{dB}$$"),
            S("CHECK: pressure x 10 = +20 dB.")], "80 dB and 100 dB", [C("Lp1", "20*log10(0.2/20e-6)", 80.0, 1e-6), C("Lp2", "20*log10(2/20e-6)", 100.0, 1e-6)]),
        ex("u4-t2-e2", "exam", "A point source of 1 W radiates in a free field. Find I and SIL at r = 10 m, and its SWL. Then find the SIL at 20 m. (Practice.)",
           [{"sym": r"$W$", "val": "1", "unit": "W"}, {"sym": r"$r$", "val": "10", "unit": "m"}], "I, L_I, L_W, L_I at 20 m", "Spread power over the sphere; level of the intensity; then the inverse square law.",
           [S("Intensity.", r"$$I=\frac{1}{4\pi(10)^2}=7.958\times10^{-4}\ \mathrm{W/m^2}$$"), S("Intensity level.", r"$$L_I=10\log_{10}\frac{7.958\times10^{-4}}{10^{-12}}=89.0\ \mathrm{dB}$$"),
            S("Power level.", r"$$L_W=10\log_{10}\frac{1}{10^{-12}}=120\ \mathrm{dB}$$"), S("At 20 m: doubled distance.", r"$$L_I=89.0-6.02=83.0\ \mathrm{dB}$$"),
            S("CHECK: L_W - 20 log 10 - 11 = 120 - 20 - 11 = 89 dB.")],
           "I = 7.96e-4 W/m^2, L_I = 89.0 dB, L_W = 120 dB, 83.0 dB at 20 m",
           [C("I", "1/(4*pi*100)", 7.958e-4, 1e-6), C("LI", "10*log10(1/(4*pi*100)/1e-12)", 89.0, 0.01), C("LW", "10*log10(1/1e-12)", 120.0, 1e-9),
            C("20 m", "10*log10(1/(4*pi*400)/1e-12)", 82.99, 0.01)]),
    ],
    "exam": {
        "two": "Define SPL or SWL or SIL with the reference value, or state the audible frequency range and the threshold pressures.",
        "three": "Define SIL and state the inverse square law; or state the 6 dB per doubling and give the reason.",
        "seven": "Seven short definitions (2024, 2023, 2019): SPL, SWL, SIL, thresholds, audible range, inverse square law, anechoic chamber, sensor sensitivities; or define SIL and prove the 6 dB fall (2023).",
        "mistakes": ["using 10 log for pressure ratios", "writing the references wrongly (20 micro-pascal, 1e-12 W/m^2, 1e-12 W)", "saying 'doubling the distance halves the sound' (it is 6 dB, I falls to a quarter)",
                     "adding decibels directly", "applying the 6 dB rule in a reverberant room"]},
    "recall": {
        "short": [sh("u4-t2-s1", 2, "Define sound pressure level.", "L_p = 20 log10 (p / p0), p0 = 20 micro-pascal, in dB."),
                  sh("u4-t2-s2", 2, "Give the audible frequency and pressure range.", "20 Hz to 20 kHz; 20 micro-pascal (0 dB) to 20 Pa (120 dB)."),
                  sh("u4-t2-s3", 3, "State the inverse square law and its result in dB.", "In a free field I is proportional to 1/r^2 (p to 1/r). The level falls 20 log (r2/r1) dB, which is 6 dB for each doubling of distance."),
                  sh("u4-t2-s4", 2, "What do accelerometer sensitivity and impact hammer sensitivity measure?", "Output per unit input: mV/g (or pC/g) for the accelerometer, mV/N for the hammer.")],
        "mcq": [
            mcq("u4-t2-m1", "Reference pressure for SPL is", ["20 micro-pascal", "20 pascal", "1 micro-pascal", "1 pascal"], 0,
                ["Correct: 2e-5 Pa.", "That is the pain threshold.", "Used in water acoustics, not air.", "That is 94 dB."]),
            mcq("u4-t2-m2", "Doubling the distance from a point source in a free field changes the level by", ["-3 dB", "-6 dB", "-12 dB", "-20 dB"], 1,
                ["That is halving the power, not the distance.", "Correct: 20 log 2 = 6.02 dB.", "That is 4 times the distance.", "That is 10 times the distance."]),
            mcq("u4-t2-m3", "Two equal 80 dB sources run together give about", ["160 dB", "83 dB", "90 dB", "80 dB"], 1,
                ["Levels are not added directly.", "Correct: 80 + 10 log 2 = 83.0 dB.", "That would be 10 times the power.", "Only one source's level."]),
            mcq("u4-t2-m4", "The pressure at the threshold of pain is about", ["20 micro-pascal", "20 Pa", "200 Pa", "1 kPa"], 1,
                ["That is the threshold of hearing.", "Correct: 20 Pa = 120 dB.", "That would be 140 dB.", "Far above the pain level."])],
        "numerical": [{"id": "u4-t2-n1", "marks": 3, "question": "SPL is 70 dB at 5 m from a point source in a free field. Find the SPL at 20 m. (Practice.)",
                       "steps": [S("Distance ratio 20/5 = 4.", r"$$\Delta L=-20\log_{10}4=-12.04\ \mathrm{dB}$$"), S("New level.", r"$$L_2=70-12.04=57.96\ \mathrm{dB}$$")],
                       "answer": {"text": "57.96 dB, about 58 dB"}, "check": [C("drop", "20*log10(4)", 12.04, 0.01), C("L2", "70-20*log10(20/5)", 57.96, 0.01)]}]},
    "summary": {"takeaways": ["L_p = 20 log (p/2e-5 Pa); L_I = 10 log (I/1e-12); L_W = 10 log (W/1e-12).",
                              "Audible: 20 Hz to 20 kHz, 20 micro-pascal (0 dB) to 20 Pa (120 dB).",
                              "Free field: I = W / 4 pi r^2, so the level falls 6 dB per doubling of distance.",
                              "20 log for pressure, 10 log for power or intensity; doubling power is +3 dB.",
                              "Anechoic chamber = free-field room with absorbing wedges."],
                "oneMinute": "Three levels with references 2e-5 Pa, 1e-12 W/m^2 and 1e-12 W. 0 to 120 dB. Spheres: area 4 pi r^2, double r gives 4 times the area and -6.02 dB. Do not add dB directly.",
                "mustDraw": ["u4-f3"]},
    "pyqRefs": ["24-4b", "23-4b", "23-4c", "19-4b", "m25b-2", "m19a-1"],
}

T3 = {
    "id": "u4-t3", "unit": "u4", "order": 3,
    "title": "Sound fields, loudness, phon, sone and equal loudness contours",
    "priority": "high",
    "intro": {
        "what": "A sound field is the region around a source: near, far, free, direct or reverberant, each with its own rule for how SPL changes with distance. Loudness is how strong a sound feels. The phon (loudness level) and sone (loudness) measure it, and the equal loudness contours chart how the ear's sensitivity depends on frequency.",
        "why": "The contours question is the most repeated question in this unit: 2025 (OR), 2024, 2019, 2018, MST 2024, MST 2018 (six times). The phon-sone numerical (2025, 2 marks) is the easiest.",
        "learn": ["draw the equal loudness contours with labelled axes", "define phon and sone and use N = 2^((L_N - 40)/10)", "state the property of each sound field in one line", "know the shape: least sensitive at low frequency, most at 2 to 5 kHz"]},
    "beginner": [
        {"h": "Sound fields", "body": [
            "Near field: close to the source, pressure and velocity are out of phase and SPL jumps about with position; the 1/r law does not hold. Far field: farther away, a clean decay.",
            "Free field: no reflections (open air, anechoic chamber), 6 dB drop per doubling. Direct field: the part of a room where the direct sound is stronger than the reflections.",
            "Reverberant field: in a hard-walled room reflections dominate, SPL is nearly uniform. Diffuse field: sound travels in all directions with equal energy. The critical distance is where direct and reverberant parts are equal."]},
        {"h": "Why dB is not loudness", "body": [
            "The ear is less sensitive to low frequencies. A 100 Hz tone at 40 dB sounds much quieter than a 1 kHz tone at 40 dB. So two sounds of the same dB can feel different.",
            "Loudness level in phon takes this into account: X phon means it feels as loud as a 1 kHz tone of X dB."]},
        {"h": "Phon and sone", "body": [
            "Phon is the unit of loudness level, so at 1 kHz phon = dB. Sone is the unit of loudness: 1 sone = 40 phon, and every +10 phon doubles the loudness.",
            "So 50 phon = 2 sone, 60 phon = 4 sone, 70 phon = 8 sone. Formula: N = 2^((L_N - 40)/10)."]},
        {"h": "Reading the equal loudness contours", "body": [
            "Each curve joins tones that sound equally loud. The curve is labelled by its dB value at 1 kHz.",
            "The curves are high at the left (low frequency needs more SPL) and dip near 3 to 4 kHz (best hearing). At high loudness they flatten.",
            "A, B and C weighting networks of a sound level meter copy the 40, 70 and 100 phon contours."]}],
    "figures": [figure("u4-f4"), figure("u4-f5")],
    "definitions": {
        "dense": "Loudness: strength of the sound sensation (sone). Loudness level: SPL in dB of an equally loud 1 kHz tone (phon). N = 2^((L_N - 40)/10). Equal loudness contours: curves of SPL against frequency joining tones of equal loudness; the ear is least sensitive at low frequency and most near 3 to 4 kHz.",
        "book": "Fletcher and Munson (1933), Robinson and Dadson (1956), ISO 226. 40 phon = 1 sone. Free field: p proportional to 1/r. Reverberant field: L_p = L_W + 10 log (Q/(4 pi r^2) + 4/R).",
        "simple": "The ear hears mid-pitched sounds best, so low sounds need to be louder in dB to feel equally loud.",
        "real": "A small phone speaker cannot reproduce 50 Hz; at the same dB, the 3 kHz ring tone sounds much louder than a 50 Hz hum."},
    "formulas": [
        {"id": "u4-t3-F1", "name": "Phon to sone", "latex": r"$$N=2^{(L_N-40)/10},\ \ L_N=40+33.22\log_{10}N$$", "symbols": [fsym(r"$N$", "loudness", "sone"), fsym(r"$L_N$", "loudness level", "phon")],
         "when": "Converting between sone and phon.", "conditions": "Above about 40 phon.", "mistakes": ["using 20 log or dB directly"]},
        {"id": "u4-t3-F2", "name": "Level in a room (source with directivity Q)", "latex": r"$$L_p=L_W+10\log_{10}\left(\frac{Q}{4\pi r^2}+\frac4R\right)$$",
         "symbols": [fsym(r"$Q$", "directivity factor (1 for a source in free space)", "-"), fsym(r"$R$", "room constant S alpha / (1 - alpha)", "m^2"), fsym(r"$r$", "distance", "m")],
         "when": "Direct plus reverberant field in a room.", "conditions": "Diffuse reverberant field.", "mistakes": ["applying -6 dB per doubling beyond the critical distance"]},
    ],
    "examples": [
        ex("u4-t3-e1", "easy", "Convert 60 phon and 80 phon to sones, and find the loudness level of 16 sones. (Practice.)",
           [{"sym": r"$L_N$", "val": "60 and 80", "unit": "phon"}], "N", "Each +10 phon doubles the loudness from 1 sone at 40 phon.",
           [S("60 phon.", r"$$N=2^{(60-40)/10}=4\ \mathrm{sone}$$"), S("80 phon.", r"$$N=2^{(80-40)/10}=16\ \mathrm{sone}$$"),
            S("16 sone.", r"$$L_N=40+33.22\log_{10}16=80\ \mathrm{phon}$$")], "4 sone, 16 sone, 80 phon",
           [C("N60", "2**((60-40)/10)", 4.0, 1e-9), C("N80", "2**((80-40)/10)", 16.0, 1e-9), C("LN", "40+33.22*log10(16)", 80.0, 0.01)]),
        ex("u4-t3-e2", "exam", "A sound at 60 phon is made 8 times as loud. Find the new loudness level. (Practice.)",
           [{"sym": r"$L_{N1}$", "val": "60", "unit": "phon"}], "L_N2", "Convert to sones, multiply by 8, convert back (three doublings = +30 phon).",
           [S("N1.", r"$$N_1=2^{2}=4\ \mathrm{sone}$$"), S("N2.", r"$$N_2=8\times4=32\ \mathrm{sone}$$"), S("Level.", r"$$L_{N2}=40+10\log_2 32=40+50=90\ \mathrm{phon}$$"),
            S("CHECK: 3 doublings = +30 phon, 60 + 30 = 90.")], "90 phon", [C("N2", "8*2**((60-40)/10)", 32.0, 1e-9), C("LN2", "40+10*log(32)/log(2)", 90.0, 1e-6)]),
    ],
    "exam": {
        "two": "Phon-sone conversion (2025), or define phon and sone, or state the property of the near, free or reverberant field.",
        "three": "Define loudness and loudness level; or state why dB is not the same as loudness.",
        "seven": "Define loudness and loudness level (or phon and sone), plot the equal loudness contours and explain them (2025 OR, 2024, 2019, 2018).",
        "mistakes": ["not labelling the contour axes (frequency log scale, SPL dB)", "forgetting that phon = dB only at 1 kHz", "saying the ear is most sensitive at low frequency",
                     "writing 1 sone = 1 phon (it is 40 phon)", "no explanation points after the figure"]},
    "recall": {
        "short": [sh("u4-t3-s1", 2, "Define phon and sone.", "Phon: loudness level, the SPL in dB of an equally loud 1 kHz tone. Sone: loudness; 1 sone = 40 phon, doubling every 10 phon."),
                  sh("u4-t3-s2", 2, "Define free sound field and reverberant field.", "Free: no reflections, 6 dB drop per doubling. Reverberant: reflections dominate in a closed room, SPL almost constant."),
                  sh("u4-t3-s3", 3, "Where is the ear most and least sensitive?", "Most sensitive at 2 to 5 kHz (dip near 3 to 4 kHz in the contours); least at low frequency, where much higher SPL is needed."),
                  sh("u4-t3-s4", 3, "What is the near field?", "The region close to the source, within about a wavelength or source size, where SPL varies erratically and the inverse square law fails.")],
        "mcq": [
            mcq("u4-t3-m1", "A sound is 70 phon. Its loudness is", ["4 sone", "8 sone", "16 sone", "2 sone"], 1,
                ["That is 60 phon.", "Correct: 2^((70-40)/10) = 8.", "That is 80 phon.", "That is 50 phon."]),
            mcq("u4-t3-m2", "A 1 kHz tone at 60 dB has a loudness level of", ["40 phon", "60 phon", "100 phon", "6 phon"], 1,
                ["That is 40 dB at 1 kHz.", "Correct: at 1 kHz phon equals dB.", "No relation.", "No relation."]),
            mcq("u4-t3-m3", "In which field does SPL fall 6 dB per doubling of distance", ["reverberant", "near", "free", "diffuse"], 2,
                ["SPL is nearly constant here.", "Erratic here.", "Correct: only the direct sound is present.", "Uniform, no decay."]),
            mcq("u4-t3-m4", "Equal loudness contours show the ear is most sensitive near", ["50 Hz", "500 Hz", "3 to 4 kHz", "15 kHz"], 2,
                ["Needs a large SPL.", "Fairly sensitive but not the best.", "Correct: curves dip here (ear canal resonance).", "Sensitivity falls again."])],
        "numerical": [{"id": "u4-t3-n1", "marks": 2, "question": "A sound of 50 phon is made 4 times as loud. Find the new loudness in sones and phon. (2025 pattern.)",
                       "steps": [S("N1 = 2 sone, N2 = 8 sone.", r"$$N_2=4\times2^{1}=8\ \mathrm{sone}$$"), S("Level.", r"$$L_N=40+10\log_2 8=70\ \mathrm{phon}$$")],
                       "answer": {"text": "8 sone, 70 phon"}, "check": [C("N2", "4*2**((50-40)/10)", 8.0, 1e-9), C("LN", "40+10*log(8)/log(2)", 70.0, 1e-6)]}]},
    "summary": {"takeaways": ["Phon = dB of the equally loud 1 kHz tone; sone: 1 sone = 40 phon, doubling per +10 phon.",
                              "N = 2^((L_N - 40)/10); 50 phon = 2, 60 = 4, 70 = 8, 80 = 16 sone.",
                              "Contours: each curve is one phon value, ear least sensitive at low frequency, most at 3 to 4 kHz, flatter at high loudness.",
                              "Near field erratic; free and direct field -6 dB per doubling; reverberant field nearly constant.",
                              "Weighting networks A, B, C follow the 40, 70, 100 phon contours."],
                "oneMinute": "Phon = dB at 1 kHz. 1 sone = 40 phon, +10 phon doubles it. Draw the contours: log frequency, SPL, curves labelled in phon, dip at 3 to 4 kHz, steep at low frequency, flatter when loud.",
                "mustDraw": ["u4-f4", "u4-f5"]},
    "pyqRefs": ["25-4b", "25-4e", "24-4c", "19-4c", "18-4b", "m24b-2", "m18b-3"],
}

# ================================================================ UNIT
UNIT = {
    "id": "u4", "no": 4, "title": "Vibration monitoring and sound fundamentals",
    "syllabus": "Data acquisition, Nyquist sampling, vibration monitoring and severity, SPL / SWL / intensity, decibels, inverse square law, sound fields, loudness",
    "blurb": "Measure vibration with a sensor, sample it at twice the top frequency, use the FFT to read the spectrum and compare it with a healthy baseline; then the language of sound: decibel levels, the 6 dB rule, sound fields and loudness contours.",
    "weight": "Q4 slot: 14 marks (2 + 2 + 3 + a 7-mark long part with OR in 2023-2025 papers)",
    "topicOrder": ["u4-t1", "u4-t2", "u4-t3"],
    "numericalTypes": [
        {"id": "N1", "name": "Sampling: f_s, record length, time and frequency resolution", "formula": r"$f_s\ge2f_{max},\ T=\dfrac{N}{f_s},\ \Delta t=\dfrac1{f_s},\ \Delta f=\dfrac1T$",
         "asked": ["24-4a"], "how": "State Nyquist, f_s = 2 f_max, then T = N / f_s, dt = 1 / f_s, df = 1 / T with units. Check dt x f_s = 1 and df x T = 1."},
        {"id": "N2", "name": "Decibel arithmetic and inverse square law", "formula": r"$L_p=20\log_{10}\dfrac p{p_0},\ \ L_2=L_1-20\log_{10}\dfrac{r_2}{r_1}$",
         "asked": ["23-4c", "24-4b"], "how": "20 log for pressure ratios, 10 log for power or intensity. Doubling distance is -6.02 dB, 10 times the distance is -20 dB. Equal sources add +3 dB."},
        {"id": "N3", "name": "Phon and sone", "formula": r"$N=2^{(L_N-40)/10}$", "asked": ["25-4b"],
         "how": "Convert phon to sone, multiply by the loudness ratio, convert back. Each doubling of loudness is +10 phon."},
        {"id": "N4", "name": "Resistance strain gauge on a pressure vessel", "formula": r"$\Delta R=GF\,\varepsilon\,R,\ \varepsilon_c=\dfrac{\sigma_c-\mu\sigma_l}{E}$", "asked": ["m26a-3b"],
         "how": "Hoop stress pd/2t, axial stress pd/4t, hoop strain with the Poisson term, then dR = GF x strain x R."}],
    "revision": {
        "formulas": [
            {"name": "Nyquist criterion", "latex": r"$f_s\ge2f_{max}$", "symbols": "f_s sampling frequency Hz; f_max highest frequency Hz"},
            {"name": "Record length, dt, df", "latex": r"$T=\dfrac N{f_s},\ \Delta t=\dfrac1{f_s},\ \Delta f=\dfrac1T$", "symbols": "N samples; T s; dt s; df Hz"},
            {"name": "SPL", "latex": r"$L_p=20\log_{10}\dfrac p{2\times10^{-5}}$", "symbols": "p rms pressure Pa"},
            {"name": "SIL and SWL", "latex": r"$L_I=10\log_{10}\dfrac I{10^{-12}},\ L_W=10\log_{10}\dfrac W{10^{-12}}$", "symbols": "I W/m^2; W watt"},
            {"name": "Inverse square law", "latex": r"$I=\dfrac W{4\pi r^2},\ \Delta L=-20\log_{10}\dfrac{r_2}{r_1}$", "symbols": "-6.02 dB per doubling of r"},
            {"name": "Phon to sone", "latex": r"$N=2^{(L_N-40)/10}$", "symbols": "N sone; L_N phon; 1 sone = 40 phon"},
            {"name": "Strain gauge", "latex": r"$\Delta R=GF\,\varepsilon\,R$", "symbols": "GF gauge factor; epsilon strain; R ohm"}],
        "definitions": [
            {"term": "Nyquist theorem", "def": "The sampling frequency must be at least twice the highest frequency in the signal."},
            {"term": "Aliasing", "def": "A false low frequency created when the sampling rate is below twice the highest frequency; prevented by a low-pass filter before the ADC."},
            {"term": "FFT", "def": "Fast Fourier Transform: converts a time-domain record into a frequency spectrum in N log2 N operations."},
            {"term": "Vibration signature", "def": "The spectrum of a machine when healthy; later spectra are compared with it."},
            {"term": "Sound pressure level", "def": "20 log10 (p / 20 micro-pascal) in dB."},
            {"term": "Audible range", "def": "20 Hz to 20 kHz; 20 micro-pascal (0 dB) to 20 Pa (120 dB)."},
            {"term": "Phon and sone", "def": "Phon: loudness level, dB of the equally loud 1 kHz tone. Sone: loudness; 1 sone = 40 phon and +10 phon doubles it."},
            {"term": "Free field and reverberant field", "def": "Free: no reflections, -6 dB per doubling. Reverberant: reflections dominate, SPL nearly constant."}],
        "mustDraw": [{"title": "Data acquisition block diagram", "hint": "machine, transducer, signal conditioner with anti-alias filter, ADC, computer or FFT analyser, display"},
                     {"title": "Time waveform and spectrum", "hint": "two sines added on the left, two spectrum lines on the right"},
                     {"title": "Equal loudness contours", "hint": "log frequency 20 Hz to 16 kHz, SPL 0 to 120 dB, curves for threshold, 20, 40, 60, 80, 100 phon, dip at 3 to 4 kHz"},
                     {"title": "Sphere spreading for the 6 dB proof", "hint": "point source, spheres r and 2r, area 4 pi r^2"}],
        "twoMarkers": [
            {"q": "State the Nyquist theorem.", "a": "f_s >= 2 f_max; otherwise aliasing."},
            {"q": "Reference pressure for SPL?", "a": "20 micro-pascal (2e-5 Pa), 0 dB."},
            {"q": "Audible frequency range?", "a": "20 Hz to 20 kHz."},
            {"q": "50 phon is how many sones, and 4 times as loud is what level?", "a": "2 sone; 8 sone, 70 phon."},
            {"q": "Level change when distance doubles in a free field?", "a": "-6.02 dB (20 log 2)."},
            {"q": "What is an anechoic chamber?", "a": "A room lined with absorbing wedges, giving a free field with no reflections."}],
        "sevenMarkers": [
            {"title": "Data acquisition process", "steps": ["Plan: quantity, points, f_max", "Transducer mounted", "Signal conditioner and anti-alias filter", "ADC at f_s >= 2 f_max", "Record N samples, window", "FFT processing", "Display, store, compare with baseline"], "keywords": ["Nyquist", "ADC", "anti-aliasing", "FFT", "baseline"]},
            {"title": "Nyquist numerical", "steps": ["State theorem", "f_s = 2 f_max", "T = N / f_s", "dt = 1 / f_s", "df = 1 / T"], "keywords": ["f_s", "T", "dt", "df"]},
            {"title": "Vibration signature analysis", "steps": ["Define signature and baseline", "Procedure: measure, FFT, compare, trend", "Fault frequencies 1x, 2x, mesh, bearing", "Severity ISO 10816", "Advantages"], "keywords": ["baseline", "1x unbalance", "2x misalignment", "trend"]},
            {"title": "Seven definitions (SPL, SWL, SIL, thresholds, fields)", "steps": ["SPL 20 log p/p0", "SWL 10 log W/W0", "SIL 10 log I/I0", "20 Hz to 20 kHz", "20 micro-pascal and 20 Pa", "free, near, reverberant field"], "keywords": ["2e-5 Pa", "1e-12", "dB"]},
            {"title": "6 dB proof", "steps": ["L_I = 10 log I/I0", "I = W / 4 pi r^2", "ratio r1^2 / r2^2", "-20 log 2 = -6.02 dB"], "keywords": ["4 pi r^2", "6.02 dB"]},
            {"title": "Equal loudness contours", "steps": ["Define loudness, loudness level, phon, sone", "Plot axes and curves", "1 kHz anchor", "low-frequency insensitivity", "peak sensitivity at 3 to 4 kHz", "flattening at high level"], "keywords": ["phon", "sone", "1 kHz", "ISO 226"]}],
        "checklist": ["Write the formula with the reference value first", "State Nyquist before any sampling number", "Units: Hz, s, dB, Pa, W, W/m^2", "20 log for pressure, 10 log for power", "Label contour axes and curves in phon", "Draw the block diagram with the anti-aliasing filter"]},
    "map": [
        {"h": "Loudness contours and phon-sone: 8 times (25-4b, 25-4e, 24-4c, 19-4c, 18-4b, m24b-2, m18b-3)", "sub": ["25-4e, 24-4c, 19-4c, 18-4b, m24b-2, m18b-3: draw and explain the contours", "25-4b: phon to sone numerical"]},
        {"h": "Sound definitions: 6 times (24-4b, 23-4b, 19-4b, m25b-2, m19a-1, 23-4c)", "sub": ["Seven short definitions every year", "23-4c: the 6 dB proof"]},
        {"h": "Sampling and data acquisition: 5 times (24-4a, 19-4a, 25-4d, m26a-3a, m26a-3b)", "sub": ["24-4a: the Nyquist numerical", "25-4d, m26a-3a: DAQ block diagram", "m26a-3b: strain gauge"]},
        {"h": "FFT, time and frequency domain, signature analysis: 5 times (25-4c, 24-3a, 23-3a, 23-4a, 19-4a)", "sub": ["25-4c and 24-3a: FFT", "23-4a and 19-4a: signature analysis"]}],
}


def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


dump("unit.json", UNIT)
dump("topic-1.json", T1)
dump("topic-2.json", T2)
dump("topic-3.json", T3)
dump("pyq-solutions.json", P_ordered)
print("written", len(P_ordered), "entries")
