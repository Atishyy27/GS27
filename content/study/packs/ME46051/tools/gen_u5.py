import json, os
from math import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "units", "u5")
os.makedirs(OUT, exist_ok=True)


def n(x, d=2):
    return f"{x:.{d}f}"


def st(say, latex=None):
    d = {"say": say}
    if latex:
        d["latex"] = latex
    return d


def ck(name, py, expect, tol=0.01):
    return {"name": name, "py": py, "expect": round(expect, 6), "tol": tol}


def add(*L):
    return 10 * log10(sum(10 ** (l / 10) for l in L))


# ---------- weighting values (IEC formulas, computed) ----------
def wA(f):
    r = 12194 ** 2 * f ** 4 / ((f * f + 20.6 ** 2) * sqrt((f * f + 107.7 ** 2) * (f * f + 737.9 ** 2)) * (f * f + 12194 ** 2))
    return 20 * log10(r) + 2.0


def wB(f):
    r = 12194 ** 2 * f ** 3 / ((f * f + 20.6 ** 2) * sqrt(f * f + 158.5 ** 2) * (f * f + 12194 ** 2))
    return 20 * log10(r) + 0.17


def wC(f):
    r = 12194 ** 2 * f ** 2 / ((f * f + 20.6 ** 2) * (f * f + 12194 ** 2))
    return 20 * log10(r) + 0.06


FREQS = [31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000]


def r1(x):
    v = round(x, 1)
    return "0.0" if v == 0 else f"{v:+.1f}"


WROWS = " \\\\ ".join(
    f"{f:g} & {r1(wA(f))} & {r1(wB(f))} & {r1(wC(f))}" for f in FREQS)
WTABLE = r"$$\begin{array}{c|c|c|c} f\,(\mathrm{Hz}) & A\,(\mathrm{dB}) & B\,(\mathrm{dB}) & C\,(\mathrm{dB}) \\ \hline " + WROWS + r"\end{array}$$"


# ---------- OSHA dose ----------
def Tperm(L, ex=5, ref=90):
    return 8 / 2 ** ((L - ref) / ex)


def dose_py(L, H, ex=5, ref=90):
    return "+".join(f"{h}/(8/2**(({l}-{ref})/{ex}))" for l, h in zip(L, H))


def dose_sol(L, H, unclear=None):
    T = [Tperm(l) for l in L]
    parts = [h / t for h, t in zip(H, T)]
    D = sum(parts)
    D3 = sum(h / Tperm(l, 3, 90) for l, h in zip(L, H))
    twa = 90 + 5 / log10(2) * log10(D)
    rows = " \\\\ ".join(
        f"{l} & {h:g} & {n(t, 3)} & {n(p, 4)}" for l, h, t, p in zip(L, H, T, parts))
    table = r"$$\begin{array}{c|c|c|c} L\,[\mathrm{dB(A)}] & C_i\,(\mathrm{h}) & T_i\,(\mathrm{h}) & C_i/T_i \\ \hline " + rows + r"\end{array}$$"
    given = ["$L_i=" + ",\\ ".join(str(l) for l in L) + "\\ \\mathrm{dB(A)}$",
             "$C_i=" + ",\\ ".join(f"{h:g}" for h in H) + "\\ \\mathrm{h}$",
             "Standard: OSHA, criterion 90 dB(A) for 8 h, exchange rate 5 dB"]
    ass = ["OSHA permissible limit used: 8 h at 90 dB(A), time halves for every 5 dB above 90 dB(A) (OSHA 29 CFR 1910.95 exchange rate). The question names OSHA, so the 5 dB rule is used, not the 3 dB rule of NIOSH/ISO.",
           "All four levels are above 90 dB(A), so each one counts. Total exposure time is " + f"{sum(H):g}" + " h."]
    if unclear:
        ass.append(unclear)
    sol = {
        "asks": "Define daily noise dose, then find it for the given four exposures using the OSHA permissible times, and say whether it exceeds 1 (100 percent).",
        "terms": [
            {"t": "dB(A)", "d": "Sound level measured with the A-weighting network, which imitates the ear. OSHA limits are in dB(A)."},
            {"t": "OSHA", "d": "Occupational Safety and Health Administration (USA). Its permissible exposure limit is 90 dB(A) for 8 hours."},
            {"t": "Exchange rate", "d": "The rise in level (5 dB for OSHA) that halves the permitted exposure time."},
            {"t": "C_i and T_i", "d": "C_i is the actual time at level i; T_i is the permitted time at level i."}],
        "given": given,
        "find": ["Daily noise dose D", "Is D > 1 (limit exceeded)?"],
        "formulas": [
            {"name": "Permissible time (OSHA, 5 dB rule)", "latex": r"$$T_i=\frac{8}{2^{(L_i-90)/5}}\ \mathrm{h}$$", "where": "T_i permissible hours at level L_i; L_i level in dB(A); 8 h at 90 dB(A) is the base"},
            {"name": "Daily noise dose", "latex": r"$$D=\sum_i\frac{C_i}{T_i}$$", "where": "C_i actual exposure hours at level i; T_i permissible hours at that level; D is a pure number, D = 1 means 100 percent of the allowance"},
            {"name": "Equivalent 8 h level (extra)", "latex": r"$$L_{TWA}=90+\frac{5}{\log_{10}2}\log_{10}D=90+16.61\log_{10}D$$", "where": "L_TWA the steady 8 h level that gives the same dose, dB(A)"}],
        "why": "Hearing damage adds up through the day. A level above 90 dB(A) uses up a fraction of the day's allowance: C_i/T_i. If all the fractions add to more than 1, the worker has taken more noise than the standard allows, even if no single exposure is over its own limit.",
        "steps": [
            st("Step I: Definition. Daily noise dose is the sum of the ratios of the actual exposure time to the permissible exposure time at each noise level, D = sum of C_i/T_i. D > 1 (100 percent) means the limit is exceeded. Why: each level uses up its own fraction of the safe daily allowance.", r"$$D=\sum_i \frac{C_i}{T_i}$$"),
            st("Step II: Standard used. OSHA allows 8 h at 90 dB(A) and halves the time for every 5 dB above that. Why: the ear needs recovery time, and OSHA fixes a 5 dB exchange rate.", r"$$T_i=\frac{8}{2^{(L_i-90)/5}}$$"),
            st("Step III: Permissible time at each level. Why: this converts each level into hours of allowance.", "$$" + "\\quad ".join(f"T({l})=\\frac{{8}}{{2^{{({l}-90)/5}}}}={n(t, 3)}\\ \\mathrm{{h}}" for l, t in zip(L, T)) + "$$"),
            st("Step IV: Fraction used by each exposure, C_i/T_i. Why: the dose is the sum of these fractions. Table:", table),
            st("Step V: Add the fractions. Why: allowances add up.", "$$D=" + "+".join(n(p, 4) for p in parts) + "=" + n(D, 3) + "$$"),
            st("Step VI: Conclusion. D = " + n(D, 3) + " > 1, so the daily noise dose (" + n(D * 100, 0) + " percent of the allowance) EXCEEDS the OSHA limit. Equivalent 8 h level is " + n(twa, 1) + " dB(A), above 90 dB(A). The worker is over-exposed and needs control (engineering first, then ear protection, job rotation).", "$$L_{TWA}=90+16.61\\log_{10}(" + n(D, 3) + ")=" + n(twa, 1) + "\\ \\mathrm{dB(A)}$$"),
            st("CHECK: every level is above 90 dB(A), so each T_i is below 8 h and each C_i/T_i is positive. Spot checks: at 95 dB(A) T = 4 h (one halving) and at 100 dB(A) T = 2 h. If I used the 3 dB rule I would get D = " + n(D3, 2) + ", even larger, so the conclusion 'exceeded' holds either way.")],
        "answer": "D = " + n(D, 3) + " (" + n(D * 100, 0) + " percent) > 1, so the daily noise dose EXCEEDS the OSHA limit. Equivalent 8 h level = " + n(twa, 1) + " dB(A).",
        "checklist": ["definition: D = sum of C_i/T_i, D > 1 means exceeded", "OSHA rule stated: 90 dB(A) for 8 h, halve the time every 5 dB", "T_i computed for every level", "C_i/T_i table and the sum", "clear conclusion: exceeded or not"],
        "assumptions": ass,
        "explain": ["Think of the day's safe noise as one full glass (D = 1). Each exposure pours in a fraction.", "Louder noise fills the glass faster: 5 dB louder halves the time that fills it.", "OSHA starts counting at 90 dB(A); NIOSH starts at 85 dB(A) and halves every 3 dB, which is stricter."],
        "examTip": "Write the definition and the rule T = 8 / 2^((L-90)/5) first, then a table. The conclusion line (D = ... > 1, exceeded) carries marks.",
        "figureHint": "Draw the 4-column table L, C_i, T_i, C_i/T_i with a total row. Optional small sketch: permissible time halving at 90, 95, 100, 105 dB(A)."}
    chk = [ck("T(" + str(L[0]) + ")", f"8/2**(({L[0]}-90)/5)", T[0], 0.001),
           ck("T(" + str(L[1]) + ")", f"8/2**(({L[1]}-90)/5)", T[1], 0.001),
           ck("D total", dose_py(L, H), D, 0.001),
           ck("L_TWA", f"90+5/log10(2)*log10({dose_py(L, H)})", twa, 0.01)]
    return sol, chk


# ================= PYQ SOLUTIONS =================
SOL = {}


def E(topic, kind, rt, of, note, sol, check=None):
    d = {"topic": topic, "kind": kind, "repeat": {"type": rt, "of": of, "note": note}, "solution": sol}
    if check:
        d["check"] = check
    return d


# ---- 25-4a ----
t12 = add(68, 71)
tn = t12 + 1.5
L3 = 10 * log10(10 ** (tn / 10) - 10 ** (t12 / 10))
SOL["25-4a"] = E("u5-t2", "numerical", "none", None,
    "Head of the 'combining SPLs' type. 18-4a is a concept twin (octave bands added).",
    {"asks": "Two sources give 68 dB and 71 dB. Adding a third source raises the total by 1.5 dB. Find the level of the third source by adding on the power scale and subtracting.",
     "terms": [{"t": "SPL", "d": "Sound pressure level, L = 10 log10 (p^2 / p_ref^2) in dB, p_ref = 20 micro Pa."}],
     "given": ["$L_1=68\\ \\mathrm{dB},\\ L_2=71\\ \\mathrm{dB}$", "Total rises by $1.5\\ \\mathrm{dB}$ after adding source 3"],
     "find": ["$L_3$"],
     "formulas": [{"name": "Combining levels", "latex": r"$$L_T=10\log_{10}\sum_i 10^{L_i/10}$$", "where": "L_i level of source i in dB; L_T total in dB"},
                  {"name": "Subtracting a level", "latex": r"$$L_3=10\log_{10}\left(10^{L_{new}/10}-10^{L_{12}/10}\right)$$", "where": "L_new total after adding source 3; L_12 total of sources 1 and 2"}],
     "why": "Decibels are logarithms, so levels cannot be added directly. Sound powers (intensities) add. Convert each level back to a power ratio 10^(L/10), add or subtract, and convert back to dB.",
     "steps": [
         st("Step I: Total of the first two sources. Why: powers add, not dB.", r"$$L_{12}=10\log_{10}\left(10^{6.8}+10^{7.1}\right)=10\log_{10}(" + n(10 ** 6.8 + 10 ** 7.1, 0) + ")=" + n(t12, 3) + r"\ \mathrm{dB}$$"),
         st("Step II: New total. Why: the question says the total rises by 1.5 dB.", r"$$L_{new}=" + n(t12, 3) + "+1.5=" + n(tn, 3) + r"\ \mathrm{dB}$$"),
         st("Step III: Power of the third source = new total power minus old power. Why: the third source adds only its own power.", r"$$10^{L_3/10}=10^{" + n(tn / 10, 4) + "}-10^{" + n(t12 / 10, 4) + "}=" + n(10 ** (tn / 10), 0) + "-" + n(10 ** (t12 / 10), 0) + "=" + n(10 ** (tn / 10) - 10 ** (t12 / 10), 0) + "$$"),
         st("Step IV: Back to dB. Why: the answer must be a level.", r"$$L_3=10\log_{10}(" + n(10 ** (tn / 10) - 10 ** (t12 / 10), 0) + ")=" + n(L3, 2) + r"\ \mathrm{dB}$$"),
         st("CHECK: adding 68.92 dB to 72.76 dB must give 74.26 dB (+1.5 dB). Power ratio new/old = 10^0.15 = 1.413, so the third source is 0.413 of the old power: 10 log10(0.413) = -3.84 dB below 72.76 dB = 68.92 dB. It is less than 71 dB and close to 68 dB, as expected for a small rise.", r"$$10\log_{10}(10^{0.15}-1)+72.764=" + n(10 * log10(10 ** 0.15 - 1) + t12, 2) + r"\ \mathrm{dB}$$")],
     "answer": "L3 = " + n(L3, 2) + " dB (sources 1 and 2 together give " + n(t12, 2) + " dB; new total " + n(tn, 2) + " dB).",
     "checklist": ["convert levels to power with 10^(L/10)", "L12 = 72.76 dB", "new total = L12 + 1.5", "subtract powers, not dB", "L3 = 68.92 dB"],
     "assumptions": ["The 1.5 dB rise is measured on the total of the first two sources (72.76 dB)."],
     "explain": ["dB is like the pH scale: it is logarithmic, so you cannot add 68 + 71.", "Two equal sources add only 3 dB. A third source 3.8 dB below the existing total adds 1.5 dB."],
     "examTip": "Do not write 71 + 68. Show 10^(L/10) for each and the final subtraction of powers."},
    [ck("L12", "10*log10(10**6.8+10**7.1)", t12, 0.001),
     ck("L3", "10*log10(10**((10*log10(10**6.8+10**7.1)+1.5)/10)-(10**6.8+10**7.1))", L3, 0.001),
     ck("L3 short", "10*log10(10**0.15-1)+10*log10(10**6.8+10**7.1)", L3, 0.001)])

# ---- background noise (23-5a, m18a-1) ----
bgv = [88, 90, 87]
bgc = [10 ** (l / 10) - 10 ** 8.6 for l in bgv]
bgtot = 10 * log10(sum(bgc))
naive = add(88, 90, 87)


def bg_sol():
    return {"asks": "Each machine was measured alone with the 86 dB background noise present. Remove the background from each reading, then combine the three machines to get their overall SPL.",
            "terms": [{"t": "Background noise", "d": "Noise at the measuring point when the machines are switched off (86 dB here)."},
                      {"t": "SPL", "d": "Sound pressure level in dB re 20 micro Pa."}],
            "given": ["$L_{1+b}=88,\\ L_{2+b}=90,\\ L_{3+b}=87\\ \\mathrm{dB}$", "$L_b=86\\ \\mathrm{dB}$ (machines off)"],
            "find": ["Overall SPL of the three machines without background"],
            "formulas": [{"name": "Background correction", "latex": r"$$L_s=10\log_{10}\left(10^{L_{s+b}/10}-10^{L_b/10}\right)$$", "where": "L_(s+b) reading with machine and background; L_b background alone; L_s machine alone, dB"},
                         {"name": "Combining levels", "latex": r"$$L_T=10\log_{10}\sum_i 10^{L_i/10}$$", "where": "L_i corrected level of machine i, dB"}],
            "why": "Each reading is machine plus background. Powers add, so the machine alone is the reading's power minus the background's power. Do this for every machine first, then add the three machine powers.",
            "steps": [
                st("Step I: Background as a power ratio. Why: dB cannot be subtracted directly.", r"$$10^{86/10}=10^{8.6}=" + n(10 ** 8.6 / 1e6, 3) + r"\times10^{6}$$"),
                st("Step II: Machine 1 alone. Why: remove the background power from the reading's power.", r"$$L_1=10\log_{10}(10^{8.8}-10^{8.6})=10\log_{10}(" + n(bgc[0] / 1e6, 3) + r"\times10^6)=" + n(10 * log10(bgc[0]), 2) + r"\ \mathrm{dB}$$"),
                st("Step III: Machine 2 alone.", r"$$L_2=10\log_{10}(10^{9.0}-10^{8.6})=10\log_{10}(" + n(bgc[1] / 1e6, 3) + r"\times10^6)=" + n(10 * log10(bgc[1]), 2) + r"\ \mathrm{dB}$$"),
                st("Step IV: Machine 3 alone.", r"$$L_3=10\log_{10}(10^{8.7}-10^{8.6})=10\log_{10}(" + n(bgc[2] / 1e6, 3) + r"\times10^6)=" + n(10 * log10(bgc[2]), 2) + r"\ \mathrm{dB}$$"),
                st("Step V: Combine the three corrected machines. Why: the machines run together, so their powers add.", r"$$L_T=10\log_{10}\left[(" + n(bgc[0] / 1e6, 3) + "+" + n(bgc[1] / 1e6, 3) + "+" + n(bgc[2] / 1e6, 3) + r")\times10^6\right]=10\log_{10}(" + n(sum(bgc) / 1e6, 3) + r"\times10^6)=" + n(bgtot, 2) + r"\ \mathrm{dB}$$"),
                st("CHECK: each corrected level is below its reading (88 to 83.67, 90 to 87.80, 87 to 80.13), the total 89.72 dB is above the loudest machine alone (87.80) and below the uncorrected sum of the readings (" + n(naive, 2) + " dB, which wrongly counts the background three times).")],
            "answer": "Overall SPL of the three machines = " + n(bgtot, 2) + " dB (corrected levels " + n(10 * log10(bgc[0]), 2) + ", " + n(10 * log10(bgc[1]), 2) + ", " + n(10 * log10(bgc[2]), 2) + " dB).",
            "checklist": ["write L_s = 10 log(10^(Ls+b/10) - 10^(Lb/10))", "correct each machine separately", "convert to power and add", "answer 89.72 dB"],
            "assumptions": ["Each reading (88, 90, 87 dB) includes the 86 dB background, so the background is removed from every reading before adding. Machine 1 is only 2 dB above the background, so its corrected value is less accurate (a real test would say 'low margin')."],
            "explain": ["The background is always there. A reading of 88 dB with a background of 86 dB means the machine itself is much quieter than 88 dB.", "The closer the reading is to the background, the bigger the correction (2 dB gap gives 4.33 dB correction, 4 dB gap gives 2.20 dB)."],
            "examTip": "Show the 10^(L/10) values. The three subtractions and the final sum are the marks."}


bgchk = [ck("L1 alone", "10*log10(10**8.8-10**8.6)", 10 * log10(bgc[0]), 0.001),
         ck("L2 alone", "10*log10(10**9-10**8.6)", 10 * log10(bgc[1]), 0.001),
         ck("L3 alone", "10*log10(10**8.7-10**8.6)", 10 * log10(bgc[2]), 0.001),
         ck("overall", "10*log10((10**8.8-10**8.6)+(10**9-10**8.6)+(10**8.7-10**8.6))", bgtot, 0.001)]
SOL["23-5a"] = E("u5-t2", "numerical", "none", None, "Background-noise subtraction type. m18a-1 (MST 2018) is the exact same data.", bg_sol(), bgchk)
SOL["m18a-1"] = E("u5-t2", "numerical", "exact", "23-5a", "Same data and wording as 23-5a (Dec 2023). Written here for the MST, 10 marks.", bg_sol(), bgchk)

# ---- dose entries ----
D_DATA = {
    "25-5d": ([94, 98, 97, 103], [2, 1.5, 1, 1], "none", None, "Head of the daily noise dose type (4 end-sems and 1 MST repeat it with new numbers).", None),
    "24-5b": ([92, 98, 97, 103], [2.5, 1.5, 1, 1], "concept", "25-5d", "Same method, levels 92, 98, 97, 103 and times 2.5, 1.5, 1, 1.", "The scan digits 98 and 1.5 are slightly blurry (read with moderate confidence). If a digit differs, only that row of the table changes."),
    "23-5b": ([92, 95, 97, 102], [2, 1, 1, 2], "concept", "25-5d", "Same method, levels 92, 95, 97, 102 and times 2, 1, 1, 2.", None),
    "19-5b": ([92, 95, 97, 102], [2, 1, 1, 2], "exact", "23-5b", "Exactly the same data as 23-5b (Dec 2023).", None),
    "18-4c": ([92, 95, 97, 102], [3, 2, 2, 1], "concept", "25-5d", "Same method, times 3, 2, 2, 1 h (total 8 h).", None),
}
for qid, (L, H, rt, of, note, unc) in D_DATA.items():
    s, c = dose_sol(L, H, unc)
    SOL[qid] = E("u5-t1", "mixed", rt, of, note, s, c)

# ---- 18-4a ----
bands = [(250, 93), (500, 94), (2000, 96), (4000, 96), (8000, 93)]
bs = sum(10 ** (l / 10) for f, l in bands)
LT = 10 * log10(bs)
p0 = 20e-6
p2 = p0 ** 2 * bs
brow = " \\\\ ".join(f"{f} & {l} & {n(10 ** (l / 10) / 1e9, 4)}" for f, l in bands)
btab = r"$$\begin{array}{c|c|c} f\,(\mathrm{Hz}) & L\,(\mathrm{dB}) & 10^{L/10}\ (\times10^{9}) \\ \hline " + brow + r"\end{array}$$"
SOL["18-4a"] = E("u5-t2", "mixed", "concept", "25-4a", "Definition of SPL plus adding octave-band levels (same method as 25-4a, different data).",
    {"asks": "Define sound pressure level, then add the five octave-band levels of the lathe to get the total level and the total mean square pressure.",
     "terms": [{"t": "SPL", "d": "Sound pressure level, the log measure of the rms sound pressure."}, {"t": "Octave band", "d": "A frequency band whose upper edge is twice its lower edge, named by its centre frequency."}, {"t": "Mean square pressure", "d": "Average of p^2 over time, in Pa^2. It is proportional to sound power."}],
     "given": ["Octave band levels: 93 dB (250 Hz), 94 dB (500 Hz), 96 dB (2000 Hz), 96 dB (4000 Hz), 93 dB (8000 Hz)", "$p_{ref}=20\\ \\mu\\mathrm{Pa}=2\\times10^{-5}\\ \\mathrm{Pa}$"],
     "find": ["Total SPL", "Total mean square pressure $p^2$"],
     "formulas": [{"name": "SPL", "latex": r"$$L_p=10\log_{10}\frac{p^2}{p_{ref}^2}=20\log_{10}\frac{p}{p_{ref}}$$", "where": "p rms sound pressure (Pa); p_ref = 2e-5 Pa reference; L_p in dB"},
                  {"name": "Total mean square pressure", "latex": r"$$p^2=p_{ref}^2\sum_i 10^{L_i/10}$$", "where": "L_i band level in dB; p^2 in Pa^2"}],
     "why": "Bands do not overlap, so their mean square pressures add. Each band level gives its p^2 from the definition of SPL. Adding p^2 gives the total p^2, and the total SPL follows.",
     "steps": [
         st("Step I: Definition. Sound pressure level is 10 times the log to base 10 of the ratio of the mean square sound pressure to the square of the reference pressure 20 micro Pa, expressed in dB. Why: the ear responds to a huge range of pressure, so a log scale is used.", r"$$L_p=10\log_{10}\frac{p^2}{p_{ref}^2},\quad p_{ref}=2\times10^{-5}\ \mathrm{Pa}$$"),
         st("Step II: Band pressures as ratios p^2/p_ref^2 = 10^(L/10). Why: this inverts the definition of SPL.", btab),
         st("Step III: Sum of the ratios. Why: mean square pressures of separate bands add.", r"$$\sum 10^{L_i/10}=" + n(bs / 1e9, 4) + r"\times10^{9}$$"),
         st("Step IV: Total mean square pressure.", r"$$p^2=(2\times10^{-5})^2\times" + n(bs / 1e9, 4) + r"\times10^{9}=4\times10^{-10}\times" + n(bs / 1e9, 4) + r"\times10^{9}=" + n(p2, 3) + r"\ \mathrm{Pa^2}$$"),
         st("Step V: Overall level and rms pressure (for information).", r"$$L_T=10\log_{10}(" + n(bs / 1e9, 4) + r"\times10^9)=" + n(LT, 2) + r"\ \mathrm{dB},\qquad p_{rms}=\sqrt{" + n(p2, 3) + "}=" + n(sqrt(p2), 3) + r"\ \mathrm{Pa}$$"),
         st("CHECK: the total 101.60 dB is above the loudest band (96 dB) and below 96 + 10 log10(5) = 103 dB (five bands). p^2 from L_T directly: 4e-10 x 10^10.16 = " + n(p0 ** 2 * 10 ** (LT / 10), 3) + " Pa^2, the same.")],
     "answer": "Total mean square pressure p^2 = " + n(p2, 3) + " Pa^2 (p_rms = " + n(sqrt(p2), 3) + " Pa, total SPL = " + n(LT, 2) + " dB).",
     "checklist": ["SPL definition with p_ref = 20 micro Pa", "10^(L/10) for each band", "sum of the five values", "multiply by p_ref^2 to get Pa^2", "answer 5.786 Pa^2"],
     "assumptions": ["Only the five bands printed in the question are used (no 1000 Hz band is given, so it is taken as not present or negligible).", "p_ref = 20 micro Pa for air."],
     "explain": ["The band levels are in dB, which hides the actual pressure. 10^(L/10) undoes the log.", "A level of 101.6 dB corresponds to only about 2.4 Pa rms, tiny compared with 101325 Pa atmospheric pressure."],
     "examTip": "Write the definition first (2 to 3 marks). Then a clear table of 10^(L/10). Units of p^2 are Pa^2.",
     "figureHint": "Table of f, L and 10^(L/10) for the five bands with a total row."},
    [ck("sum of ratios", "10**9.3+10**9.4+10**9.6+10**9.6+10**9.3", bs, 1e5),
     ck("total SPL", "10*log10(10**9.3+10**9.4+10**9.6+10**9.6+10**9.3)", LT, 0.001),
     ck("p^2", "(20e-6)**2*(10**9.3+10**9.4+10**9.6+10**9.6+10**9.3)", p2, 0.001)])

# ---- theory: weighting networks ----
def wt_sol(depth):
    steps = [
        st("Definition. A weighting network is an electronic filter in a sound level meter that adjusts the reading at each frequency so that the meter responds like the human ear."),
        st("Need. The ear is not equally sensitive at all frequencies: it is most sensitive between about 2 and 5 kHz and much less sensitive at low frequencies (equal loudness contours). A flat (linear) meter would treat 50 Hz and 3000 Hz as equally loud and over-rate low-frequency noise. Why: one reading must match how loud or how harmful the noise is."),
        st("Standard networks make readings from different meters and laws comparable. Result is quoted as dB(A), dB(B) or dB(C)."),
        st("A-network: follows the inverse of the 40 phon equal loudness contour, so it cuts low frequencies strongly (-26.2 dB at 63 Hz) and gives a small rise at 2 to 4 kHz. Used for low and medium levels (below about 55 dB). It matches hearing damage and annoyance best, so it is the most used: OSHA, daily noise dose and community noise limits are all in dB(A)."),
        st("B-network: follows the 70 phon contour, medium levels (55 to 85 dB). Cuts low frequencies less than A. Now rarely used."),
        st("C-network: follows the 100 phon contour, for loud sounds above about 85 dB. Almost flat from 63 Hz to 4 kHz (within 1 dB), so it measures the real level including low frequencies. Used for peak and low-frequency heavy machinery noise. If dB(C) is much higher than dB(A), the noise has strong low-frequency content."),
        st("D-network (and Z): D is a special weighting for aircraft (jet) noise with extra boost in the 1 to 10 kHz region. Z (linear) is flat from 10 Hz to 20 kHz and is used for spectrum analysis."),
        st("Weighting values at octave centre frequencies (computed from the IEC formulas):", WTABLE),
        st("CHECK: all three networks are 0 dB at 1000 Hz. A cuts low frequencies the most, C the least. A reading of 90 dB(A) is not the same as 90 dB(C) unless the noise sits near 1 kHz.")]
    if depth == "short":
        steps = [steps[0], steps[1], steps[3], steps[4], steps[5], steps[8]]
    return {"asks": "Explain why a sound level meter needs weighting networks and describe A, B, C (and D) networks with their use.",
            "terms": [{"t": "Phon", "d": "Unit of loudness level: a sound is N phon if it sounds as loud as an N dB tone at 1 kHz."},
                      {"t": "Equal loudness contour", "d": "Curve of SPL against frequency that sounds equally loud to the ear."},
                      {"t": "SPL", "d": "Sound pressure level in dB."}],
            "why": "The ear hears mid frequencies better than low or very high ones. A weighting network applies the opposite of the ear's contour so that a single dB number tracks perceived loudness and damage risk.",
            "steps": steps,
            "answer": "Weighting networks make the meter respond like the ear. A (40 phon, low levels, most used, dB(A)), B (70 phon, medium), C (100 phon, loud, nearly flat), D (aircraft); all are 0 dB at 1 kHz.",
            "checklist": ["definition of weighting network", "reason: ear sensitivity varies with frequency", "A, B, C with phon contours", "level range or application of each", "table or sketch of response curves"],
            "explain": ["Imagine a bass-heavy sound at 50 Hz and a 3 kHz whistle of the same pressure. The whistle sounds much louder. The A network gives the 50 Hz sound a big negative correction (about -30 dB) so the reading agrees with what you hear."],
            "examTip": "Draw the three response curves (A, B, C) against log frequency, all crossing 0 dB at 1000 Hz. That drawing is worth about 2 of the 7 marks.",
            "figureHint": "Axes: frequency (log scale, 31.5 Hz to 8 kHz) and relative response (dB, +5 to -40). Curves: A (steepest low cut), B, C (almost flat), crossing 0 dB at 1 kHz. See figure u5-t2-f1."}


SOL["25-5e"] = E("u5-t2", "theory", "none", None, "Head of the weighting-network type. Repeated in 23-5c, 19-5c (exact) and 18-5c, m24b-3 (concept: shorter or with applications).", wt_sol("full"))
SOL["23-5c"] = E("u5-t2", "theory", "exact", "25-5e", "Same words as 25-5e.", wt_sol("full"))
SOL["19-5c"] = E("u5-t2", "theory", "exact", "25-5e", "Same words as 25-5e.", wt_sol("full"))
s18 = wt_sol("full")
s18["asks"] = "Write a note on the weighting networks and give where each is applied."
s18["steps"] = s18["steps"][:2] + s18["steps"][3:8] + [
    st("Areas of application: A for occupational noise, hearing damage risk, OSHA limits, environmental and community noise, machinery and vehicles. B for medium-level sounds (now almost obsolete). C for peak levels, loud machinery, music and noise with low-frequency content (compare dB(C) with dB(A)). D for aircraft noise near airports. Z/linear for narrow-band and spectrum analysis."),
    s18["steps"][8]]
s18["checklist"] = ["list of A, B, C, D (and Z)", "phon contour of each", "area of application of each", "response curves or table"]
s18["assumptions"] = ["Marks are not printed for this part (18-5c); it is answered as a 7-mark note."]
SOL["18-5c"] = E("u5-t2", "theory", "concept", "25-5e", "Same topic, adds the 'areas of application' line. Marks not printed.", s18)
s24 = wt_sol("short")
s24["asks"] = "Write a short note (5 marks) on weighting networks in sound measurement."
SOL["m24b-3"] = E("u5-t2", "theory", "concept", "25-5e", "MST version, 5 marks: use the short list (need, A, B, C, check).", s24)

# ---- 24-5a: constant bandwidth vs constant percentage ----
SOL["24-5a"] = E("u5-t2", "theory", "none", None, "Asked once. Link: octave and 1/3 octave bands (24-5c) are the constant percentage type.",
    {"asks": "Compare constant bandwidth filters and constant percentage bandwidth filters, with examples.",
     "terms": [{"t": "Bandwidth", "d": "Width of the pass band of a filter, delta f = f_upper - f_lower."},
               {"t": "Centre frequency", "d": "For a band-pass filter, f_c = sqrt(f_lower x f_upper) (geometric mean)."},
               {"t": "FFT", "d": "Fast Fourier Transform: the algorithm that gives a constant-bandwidth spectrum."}],
     "why": "To see the frequency content of noise, a spectrum analyser splits the signal into bands. Either every band has the same width in Hz (constant bandwidth) or every band is the same fraction of its own centre frequency (constant percentage).",
     "steps": [
         st("Constant bandwidth filter: the width delta f is the same in Hz at every centre frequency, for example 5 Hz or 10 Hz wide at 100 Hz and at 5000 Hz.", r"$$\Delta f=\mathrm{constant}$$"),
         st("It gives equal resolution everywhere on a linear frequency axis. Used for narrow-band analysis, FFT analysers, picking out harmonics and discrete tones of rotating machines. Many bands are needed to cover a wide range."),
         st("Constant percentage bandwidth filter: the width is a fixed percentage of the centre frequency, so it grows with frequency.", r"$$\frac{\Delta f}{f_c}=\mathrm{constant}$$"),
         st("Octave filter: f_upper = 2 f_lower, so delta f = 0.707 f_c (70.7 percent). One-third octave filter: f_upper = 2^(1/3) f_lower, so delta f = 0.232 f_c (23.2 percent).", r"$$f_c=\sqrt{f_lf_u},\quad \Delta f_{oct}=0.707f_c,\quad \Delta f_{1/3}=0.232f_c$$"),
         st("Example: octave band at 250 Hz is 176.8 to 353.6 Hz (width 176.8 Hz); at 1000 Hz it is 707.1 to 1414.2 Hz (width 707.1 Hz); at 4000 Hz the width is 2828 Hz. A 10 Hz constant-bandwidth filter is 10 Hz wide at all three."),
         st("Constant percentage filters give a logarithmic frequency axis, cover 20 Hz to 20 kHz with few filters (10 octave or 30 one-third octave bands) and match the ear, which judges pitch on a log scale. Used in sound level meters and for noise rating."),
         st("Difference in one line: constant bandwidth has equal width in Hz (good resolution at high frequency, linear axis); constant percentage has equal width in percent (wide at high frequency, log axis, fewer filters)."),
         st("CHECK: for the octave filter delta f / f_c = 1/sqrt(2) = 0.707 at every centre frequency (176.8/250 = 0.707, 707.1/1000 = 0.707).")],
     "answer": "Constant bandwidth: same delta f (Hz) at all frequencies, linear axis, narrow-band FFT analysis. Constant percentage: delta f / f_c fixed (octave 70.7 percent, 1/3 octave 23.2 percent), log axis, used in sound level meters.",
     "checklist": ["definition of both", "delta f constant vs delta f / f_c constant", "octave: 70.7 percent, 1/3 octave: 23.2 percent", "uses of each", "sketch of both on a spectrum"],
     "explain": ["Constant bandwidth is like a ruler with equal centimetre marks. Constant percentage is like a log ruler where each mark is 'twice as far as the last'."],
     "examTip": "Draw two small bar plots: equal-width bars on a linear axis, and bars that widen with frequency on a log axis.",
     "figureHint": "Two sketches of a spectrum: (a) equal-width bands vs f (linear axis); (b) bands of increasing width on a log f axis (octave bands)."})

# ---- 24-5c: sound spectra & octave bands ----
SOL["24-5c"] = E("u5-t2", "theory", "none", None, "Asked once. Pair with 24-5a and 18-4a.",
    {"asks": "Write a note on sound spectra and on octave band analysis.",
     "terms": [{"t": "Spectrum", "d": "Plot of sound level (or pressure) against frequency."},
               {"t": "Octave", "d": "A frequency ratio of 2 to 1."},
               {"t": "Broadband noise", "d": "Noise with energy over a wide range of frequencies."}],
     "why": "One overall dB reading cannot tell which frequencies cause the problem. The spectrum shows it, and that decides the control method and the material to use.",
     "steps": [
         st("A sound spectrum is a plot of sound pressure level against frequency. It shows how the sound energy is spread across frequency."),
         st("Kinds of spectrum: line (discrete) spectrum with sharp peaks from tones and harmonics (gear mesh, fan blade pass); continuous spectrum, a smooth curve from random broadband noise (jets, flow); mixed spectrum of peaks on a continuous floor, the usual machine noise."),
         st("Octave band analysis: the audible range is split into bands with f_upper = 2 f_lower. Centre frequencies are 31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000 Hz.", r"$$f_c=\sqrt{f_lf_u},\quad f_u=2f_l,\quad \Delta f=0.707f_c$$"),
         st("A meter with a bank of constant percentage filters reads the SPL in each band. For finer detail use 1/3 octave bands (f_u = 2^(1/3) f_l, three bands per octave, 30 bands in the audible range)."),
         st("Overall level from the band levels: add the powers.", r"$$L_T=10\log_{10}\sum_i 10^{L_i/10}$$"),
         st("Uses: finding the dominant frequencies of a machine, choosing absorbent and barrier (absorbers work at high frequency, mass is needed at low frequency), noise rating (NR/NC curves), checking against limits, and comparing before and after control."),
         st("CHECK: 1/3 octave bands in an octave are three; the sum of the three 1/3 octave powers equals the octave band power; total level is always above the highest single band and not more than 10 log10 of the number of bands above it.")],
     "answer": "A spectrum plots SPL against frequency (line, continuous or mixed). Octave band analysis splits it into bands with f_upper = 2 f_lower (31.5 Hz to 16 kHz) and total L = 10 log sum 10^(Li/10).",
     "checklist": ["definition of spectrum", "types of spectra", "octave band relations and centre frequencies", "1/3 octave bands", "uses and a sketch"],
     "explain": ["A spectrum is a graphic equaliser display of the noise. Octave bands are the sliders, each twice as wide as the last."],
     "examTip": "Sketch a bar chart of band levels at 63, 125, ..., 8000 Hz with log frequency on the axis, and a line spectrum with peaks beside it.",
     "figureHint": "(a) Line spectrum with peaks at f, 2f, 3f. (b) Octave band bar chart on a log frequency axis, centre frequencies 63 to 8000 Hz."})

# ---- 19-5a: ways of noise control ----
def control_steps(short=False):
    steps = [
        st("Noise control follows the source, path, receiver model: reduce the noise at the source first, then along the path, and last at the receiver (cheapest and most effective in that order). Why: removing noise at its origin helps every person near the machine."),
        st("(A) At the source: replace noisy process or part (belt for gear, welding for riveting), balance rotating parts, reduce speed or impact force, use better gears and bearings with correct lubrication and clearance, fit mufflers or silencers on exhaust and intake, apply damping to vibrating panels, use vibration isolators (springs, rubber mounts) under machines."),
        st("(B) Along the path: increase the distance (level falls 6 dB for every doubling in the free field), enclose the machine, put up barriers or screens, line walls and ceilings with absorbing material, use acoustic ducts and silencers, seal gaps and doors, change the layout so noisy machines are far from quiet areas.", r"$$\Delta L=20\log_{10}\frac{r_2}{r_1}=6.02\ \mathrm{dB\ for}\ r_2=2r_1$$"),
        st("(C) At the receiver: ear plugs and ear muffs (personal protection), sound-proof control rooms or booths, job rotation and limits on exposure time (keeps daily dose below 1), regular audiometry and hearing conservation programme."),
        st("Add administrative control: warning signs, maintenance schedule, buying quiet machines, noise limits in purchase orders."),
        st("CHECK: the three headings are source, path and receiver, with at least one example each; engineering control (A and B) comes before ear protection (C).")]
    return steps


SOL["19-5a"] = E("u5-t3", "theory", "concept", "25-5a", "Same content as 25-5a, but 7 marks: expand to 6 to 8 points.",
    {"asks": "List and explain the ways of controlling noise.",
     "terms": [{"t": "Silencer / muffler", "d": "Device on an exhaust or duct that reduces noise by reflection and absorption."}, {"t": "Barrier", "d": "A solid screen that blocks the direct sound path."}, {"t": "Vibration isolator", "d": "Spring or rubber mount that stops machine vibration reaching the floor."}],
     "why": "Every noise problem has a source, a path and a receiver. Control can be applied at any of the three.",
     "steps": control_steps(), "answer": "Control noise at the source (design change, balancing, damping, silencers, isolators), along the path (distance, enclosure, barrier, absorbent lining) and at the receiver (ear plugs and muffs, rotation, control room).",
     "checklist": ["source, path, receiver headings", "at least two examples each", "6 dB per doubling of distance", "engineering control before ear protection"],
     "explain": ["Think of a noisy neighbour: ask them to be quiet (source), put up a wall (path), wear earplugs (receiver)."],
     "examTip": "Draw the three-box diagram source - path - receiver with examples under each box.",
     "figureHint": "Three boxes joined by arrows: SOURCE (balance, damp, silencer) -> PATH (enclosure, barrier, lining, distance) -> RECEIVER (ear muffs, booth, rotation). See figure u5-t3-f1."})
s25 = {"asks": "Explain industrial noise control at the source, along the path and at the receiver, with one example each.",
       "terms": [{"t": "Enclosure", "d": "A box around a noisy machine."}],
       "why": "Control at the source helps everybody. Path and receiver measures are used when the source cannot be changed.",
       "steps": [control_steps()[1], control_steps()[2], control_steps()[3], control_steps()[5]],
       "answer": "Source: balancing, silencer, isolators. Path: enclosure, barrier, absorbent lining, distance. Receiver: ear plugs and muffs, control booth, job rotation.",
       "checklist": ["source example", "path example", "receiver example"],
       "explain": ["Fix the machine, then the room, then the person."],
       "examTip": "Three short lines, one per heading, each with a named example.",
       "figureHint": "Optional: source - path - receiver block diagram."}
s25["steps"] = [st("(A) At the source: change or fix the machine, for example balancing rotating parts, damping panels, fitting a silencer on an exhaust, mounting on isolators. Why: removes the noise for everyone."),
                st("(B) Along the path: stop the sound travelling, for example an enclosure around the machine, a barrier or screen, absorbent lining on walls and ceiling, more distance. Why: sound energy is blocked or absorbed on its way."),
                st("(C) At the receiver: protect the person, for example ear plugs or ear muffs, a sound-proof control room, job rotation to cut exposure time. Why: last resort when the source and path cannot be fixed."),
                st("CHECK: three headings, one example each, and the order source, path, receiver.")]
SOL["25-5a"] = E("u5-t3", "theory", "none", None, "Head of the noise-control methods type (19-5a is the 7-mark twin, m26b-2a the source-path-receiver cause version).", s25)

# ---- 25-5b, m26b-2b effects ----
def eff_sol(mst):
    steps = [
        st("Hearing loss: long exposure above 85 to 90 dB(A) causes temporary threshold shift (hearing dull after work, recovers) and then permanent noise-induced hearing loss. Tinnitus (ringing in the ears) can follow. Why: the hair cells of the inner ear are damaged."),
        st("Interference with speech and warning signals: workers cannot hear instructions or alarms, which causes mistakes and accidents. Why: noise masks speech."),
        st("Reduced concentration, efficiency and productivity, more errors, fatigue and irritability. Why: noise is a distraction and keeps the body under stress."),
        st("Stress and health effects: annoyance, headache, raised blood pressure and heart rate, sleep disturbance, and long-term cardiovascular problems."),
        st("Effects on the company: absenteeism, compensation claims, lower quality and legal action for exceeding limits.")]
    if mst:
        steps.append(st("Effects on residents near the plant: annoyance and complaints, sleep disturbance, interference with speech, TV and study, stress, lower property value and legal action by the community."))
    steps.append(st("CHECK: at least three different kinds of effect are written (hearing, communication or safety, performance, health or annoyance)."))
    return {"asks": "Explain how machine or process noise affects the people exposed to it." + (" Include residents." if mst else ""),
            "terms": [{"t": "NIHL", "d": "Noise-induced hearing loss."}, {"t": "Threshold shift", "d": "Rise in the quietest sound a person can hear."}],
            "why": "Noise acts on the ear (physical damage) and on the mind and body (stress, distraction). Both lower safety and output.",
            "steps": steps,
            "answer": "Hearing loss and tinnitus; masked speech and warnings (accidents); reduced concentration and productivity; stress, annoyance, headache, sleep loss and high blood pressure" + ("; complaints and sleep loss for residents." if mst else "."),
            "checklist": ["hearing loss", "communication and safety", "performance and productivity", "stress or health", "residents (MST)" if mst else "three impacts named"],
            "explain": ["The ear is damaged by loud noise slowly, so the worker does not notice until the loss is permanent."],
            "examTip": "Use bullet headings: Hearing, Safety, Performance, Health, Community."}


SOL["25-5b"] = E("u5-t1", "theory", "none", None, "Head of the effects-of-noise type.", eff_sol(False))
SOL["m26b-2b"] = E("u5-t1", "theory", "concept", "25-5b", "Same effects, plus residents; 5 marks.", eff_sol(True))

# ---- m26b-2a: causes, source-path-receiver ----
SOL["m26b-2a"] = E("u5-t3", "theory", "concept", "25-5a", "Source-path-receiver model applied to causes of noise. 5 marks.",
    {"asks": "Explain the causes of noise in mechanical systems with the source, path and receiver model.",
     "terms": [{"t": "Airborne noise", "d": "Sound that reaches the listener through air."}, {"t": "Structure-borne noise", "d": "Vibration that travels through solid parts and is radiated as sound by a surface."}],
     "why": "Noise is only a problem when a source, a path and a receiver all exist. Naming the three shows where it comes from and where to cut it.",
     "steps": [
         st("Source: the vibrating or moving part that makes sound. Causes: unbalance of rotating parts, impacts (press, forging, gear tooth impact), friction and rubbing (bearings, brakes), gear meshing errors and backlash, fluid flow (turbulence, jets, fans, cavitation, pressure pulses), combustion in engines, electromagnetic forces in motors and transformers, resonance of panels."),
         st("Path: how the noise reaches the receiver. Airborne path through the air and openings; structure-borne path through frames, floors, pipes and supports which then radiate sound; reflections from walls in a reverberant room make it louder."),
         st("Receiver: the person (or sensor) that hears the noise. The level at the receiver depends on distance, on room absorption and on how sensitive the receiver is (operator, neighbour, instrument)."),
         st("Link to control: reduce source strength, block or absorb on the path, protect the receiver."),
         st("CHECK: the answer names causes under source, the two paths (airborne, structure-borne) and the receiver.")],
     "answer": "Source: unbalance, impacts, friction, gear errors, flow, combustion, electromagnetic forces. Path: airborne and structure-borne. Receiver: operator or neighbour.",
     "checklist": ["source causes (at least four)", "path: airborne and structure-borne", "receiver", "block diagram"],
     "explain": ["Same chain as a phone call: speaker (source), line (path), listener (receiver)."],
     "examTip": "Draw the three boxes first and list causes under SOURCE.",
     "figureHint": "Block diagram: SOURCE -> PATH (air, structure) -> RECEIVER, with causes listed under source."})

# ---- 25-5c ----
SOL["25-5c"] = E("u5-t3", "theory", "none", None, "Asked once; NRC is the natural follow-up.",
    {"asks": "Define the sound absorption coefficient and say what alpha = 0.8 means.",
     "terms": [{"t": "Incident sound", "d": "Sound energy that falls on the surface."}, {"t": "NRC", "d": "Noise reduction coefficient: mean of alpha at 250, 500, 1000 and 2000 Hz."}],
     "why": "A surface reflects part of the sound that hits it and takes in the rest. alpha tells how much is taken in.",
     "steps": [
         st("Definition: the sound absorption coefficient alpha is the ratio of the sound energy absorbed by a surface to the sound energy incident on it.", r"$$\alpha=\frac{E_{absorbed}}{E_{incident}}=1-\frac{E_{reflected}}{E_{incident}}$$"),
         st("It lies between 0 (perfect reflector, hard concrete) and 1 (perfect absorber, open window). It depends on frequency, so it is quoted per octave band."),
         st("alpha = 0.8 means 80 percent of the incident sound energy is absorbed and 20 percent is reflected. The material is a good absorber (such as mineral wool or acoustic tile)."),
         st("Absorption in a room: A = alpha x S in metric sabin (m^2); the sum over all surfaces sets the reverberation time.", r"$$A=\sum\alpha_iS_i$$"),
         st("CHECK: 0.8 x 100 units incident = 80 absorbed, 100 - 80 = 20 reflected, and alpha stays between 0 and 1.")],
     "answer": "alpha = absorbed energy / incident energy. alpha = 0.8 means 80 percent absorbed, 20 percent reflected: a good absorber.",
     "checklist": ["definition as a ratio", "range 0 to 1", "80 percent absorbed, 20 percent reflected", "frequency dependence"],
     "explain": ["alpha = 0 is a mirror for sound. alpha = 1 is a black hole for sound."],
     "examTip": "Write the ratio formula and then the numbers 80 and 20 percent.",
     "figureHint": "Sketch a wall with an incident arrow, a reflected arrow (0.2) and an absorbed part (0.8)."})

# ================= unit.json =================
unit = {
    "id": "u5", "no": 5, "title": "Noise control",
    "syllabus": "Effects of noise, exposure limits and daily noise dose, weighting networks, octave bands, background noise, combining SPLs, acoustic chambers, absorbing materials, industrial noise control",
    "blurb": "How much noise is harmful, how it is measured with weighted and octave-band readings, how levels are added and corrected, and how it is controlled at the source, along the path and at the receiver.",
    "weight": "Q5 slot: 14 marks (2 + 2 + 3 + a 7-mark long part with OR in 2023-2025 papers)",
    "topicOrder": ["u5-t1", "u5-t2", "u5-t3"],
    "numericalTypes": [
        {"id": "N1", "name": "Daily noise dose (OSHA, 5 dB rule)", "formula": r"$D=\sum C_i/T_i,\quad T_i=\dfrac{8}{2^{(L_i-90)/5}}$", "asked": ["25-5d", "24-5b", "23-5b", "19-5b", "18-4c"],
         "how": "Definition, rule (90 dB(A) for 8 h, halve every 5 dB), table L, C_i, T_i, C_i/T_i, sum, then 'D > 1 so exceeded'. Asked in every end-sem (5 of 5)."},
        {"id": "N2", "name": "Adding and subtracting SPLs", "formula": r"$L_T=10\log_{10}\sum 10^{L_i/10}$", "asked": ["25-4a", "18-4a"],
         "how": "Convert to 10^(L/10), add or subtract, convert back. For the third source: L3 = 10 log(10^(Lnew/10) - 10^(L12/10)). For bands, p^2 = p_ref^2 x sum."},
        {"id": "N3", "name": "Background noise correction", "formula": r"$L_s=10\log_{10}\left(10^{L_{s+b}/10}-10^{L_b/10}\right)$", "asked": ["23-5a", "m18a-1"],
         "how": "Subtract the background power from every reading first, then add the corrected machines."},
        {"id": "N4", "name": "Noise reduction coefficient and room absorption", "formula": r"$NRC=\dfrac{\alpha_{250}+\alpha_{500}+\alpha_{1000}+\alpha_{2000}}{4}$", "asked": [],
         "how": "Mean of alpha at 250, 500, 1000, 2000 Hz, rounded to the nearest 0.05. Not yet asked as a numerical; likely follow-up of 25-5c."}],
    "revision": {
        "formulas": [
            {"name": "SPL", "latex": r"$L_p=10\log_{10}\dfrac{p^2}{p_{ref}^2},\ p_{ref}=20\ \mu\mathrm{Pa}$", "symbols": "p rms pressure Pa"},
            {"name": "Adding levels", "latex": r"$L_T=10\log_{10}\sum 10^{L_i/10}$", "symbols": "equal sources: +3 dB per doubling; +10 log n for n equal"},
            {"name": "Background correction", "latex": r"$L_s=10\log_{10}(10^{L_{s+b}/10}-10^{L_b/10})$", "symbols": "gap of 10 dB or more: no correction needed"},
            {"name": "Permissible time (OSHA)", "latex": r"$T=\dfrac{8}{2^{(L-90)/5}}\ \mathrm{h}$", "symbols": "L dB(A); halves every 5 dB"},
            {"name": "Daily noise dose", "latex": r"$D=\sum C_i/T_i$", "symbols": "D > 1 means exceeded"},
            {"name": "NRC", "latex": r"$NRC=\tfrac14(\alpha_{250}+\alpha_{500}+\alpha_{1000}+\alpha_{2000})$", "symbols": "alpha absorption coefficient"},
            {"name": "Octave band", "latex": r"$f_u=2f_l,\ f_c=\sqrt{f_lf_u},\ \Delta f=0.707f_c$", "symbols": "1/3 octave: f_u = 2^(1/3) f_l, delta f = 0.232 f_c"},
            {"name": "Distance effect", "latex": r"$\Delta L=L_2-L_1=-20\log_{10}(r_2/r_1)$", "symbols": "level falls 6 dB per doubling of distance (free field)"}],
        "definitions": [
            {"term": "Daily noise dose", "def": "Sum of C_i/T_i: the actual exposure time at each level divided by the permissible time at that level. D > 1 means the limit is exceeded."},
            {"term": "Weighting network", "def": "A filter in the sound level meter that makes the reading follow the ear's response: A (40 phon), B (70 phon), C (100 phon)."},
            {"term": "Sound absorption coefficient", "def": "Ratio of absorbed to incident sound energy, 0 to 1."},
            {"term": "Octave band", "def": "Frequency band whose upper edge is twice the lower edge."},
            {"term": "Background noise", "def": "Noise at the measuring point when the machine under test is off."},
            {"term": "NRC", "def": "Mean of alpha at 250, 500, 1000 and 2000 Hz."}],
        "mustDraw": [
            {"title": "A, B, C weighting curves", "hint": "relative response in dB vs log frequency, all 0 dB at 1 kHz"},
            {"title": "Source - path - receiver diagram", "hint": "three boxes with control methods under each"}],
        "twoMarkers": [
            {"q": "State the OSHA permissible exposure at 90 dB(A) and the exchange rate.", "a": "8 h at 90 dB(A); time halves for each 5 dB increase (95 dB(A) for 4 h)."},
            {"q": "What does alpha = 0.8 mean?", "a": "80 percent of the incident sound energy is absorbed, 20 percent reflected."},
            {"q": "Two equal sources of 80 dB. Total?", "a": "83 dB (10 log 2 = 3 dB more)."},
            {"q": "Name three effects of noise on workers.", "a": "Hearing loss, masked speech and warnings (accidents), reduced concentration and stress."}],
        "sevenMarkers": [
            {"title": "Daily noise dose numerical", "steps": ["definition D = sum C_i/T_i", "rule: 90 dB(A) for 8 h, halve every 5 dB", "table of T_i", "table of C_i/T_i", "sum D", "D > 1 so exceeded"], "keywords": ["OSHA", "5 dB", "T_i = 8/2^((L-90)/5)", "exceeded"]},
            {"title": "Weighting networks", "steps": ["definition", "need: ear sensitivity varies with frequency", "A (40 phon)", "B (70 phon)", "C (100 phon)", "D, Z and response curves"], "keywords": ["phon", "dB(A)", "equal loudness contour"]},
            {"title": "Background noise numerical", "steps": ["background 86 dB as 10^8.6", "correct each machine", "add powers", "89.72 dB"], "keywords": ["subtract power", "10^(L/10)"]},
            {"title": "Noise control methods", "steps": ["source examples", "path examples", "receiver examples", "6 dB per doubling", "engineering control first"], "keywords": ["source-path-receiver", "enclosure", "barrier", "ear muffs"]}],
        "checklist": [
            "Write the definition of daily noise dose before the table",
            "State which standard (OSHA, 5 dB) before computing T_i",
            "Never add dB directly: convert to 10^(L/10)",
            "Subtract background from each machine before adding",
            "End the dose answer with 'D > 1, exceeded'",
            "Draw the weighting curves or the source-path-receiver diagram"]},
    "map": [
        {"h": "Daily noise dose: 5 times (25-5d, 24-5b, 23-5b, 19-5b, 18-4c)", "sub": ["Every end-sem. Same method, only the table changes. D is about 2.1 to 2.3 in all, so 'exceeded'."]},
        {"h": "Weighting networks: 5 times (25-5e, 23-5c, 19-5c, 18-5c, m24b-3)", "sub": ["Theory, 7 marks. Learn A, B, C with phon contours and uses."]},
        {"h": "Adding SPLs and background correction (25-4a, 23-5a, m18a-1, 18-4a)", "sub": ["Convert to power, add or subtract, convert back."]},
        {"h": "Noise control and effects (25-5a, 25-5b, 25-5c, 19-5a, m26b-2a, m26b-2b)", "sub": ["Source-path-receiver; hearing loss, communication, performance, health."]},
        {"h": "Spectra and filters (24-5a, 24-5c)", "sub": ["Constant bandwidth vs constant percentage; octave band relations."]}]}


# ================= topics =================
def figure_t1():
    lv = [90, 95, 100, 105, 110, 115]
    bars = ""
    for i, l in enumerate(lv):
        t = Tperm(l)
        h = 130 * t / 8
        x = 60 + i * 75
        bars += f"<rect x='{x}' y='{170 - h:.1f}' width='45' height='{h:.1f}' fill='currentColor' opacity='0.35'/><text x='{x + 22}' y='{165 - h:.1f}' text-anchor='middle' font-size='12' fill='currentColor'>{t:g} h</text><text x='{x + 22}' y='190' text-anchor='middle' font-size='12' fill='currentColor'>{l}</text>"
    svg = ("<svg viewBox='0 0 540 215' role='img'><line x1='50' y1='170' x2='520' y2='170' stroke='currentColor' stroke-width='2'/>" + bars +
           "<text x='290' y='208' text-anchor='middle' font-size='13' fill='currentColor'>level dB(A)</text><text x='20' y='100' font-size='12' fill='currentColor'>T (h)</text></svg>")
    return {"id": "u5-t1-f1", "kind": "svg", "svg": svg, "alt": "Bar chart of permissible daily exposure time against sound level, halving every 5 dB from 8 hours at 90 dB(A)",
            "caption": "OSHA permissible time: 8, 4, 2, 1, 0.5, 0.25 h at 90, 95, 100, 105, 110, 115 dB(A).",
            "explain": ["Each bar is half the one before: a rise of 5 dB halves the allowed time.", "The dose of one exposure is hours actually spent divided by the bar height."]}


def figure_t2():
    fx = lambda f: 50 + 440 * (log10(f) - log10(31.5)) / (log10(8000) - log10(31.5))
    fy = lambda d: 20 + (5 - d) * 4.0
    out = "<svg viewBox='0 0 540 230' role='img'><g stroke='currentColor' fill='none'><line x1='50' y1='20' x2='50' y2='200'/><line x1='50' y1='40' x2='490' y2='40' stroke-dasharray='3 3'/><line x1='50' y1='200' x2='490' y2='200'/>"
    for name, fn, dash in (("A", wA, ""), ("B", wB, " stroke-dasharray='6 3'"), ("C", wC, " stroke-dasharray='2 2'")):
        pts = " ".join(f"{fx(f):.1f},{fy(fn(f)):.1f}" for f in [31.5 * 2 ** (k / 2) for k in range(0, 17)] if f <= 8000)
        out += f"<polyline points='{pts}' stroke-width='2'{dash}/>"
    out += "</g><g fill='currentColor' font-size='12'>"
    for f in (31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000):
        out += f"<text x='{fx(f):.0f}' y='216' text-anchor='middle'>{f:g}</text>"
    out += "<text x='20' y='44'>0</text><text x='8' y='84'>-10</text><text x='8' y='124'>-20</text><text x='8' y='164'>-30</text><text x='8' y='204'>-40</text>"
    out += "<text x='430' y='34'>C</text><text x='430' y='70'>B (dashed)</text><text x='300' y='140'>A (solid)</text></g></svg>"
    return {"id": "u5-t2-f1", "kind": "svg", "svg": out, "alt": "Curves of A, B and C weighting in dB against frequency, all zero at 1 kHz, A cutting low frequencies most",
            "caption": "A, B and C weighting curves (computed from the IEC formulas).",
            "explain": ["All three pass through 0 dB at 1000 Hz.", "A falls to -39.5 dB at 31.5 Hz, B to -17.1 dB, C only to -3.0 dB.", "A rises slightly (+1.2 dB at 2 kHz) like the ear."]}


def figure_t3():
    box = lambda x, t, l1, l2, l3: (f"<rect x='{x}' y='20' width='150' height='34' rx='6' fill='none' stroke='currentColor' stroke-width='2'/><text x='{x + 75}' y='42' text-anchor='middle' font-size='14' fill='currentColor'>{t}</text>"
                                     f"<text x='{x + 75}' y='85' text-anchor='middle' font-size='12' fill='currentColor'>{l1}</text><text x='{x + 75}' y='103' text-anchor='middle' font-size='12' fill='currentColor'>{l2}</text><text x='{x + 75}' y='121' text-anchor='middle' font-size='12' fill='currentColor'>{l3}</text>")
    svg = ("<svg viewBox='0 0 560 140' role='img'>" + box(10, "SOURCE", "balance, damp", "silencer, isolators", "quiet machine") + box(205, "PATH", "enclosure, barrier", "absorbent lining", "distance") + box(400, "RECEIVER", "ear plugs, muffs", "control booth", "job rotation") +
           "<g stroke='currentColor' stroke-width='2'><line x1='160' y1='37' x2='205' y2='37'/><line x1='355' y1='37' x2='400' y2='37'/></g><text x='182' y='30' font-size='14' fill='currentColor'>&gt;</text><text x='377' y='30' font-size='14' fill='currentColor'>&gt;</text></svg>")
    return {"id": "u5-t3-f1", "kind": "svg", "svg": svg, "alt": "Three boxes source, path and receiver with noise control methods under each",
            "caption": "Source - path - receiver model with control methods.",
            "explain": ["Start at the source, it helps everyone.", "Path controls act on the way.", "Receiver controls are last."]}


def topic(**k):
    return k


T1 = topic(
    id="u5-t1", unit="u5", order=1, title="Effects of noise, exposure limits and daily noise dose", priority="high",
    intro={"what": "Noise harms hearing, communication, performance and health. Standards (OSHA 90 dB(A) for 8 h with a 5 dB exchange rate) give a permissible time at each level. The daily noise dose D = sum of C_i/T_i tells whether a worker's day is within the limit.",
           "why": "The daily noise dose numerical is in every end-sem from 2018 to 2025 (5 of 5, 7 marks). It is the surest 7 marks in the unit.",
           "learn": ["write the definition of daily noise dose", "state OSHA: 90 dB(A), 8 h, 5 dB rule", "compute T_i for each level", "build the table and add D", "write 'D > 1 so exceeded'", "list three effects of noise on workers"]},
    beginner=[
        {"h": "What noise does to people", "body": ["Short loud noise makes the hearing dull for a while (temporary threshold shift). Years of exposure leave permanent noise-induced hearing loss, and tinnitus (ringing).", "Noise also hides speech and alarms, which causes accidents. It spoils concentration, raises stress, blood pressure and annoyance, and costs the company through absenteeism and compensation claims. Neighbours of a plant complain about annoyance and lost sleep."]},
        {"h": "Exposure limits (OSHA)", "body": ["OSHA lets a worker have 8 hours a day at 90 dB(A). For every 5 dB more, the allowed time is halved: 95 dB(A) for 4 h, 100 dB(A) for 2 h, 105 dB(A) for 1 h.", "The formula is T = 8 / 2^((L - 90)/5). Other bodies (NIOSH, ISO) start at 85 dB(A) and halve the time every 3 dB, which is stricter. The paper says OSHA, so use 5 dB."]},
        {"h": "Daily noise dose", "body": ["A worker is at different levels for different times. For each, work out the fraction of the allowance used: actual time C divided by permitted time T.", "Add the fractions. If D is more than 1 (100 percent) the day's limit is exceeded, even if the total hours look small.", "Worked pattern: 2 h at 94 dB(A) uses 2 / 4.595 = 0.435 of the allowance."]}],
    figures=[figure_t1()],
    definitions={"dense": "Daily noise dose D = sum over exposures of C_i/T_i, where C_i is the actual time at level L_i and T_i = 8/2^((L_i - 90)/5) h is the OSHA permissible time. D > 1 (100 percent) means the permissible limit is exceeded.",
                 "book": "The daily noise dose is the sum of the ratios of the actual exposure time to the permissible exposure time at each noise level.",
                 "simple": "How much of the day's safe noise allowance the worker has used up. More than 1 means too much.",
                 "real": "A press operator spends 2 h at 94 dB(A) and 1 h at 103 dB(A). The 103 dB(A) hour alone uses 0.76 of the allowance."},
    formulas=[
        {"id": "u5-t1-F1", "name": "OSHA permissible time", "latex": r"$$T=\frac{8}{2^{(L-90)/5}}$$", "symbols": [{"sym": "$L$", "meaning": "level", "unit": "dB(A)"}, {"sym": "$T$", "meaning": "permitted hours", "unit": "h"}], "when": "OSHA, 5 dB exchange rate", "conditions": "L at or above 90 dB(A)", "mistakes": ["using the 3 dB rule", "forgetting that time halves, not divides by 5"]},
        {"id": "u5-t1-F2", "name": "Daily noise dose", "latex": r"$$D=\sum_i\frac{C_i}{T_i}$$", "symbols": [{"sym": "$C_i$", "meaning": "actual exposure time", "unit": "h"}, {"sym": "$T_i$", "meaning": "permissible time", "unit": "h"}], "when": "several levels in one day", "conditions": "D > 1 means exceeded", "mistakes": ["adding the hours instead of the ratios"]},
        {"id": "u5-t1-F3", "name": "Equivalent 8 h level", "latex": r"$$L_{TWA}=90+16.61\log_{10}D$$", "symbols": [{"sym": "$L_{TWA}$", "meaning": "8 h time-weighted average", "unit": "dB(A)"}], "when": "optional extra line", "conditions": "OSHA 5 dB rule", "mistakes": ["using 10 log D"]}],
    examples=[
        {"id": "u5-t1-e1", "level": "easy", "question": "Find the OSHA permissible time at 97 dB(A).", "given": [{"sym": "$L$", "val": "97", "unit": "dB(A)"}], "find": "T", "why": "Needed for every row of the dose table.",
         "steps": [{"say": "Insert in the formula.", "latex": "$$T=\\frac{8}{2^{(97-90)/5}}=" + n(Tperm(97), 3) + "\\ \\mathrm{h}$$"}], "answer": {"text": "T = " + n(Tperm(97), 3) + " h"},
         "check": [ck("T97", "8/2**((97-90)/5)", Tperm(97), 0.001)], "source": "25-5d data"},
        {"id": "u5-t1-e2", "level": "exam", "question": "A worker has 4 h at 90 dB(A) and 2 h at 100 dB(A). Find D and say if the limit is exceeded.", "given": [{"sym": "$C$", "val": "4 and 2", "unit": "h"}], "find": "D", "why": "Simple version of the exam pattern.",
         "steps": [{"say": "T at 90 is 8 h, T at 100 is 2 h.", "latex": "$$D=\\frac{4}{8}+\\frac{2}{2}=1.5$$"}, {"say": "D > 1.", "latex": "$$D=1.5>1\\ \\Rightarrow\\ \\mathrm{exceeded}$$"}], "answer": {"text": "D = 1.5, exceeded"},
         "check": [ck("D", "4/(8/2**((90-90)/5))+2/(8/2**((100-90)/5))", 1.5, 1e-6)], "source": "practice"}],
    exam={"two": "State the OSHA permitted time at 90 dB(A) and the exchange rate (8 h, halves every 5 dB).",
          "three": "Name three effects of machine noise on operators: hearing loss, masked speech and warnings, reduced concentration and stress.",
          "seven": "Definition of daily noise dose, OSHA rule and formula for T, table of L, C, T, C/T, sum D, conclusion 'exceeded'.",
          "mistakes": ["adding the exposure hours instead of C_i/T_i", "using 3 dB rule when the question says OSHA", "not stating the conclusion", "computing T with (L-90)/3 or dividing by 5 instead of halving"]},
    recall={"short": [
        {"id": "u5-t1-s1", "marks": 2, "q": "Define daily noise dose.", "a": "Sum of C_i/T_i, actual time over permissible time at each level. D > 1 means the limit is exceeded."},
        {"id": "u5-t1-s2", "marks": 2, "q": "What is the OSHA permissible time at 95 dB(A)?", "a": "4 h, because the time halves for every 5 dB above 90 dB(A) for 8 h."},
        {"id": "u5-t1-s3", "marks": 3, "q": "Name three impacts of noise on employees.", "a": "Permanent hearing loss and tinnitus; masked speech and warning signals causing accidents; lower concentration and productivity, stress and raised blood pressure."}],
        "mcq": [
            {"id": "u5-t1-m1", "marks": 1, "q": "Under OSHA, the permissible time at 100 dB(A) is", "options": ["1 h", "2 h", "4 h", "8 h"], "answer": 1, "why": ["That is the time at 105 dB(A).", "Correct: 8 h at 90, 4 h at 95, 2 h at 100.", "That is the time at 95 dB(A).", "That is the time at 90 dB(A)."]},
            {"id": "u5-t1-m2", "marks": 1, "q": "A daily noise dose of 1.3 means", "options": ["the limit is not exceeded", "the limit is exceeded by 30 percent", "the worker has used 13 percent", "the exposure is exactly at the limit"], "answer": 1, "why": ["D must be 1 or less for that.", "Correct: D = 1.3 is 130 percent of the allowance.", "1.3 is 130 percent, not 13.", "The limit is exactly met only at D = 1."]},
            {"id": "u5-t1-m3", "marks": 1, "q": "Which is NOT an effect of long exposure to loud noise?", "options": ["Hearing loss", "Tinnitus", "Improved concentration", "Stress and annoyance"], "answer": 2, "why": ["It is an effect.", "It is an effect.", "Correct: noise lowers concentration.", "It is an effect."]}],
        "numerical": [{"id": "u5-t1-n1", "marks": 3, "level": "easy", "question": "1 h at 95 dB(A) and 2 h at 100 dB(A) (OSHA). Find D. (Practice.)", "given": [{"sym": "$C$", "val": "1 and 2", "unit": "h"}], "find": "D",
                       "steps": [{"say": "T = 4 h and 2 h.", "latex": "$$D=\\frac{1}{4}+\\frac{2}{2}=1.25$$"}], "answer": {"text": "D = 1.25 > 1, exceeded"}, "check": [ck("D", "1/4+2/2", 1.25, 1e-6)]}]},
    summary={"takeaways": ["Daily noise dose D = sum of C_i/T_i; D > 1 means exceeded.", "OSHA: 8 h at 90 dB(A), time halves every 5 dB: T = 8/2^((L-90)/5).", "Always write the table L, C, T, C/T and a conclusion line.", "The 3 dB rule (NIOSH, 85 dB(A)) is stricter; use it only if asked.", "Effects: hearing loss, communication and safety, performance, stress and health, community annoyance."],
             "oneMinute": "D = sum C/T, T = 8/2^((L-90)/5). D > 1: exceeded. Effects: hearing, safety, performance, health."},
    pyqRefs=["25-5b", "25-5d", "24-5b", "23-5b", "19-5b", "18-4c", "m26b-2b"])

T2 = topic(
    id="u5-t2", unit="u5", order=2, title="Weighting networks, spectra, octave bands and adding levels", priority="high",
    intro={"what": "The meter uses weighting networks (A, B, C) to follow the ear. Noise is split into octave bands for analysis. Levels are added or subtracted on the power scale, and background noise is subtracted before adding machines.",
           "why": "Weighting networks have been asked in 5 papers and combining or background numericals in 4 (including the 2025 and 2023 end-sems).",
           "learn": ["why a meter needs weighting", "A, B, C with phon contours", "octave band edges", "constant bandwidth vs constant percentage", "add and subtract dB", "background correction"]},
    beginner=[
        {"h": "Why weighting", "body": ["The ear is poor at low frequencies and best at 2 to 5 kHz. A flat meter reads a 50 Hz hum and a 3 kHz whistle as equal if the pressures are equal, but the ear hears the whistle as much louder.", "Weighting filters inside the meter correct this. A copies the 40 phon contour (most used), B the 70 phon, C the 100 phon (nearly flat)."]},
        {"h": "Octave bands and spectra", "body": ["A spectrum is level against frequency. In octave analysis, the band edge doubles: f_upper = 2 f_lower, f_c = sqrt(f_l f_u), width = 0.707 f_c. Centres are 31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000 Hz.", "Constant percentage bandwidth (octave, 1/3 octave) widens with frequency. Constant bandwidth (FFT) has the same width in Hz."]},
        {"h": "Adding and subtracting dB", "body": ["dB are logarithms, so convert to 10^(L/10), add or subtract, then take 10 log. Two equal levels give +3 dB, ten equal levels +10 dB.", "Background: subtract the background power from the reading power. If the reading is less than 3 dB above the background the result is unreliable; 10 dB or more needs no correction."]}],
    figures=[figure_t2()],
    definitions={"dense": "Weighting networks A, B and C are filters in a sound level meter approximating the inverse of the 40, 70 and 100 phon equal loudness contours. Levels combine as L_T = 10 log10 sum 10^(L_i/10); the corrected level of a source in background is 10 log10(10^(L_(s+b)/10) - 10^(L_b/10)).",
                 "book": "Weighting networks make the sound level meter respond to different frequencies like the human ear.",
                 "simple": "A filter that makes the meter hear the way you do.",
                 "real": "dB(A) is what a noise-limit sign or OSHA table means; dB(C) is used for loud, bass-heavy sources."},
    formulas=[
        {"id": "u5-t2-F1", "name": "Combining levels", "latex": r"$$L_T=10\log_{10}\sum_i10^{L_i/10}$$", "symbols": [{"sym": "$L_i$", "meaning": "level of source i", "unit": "dB"}], "when": "several sources together", "conditions": "uncorrelated sources", "mistakes": ["adding dB directly"]},
        {"id": "u5-t2-F2", "name": "Background correction", "latex": r"$$L_s=10\log_{10}\left(10^{L_{s+b}/10}-10^{L_b/10}\right)$$", "symbols": [{"sym": "$L_b$", "meaning": "background", "unit": "dB"}], "when": "readings include background", "conditions": "reading above background", "mistakes": ["subtracting dB"]},
        {"id": "u5-t2-F3", "name": "Octave band", "latex": r"$$f_u=2f_l,\quad f_c=\sqrt{f_lf_u},\quad\Delta f=0.707f_c$$", "symbols": [{"sym": "$f_c$", "meaning": "centre frequency", "unit": "Hz"}], "when": "octave analysis", "conditions": "1/3 octave: f_u = 2^(1/3) f_l", "mistakes": ["using the arithmetic mean for f_c"]}],
    examples=[
        {"id": "u5-t2-e1", "level": "easy", "question": "Two equal sources of 80 dB each. Find the total.", "given": [{"sym": "$L$", "val": "80", "unit": "dB"}], "find": "L_T", "why": "Shows the +3 dB rule.",
         "steps": [{"say": "Add powers.", "latex": "$$L_T=10\\log_{10}(2\\times10^{8})=" + n(add(80, 80), 2) + "\\ \\mathrm{dB}$$"}], "answer": {"text": n(add(80, 80), 2) + " dB"}, "check": [ck("two equal", "10*log10(10**8+10**8)", add(80, 80), 0.001)], "source": "practice"},
        {"id": "u5-t2-e2", "level": "exam", "question": "A machine reads 90 dB with the background alone at 84 dB. Find the machine level.", "given": [{"sym": "$L_{s+b}$", "val": "90", "unit": "dB"}], "find": "L_s", "why": "Single-machine version of 23-5a.",
         "steps": [{"say": "Subtract powers.", "latex": "$$L_s=10\\log_{10}(10^{9}-10^{8.4})=" + n(10 * log10(10 ** 9 - 10 ** 8.4), 2) + "\\ \\mathrm{dB}$$"}], "answer": {"text": n(10 * log10(10 ** 9 - 10 ** 8.4), 2) + " dB"}, "check": [ck("Ls", "10*log10(10**9-10**8.4)", 10 * log10(10 ** 9 - 10 ** 8.4), 0.001)], "source": "practice"},
        {"id": "u5-t2-e3", "level": "easy", "question": "Octave band centred at 1000 Hz: lower and upper edges.", "given": [{"sym": "$f_c$", "val": "1000", "unit": "Hz"}], "find": "f_l, f_u", "why": "Band edges.",
         "steps": [{"say": "f_l = f_c/sqrt(2), f_u = f_c sqrt(2).", "latex": "$$f_l=" + n(1000 / sqrt(2), 1) + ",\\quad f_u=" + n(1000 * sqrt(2), 1) + "\\ \\mathrm{Hz}$$"}], "answer": {"text": n(1000 / sqrt(2), 1) + " to " + n(1000 * sqrt(2), 1) + " Hz"}, "check": [ck("fl", "1000/sqrt(2)", 1000 / sqrt(2), 0.01), ck("fu", "1000*sqrt(2)", 1000 * sqrt(2), 0.01)], "source": "practice"}],
    exam={"two": "A, B, C: the phon contour each follows. Or: two equal sources add 3 dB.",
          "three": "Difference between constant bandwidth and constant percentage filters, or the octave band relations.",
          "seven": "Weighting networks (need, A, B, C, D, curves) or a numerical: convert, subtract background per machine, add, state the answer.",
          "mistakes": ["adding dB directly", "subtracting the background once from the total", "A, B, C phon values mixed up", "arithmetic mean for the centre frequency", "forgetting that all curves are 0 dB at 1 kHz"]},
    recall={"short": [
        {"id": "u5-t2-s1", "marks": 2, "q": "Why do sound level meters use weighting networks?", "a": "The ear's sensitivity depends on frequency; the weighting filter makes the reading follow the ear so one dB number tracks loudness."},
        {"id": "u5-t2-s2", "marks": 2, "q": "Name the phon contour used for A, B and C networks.", "a": "A 40 phon, B 70 phon, C 100 phon."},
        {"id": "u5-t2-s3", "marks": 3, "q": "Write the octave band relations.", "a": "f_u = 2 f_l, f_c = sqrt(f_l f_u), delta f = 0.707 f_c; 1/3 octave: f_u = 2^(1/3) f_l, delta f = 0.232 f_c."}],
        "mcq": [
            {"id": "u5-t2-m1", "marks": 1, "q": "Two equal sources of 80 dB each give", "options": ["160 dB", "83 dB", "80 dB", "90 dB"], "answer": 1, "why": ["Levels are not added directly.", "Correct: 10 log 2 = 3 dB more.", "That is one source.", "That would be ten sources."]},
            {"id": "u5-t2-m2", "marks": 1, "q": "The network closest to the 40 phon contour is", "options": ["A", "B", "C", "D"], "answer": 0, "why": ["Correct.", "B is the 70 phon contour.", "C is the 100 phon contour.", "D is for aircraft noise."]},
            {"id": "u5-t2-m3", "marks": 1, "q": "In an octave band, f_upper / f_lower is", "options": ["2", "1.414", "10", "1.26"], "answer": 0, "why": ["Correct.", "That is f_c / f_l, not the band ratio.", "That is a decade.", "That is the 1/3 octave ratio."]}],
        "numerical": [{"id": "u5-t2-n1", "marks": 2, "level": "easy", "question": "Add 70 dB and 70 dB and 70 dB. (Practice.)", "given": [{"sym": "$L$", "val": "70", "unit": "dB"}], "find": "L_T",
                       "steps": [{"say": "Three equal sources add 10 log 3.", "latex": "$$L_T=70+10\\log_{10}3=" + n(70 + 10 * log10(3), 2) + "\\ \\mathrm{dB}$$"}], "answer": {"text": n(70 + 10 * log10(3), 2) + " dB"}, "check": [ck("LT", "10*log10(3*10**7)", 70 + 10 * log10(3), 0.001)]}]},
    summary={"takeaways": ["Weighting networks make the meter follow the ear: A 40 phon, B 70 phon, C 100 phon, all 0 dB at 1 kHz.", "dB(A) is the working unit for exposure limits and noise standards.", "Octave band: f_u = 2 f_l, f_c = sqrt(f_l f_u); 1/3 octave is finer.", "Add and subtract levels as powers 10^(L/10), never as dB.", "Background: subtract from each reading before adding the machines."],
             "oneMinute": "A/B/C = 40/70/100 phon. Octave f_u = 2 f_l. L_T = 10 log sum 10^(Li/10). L_s = 10 log(10^(Ls+b/10) - 10^(Lb/10))."},
    pyqRefs=["25-4a", "25-5e", "24-5a", "24-5c", "23-5a", "23-5c", "19-5c", "18-4a", "18-5c", "m24b-3", "m18a-1"])

T3 = topic(
    id="u5-t3", unit="u5", order=3, title="Acoustic chambers, absorbing materials and industrial noise control", priority="medium",
    intro={"what": "Anechoic chambers absorb nearly all sound and reverberation chambers reflect it. Absorbing materials are rated by alpha and NRC. Industrial noise control works at the source, along the path and at the receiver.",
           "why": "The noise control methods are asked in the 2025, 2019 and 2026 MST papers, and alpha was asked in 2025.",
           "learn": ["source-path-receiver with examples", "alpha and what 0.8 means", "NRC", "anechoic vs reverberation chamber", "porous absorbers, barriers, enclosures and silencers"]},
    beginner=[
        {"h": "Source, path, receiver", "body": ["Noise needs a source, a path and a receiver. Control can act on any one.", "Source: balancing, damping, silencers, vibration isolators, quieter process. Path: enclosure, barrier, absorbent lining, more distance (6 dB less per doubling). Receiver: ear plugs and muffs, control booth, job rotation."]},
        {"h": "Absorption", "body": ["alpha = absorbed / incident energy, between 0 and 1. alpha = 0.8 means 80 percent absorbed.", "NRC is the average alpha at 250, 500, 1000 and 2000 Hz, rounded to the nearest 0.05. Example: 0.25, 0.55, 0.75, 0.70 gives NRC 0.5625, about 0.55.", "Porous materials (mineral wool, foam, felt) absorb high frequencies; panel and resonator absorbers handle low frequencies."]},
        {"h": "Acoustic chambers", "body": ["Anechoic chamber: walls lined with wedges of absorbing material, alpha close to 1, no reflections, a free field. Used to measure the sound power of a source.", "Reverberation chamber: hard heavy walls, alpha close to 0, a diffuse field with a long reverberation time. Used to measure alpha of materials and sound power by comparison."]}],
    figures=[figure_t3()],
    definitions={"dense": "Industrial noise is controlled at the source (design, balancing, damping, silencers, isolators), along the path (enclosures, barriers, absorbent lining, distance) and at the receiver (ear protection, booths, rotation). Absorption: alpha = absorbed/incident energy; NRC = mean of alpha at 250, 500, 1000, 2000 Hz.",
                 "book": "The sound absorption coefficient is the ratio of the sound energy absorbed by a surface to the incident energy.",
                 "simple": "alpha tells how much of the sound a wall swallows instead of bouncing back.",
                 "real": "Ceiling tiles in a workshop with alpha 0.8 swallow 80 percent of the sound that hits them, so the room is less echoey."},
    formulas=[
        {"id": "u5-t3-F1", "name": "Absorption coefficient", "latex": r"$$\alpha=\frac{E_{abs}}{E_{inc}}$$", "symbols": [{"sym": "$\\alpha$", "meaning": "absorption coefficient", "unit": "-"}], "when": "rating a surface", "conditions": "0 to 1, per frequency", "mistakes": ["quoting it as a percentage without the word percent"]},
        {"id": "u5-t3-F2", "name": "Noise reduction coefficient", "latex": r"$$NRC=\frac{\alpha_{250}+\alpha_{500}+\alpha_{1000}+\alpha_{2000}}{4}$$", "symbols": [{"sym": "$\\alpha_f$", "meaning": "alpha at f Hz", "unit": "-"}], "when": "single-number rating", "conditions": "round to 0.05", "mistakes": ["including 125 or 4000 Hz"]},
        {"id": "u5-t3-F3", "name": "Distance effect", "latex": r"$$\Delta L=20\log_{10}\frac{r_2}{r_1}$$", "symbols": [{"sym": "$r$", "meaning": "distance from the source", "unit": "m"}], "when": "free field", "conditions": "point source", "mistakes": ["using 10 log"]}],
    examples=[
        {"id": "u5-t3-e1", "level": "easy", "question": "alpha at 250, 500, 1000, 2000 Hz = 0.25, 0.55, 0.75, 0.70. Find NRC.", "given": [{"sym": "$\\alpha$", "val": "0.25, 0.55, 0.75, 0.70", "unit": ""}], "find": "NRC", "why": "Single-number rating.",
         "steps": [{"say": "Average of the four.", "latex": "$$NRC=\\frac{0.25+0.55+0.75+0.70}{4}=" + n((0.25 + 0.55 + 0.75 + 0.70) / 4, 4) + "\\approx0.55$$"}], "answer": {"text": "NRC = 0.5625, rounded 0.55"}, "check": [ck("NRC", "(0.25+0.55+0.75+0.70)/4", 0.5625, 1e-6)], "source": "practice"},
        {"id": "u5-t3-e2", "level": "easy", "question": "How much does the level fall when the distance from a point source doubles?", "given": [{"sym": "$r_2/r_1$", "val": "2", "unit": ""}], "find": "delta L", "why": "Path control by distance.",
         "steps": [{"say": "20 log 2.", "latex": "$$\\Delta L=20\\log_{10}2=" + n(20 * log10(2), 2) + "\\ \\mathrm{dB}$$"}], "answer": {"text": n(20 * log10(2), 2) + " dB"}, "check": [ck("6 dB", "20*log10(2)", 20 * log10(2), 0.001)], "source": "practice"}],
    exam={"two": "Define alpha; state that alpha = 0.8 means 80 percent absorbed.",
          "three": "Source, path and receiver with one example each.",
          "seven": "Control methods at source, path and receiver with 2 to 3 examples each, 6 dB per doubling, engineering control before ear protection, with the source-path-receiver diagram.",
          "mistakes": ["only listing ear plugs", "forgetting the diagram", "mixing up anechoic and reverberation chambers", "writing alpha as more than 1"]},
    recall={"short": [
        {"id": "u5-t3-s1", "marks": 2, "q": "Define the sound absorption coefficient.", "a": "Ratio of the sound energy absorbed by a surface to the sound energy incident on it, 0 to 1."},
        {"id": "u5-t3-s2", "marks": 2, "q": "Give one noise control example at the source, path and receiver.", "a": "Source: balancing or silencer. Path: enclosure or barrier. Receiver: ear muffs."},
        {"id": "u5-t3-s3", "marks": 3, "q": "Difference between an anechoic and a reverberation chamber.", "a": "Anechoic: absorbing wedges, alpha near 1, free field, no echo. Reverberation: hard walls, alpha near 0, diffuse field, long reverberation time."}],
        "mcq": [
            {"id": "u5-t3-m1", "marks": 1, "q": "alpha = 0.8 means", "options": ["80 percent absorbed", "80 percent reflected", "20 percent absorbed", "0.8 dB loss"], "answer": 0, "why": ["Correct.", "That would be alpha = 0.2.", "That is alpha = 0.2.", "alpha is a ratio, not dB."]},
            {"id": "u5-t3-m2", "marks": 1, "q": "Walls of an anechoic chamber have alpha", "options": ["close to 0", "close to 1", "exactly 0.5", "above 1"], "answer": 1, "why": ["That is a reverberation chamber.", "Correct: they absorb nearly all sound.", "No standard value is 0.5.", "alpha cannot exceed 1."]},
            {"id": "u5-t3-m3", "marks": 1, "q": "An enclosure around a machine is a control at the", "options": ["source", "path", "receiver", "none of these"], "answer": 1, "why": ["Source means changing the machine itself.", "Correct: it blocks the path of the sound.", "Receiver means protecting the person.", "It is a path control."]}],
        "numerical": [{"id": "u5-t3-n1", "marks": 2, "level": "easy", "question": "alpha = 0.3, 0.5, 0.7, 0.8 at 250, 500, 1000, 2000 Hz. NRC? (Practice.)", "given": [{"sym": "$\\alpha$", "val": "0.3, 0.5, 0.7, 0.8", "unit": ""}], "find": "NRC",
                       "steps": [{"say": "Mean.", "latex": "$$NRC=\\frac{0.3+0.5+0.7+0.8}{4}=0.575$$"}], "answer": {"text": "0.575, about 0.60"}, "check": [ck("NRC", "(0.3+0.5+0.7+0.8)/4", 0.575, 1e-6)]}]},
    summary={"takeaways": ["Control order: source, then path, then receiver.", "alpha = absorbed/incident, 0 to 1; 0.8 means 80 percent absorbed.", "NRC = mean of alpha at 250, 500, 1000, 2000 Hz.", "Anechoic chamber: alpha near 1, free field. Reverberation chamber: alpha near 0, diffuse field.", "Doubling the distance in the free field lowers the level by 6 dB."],
             "oneMinute": "Source (balance, silencer), path (enclosure, barrier, lining), receiver (ear muffs, booth). alpha = Eabs/Einc. NRC = mean alpha 250-2000 Hz."},
    pyqRefs=["25-5a", "25-5c", "19-5a", "m26b-2a"])


def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


dump("unit.json", unit)
dump("topic-1.json", T1)
dump("topic-2.json", T2)
dump("topic-3.json", T3)
dump("pyq-solutions.json", SOL)
print("wrote", len(SOL), "solutions")
