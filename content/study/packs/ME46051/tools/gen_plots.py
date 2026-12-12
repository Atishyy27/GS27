"""Exam graphs for ME46051 graph questions: absorber, equal loudness, weighting, TR, MF+phase, seismic, FRF. Writes PNGs + data/figs.js into the site."""
import numpy as np, matplotlib, json, sys, pathlib, datetime
matplotlib.use("Agg"); import matplotlib.pyplot as plt
SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Users/Atishay Jain/Desktop/vnc-study"); OUT = SITE/"img"/"plots"; OUT.mkdir(parents=True, exist_ok=True)
LOG = pathlib.Path.home()/"claude-logs"/f"gen_plots-{datetime.datetime.now():%Y%m%d-%H%M%S}.log"
def log(m): open(LOG, "a", encoding="utf-8").write(m+"\n"); print(m)
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": .35, "figure.dpi": 110})
def save(fig, n): fig.tight_layout(); fig.savefig(OUT/f"{n}.png"); plt.close(fig); log(f"wrote {n}.png")
F = {}
# A absorber
r = np.linspace(0.01, 2, 2000); mu = 0.2
den = (1+mu-r**2)*(1-r**2) - mu
x1 = np.abs((1-r**2)/den); x2 = np.abs(1/den)
r1, r2 = np.sqrt(np.roots([1, -(2+mu), 1]))[::-1]
log(f"absorber mu=0.2 peaks r={r1:.3f},{r2:.3f} (check: r1*r2=1 -> {r1*r2:.3f})")
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
ax[0].plot(r, np.clip(x1, 0, 8), label="main mass $X_1/X_{st}$"); ax[0].plot(r, np.clip(x2, 0, 8), "--", label="absorber mass $X_2/X_{st}$")
for rr in (r1, r2): ax[0].axvline(rr, color="r", lw=.8, ls=":")
ax[0].annotate("$X_1=0$ at $r=1$\n(absorber tuned)", (1, 0), (1.15, 3.5), arrowprops=dict(arrowstyle="->"))
ax[0].set(xlabel=r"frequency ratio $r=\omega/\omega_{22}$  ($\omega_{22}=\omega_{11}$)", ylabel="amplitude ratio", title=r"Undamped absorber, $\mu=m_2/m_1=0.2$", ylim=(0, 8)); ax[0].legend()
m = np.linspace(0, 1, 200); ax[1].plot(m, np.sqrt((2+m+np.sqrt(m*(4+m)))/2), label="upper $r_2$"); ax[1].plot(m, np.sqrt((2+m-np.sqrt(m*(4+m)))/2), label="lower $r_1$")
ax[1].set(xlabel=r"mass ratio $\mu$", ylabel=r"$\omega/\omega_{22}$ of the two new peaks", title="Peaks move apart as $\\mu$ grows"); ax[1].legend()
save(fig, "absorber"); F["vnc-plot-absorber"] = ("absorber", "Undamped dynamic vibration absorber: main mass is zero at r = 1; two new resonance peaks appear on either side; they spread apart as the mass ratio grows.",
 ["Draw two axes: amplitude ratio vs r = omega/omega_22.", "Main mass curve X1/Xst touches zero at r = 1 (the tuned point).", "Both curves shoot up at the two new natural frequencies r1 < 1 < r2 (for mu = 0.2: r1 = %.3f, r2 = %.3f; r1 r2 = 1)." % (r1, r2), "Second plot: larger mu pushes r1 down and r2 up, widening the safe band.", "Absorber mass amplitude at r = 1 is X2 = -F0/k2 (it cancels the force)."])
# B equal loudness ISO 226:2003
f = np.array([20,25,31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500])
af = np.array([0.532,0.506,0.480,0.455,0.432,0.409,0.387,0.367,0.349,0.330,0.315,0.301,0.288,0.276,0.267,0.259,0.253,0.250,0.246,0.244,0.243,0.243,0.243,0.242,0.242,0.245,0.254,0.271,0.301])
Lu = np.array([-31.6,-27.2,-23.0,-19.1,-15.9,-13.0,-10.3,-8.1,-6.2,-4.5,-3.1,-2.0,-1.1,-0.4,0.0,0.3,0.5,0.0,-2.7,-4.1,-1.0,1.7,2.5,1.2,-2.1,-7.1,-11.2,-10.7,-3.1])
Tf = np.array([78.5,68.7,59.5,51.1,44.0,37.5,31.5,26.5,22.1,17.9,14.4,11.4,8.6,6.2,4.4,3.0,2.2,2.4,3.5,1.7,-1.3,-4.2,-6.0,-5.4,-1.5,6.0,12.6,13.9,12.3])
def iso(ph):
    Af = 4.47e-3*(10**(0.025*ph)-1.15) + (0.4*10**(((Tf+Lu)/10)-9))**af
    return (10/af)*np.log10(Af) - Lu + 94
fig, ax = plt.subplots(figsize=(8, 4.6))
for ph in (20, 40, 60, 80, 100):
    L = iso(ph); ax.semilogx(f, L, label=f"{ph} phon"); log(f"phon {ph}: L(1 kHz)={L[17]:.1f} (must equal phon)")
ax.semilogx(f, Tf, "k:", label="threshold of hearing")
ax.set(xlabel="frequency (Hz), log scale", ylabel="sound pressure level (dB)", title="Equal-loudness contours (ISO 226)"); ax.legend(fontsize=8, ncol=2)
ax.annotate("all curves meet\ntheir phon value\nat 1 kHz", (1000, 60), (1500, 95), arrowprops=dict(arrowstyle="->"), fontsize=8)
ax.annotate("dip at 3-4 kHz:\near most sensitive", (3500, 55), (5000, 20), arrowprops=dict(arrowstyle="->"), fontsize=8)
save(fig, "loudness"); F["vnc-plot-loudness"] = ("loudness", "Equal-loudness contours: each curve joins tones that sound equally loud; the phon value equals the dB value at 1 kHz.",
 ["x-axis frequency (log, 20 Hz to 12.5 kHz); y-axis SPL in dB.", "Each curve = one phon level; at 1 kHz phon = dB.", "Curves rise at low frequency: the ear is weak there, so more dB is needed.", "Dip near 3-4 kHz: ear canal resonance, most sensitive.", "Curves flatten at high levels: why A weighting (about 40 phon) and C (about 100 phon) exist.", "Lowest curve is the threshold of hearing (about 0 phon)."])
# C weighting
fr = np.logspace(np.log10(10), np.log10(20000), 400); f2 = fr**2
RA = 12194**2*f2**2/((f2+20.6**2)*np.sqrt((f2+107.7**2)*(f2+737.9**2))*(f2+12194**2))
RB = 12194**2*fr**3/((f2+20.6**2)*np.sqrt(f2+158.5**2)*(f2+12194**2))
RC = 12194**2*f2/((f2+20.6**2)*(f2+12194**2))
A, B, C = 20*np.log10(RA)+2.0, 20*np.log10(RB)+0.17, 20*np.log10(RC)+0.06
i1k = np.argmin(abs(fr-1000)); log(f"weighting at 1 kHz A={A[i1k]:.2f} B={B[i1k]:.2f} C={C[i1k]:.2f} (all ~0)")
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.semilogx(fr, A, label="A (follows 40 phon)"); ax.semilogx(fr, B, "--", label="B (about 70 phon)"); ax.semilogx(fr, C, "-.", label="C (about 100 phon, nearly flat)")
ax.axhline(0, color="k", lw=.6); ax.set(ylim=(-70, 8), xlabel="frequency (Hz), log scale", ylabel="relative response (dB)", title="Weighting networks A, B, C (0 dB at 1 kHz)"); ax.legend()
save(fig, "weighting"); F["vnc-plot-weighting"] = ("weighting", "A, B and C weighting curves: filters that copy the ear's response at low, medium and high loudness; all are 0 dB at 1 kHz.",
 ["All three pass 1 kHz unchanged (0 dB).", "A cuts low frequencies hardest (about -50 dB at 20 Hz): the inverse of the 40-phon contour; used for noise regulation, dB(A).", "B is in between (70 phon), rarely used now.", "C is almost flat: for loud sounds and peak measurement, dB(C).", "D (aircraft) and Z (flat, zero) may be mentioned."])
# D TR and E MF+phase
r = np.linspace(0, 3, 600); zs = (0, 0.1, 0.25, 0.5, 1.0)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for z in zs:
    mf = 1/np.sqrt((1-r**2)**2+(2*z*r)**2); tr = np.sqrt(1+(2*z*r)**2)*mf
    ax[0].plot(r, np.clip(tr, 0, 5), label=f"$\\zeta$={z}"); ax[1].plot(r, np.clip(mf, 0, 5), label=f"$\\zeta$={z}")
ax[0].axvline(np.sqrt(2), color="k", ls=":"); ax[0].annotate(r"all cross TR = 1 at $r=\sqrt{2}$" + "\nisolation only for $r>\\sqrt{2}$;\nmore damping hurts there", (np.sqrt(2), 1), (1.6, 3), arrowprops=dict(arrowstyle="->"), fontsize=8)
ax[0].set(xlabel=r"$r=\omega/\omega_n$", ylabel="TR", title="Transmissibility", ylim=(0, 5)); ax[1].set(xlabel=r"$r=\omega/\omega_n$", ylabel=r"MF $=X/X_{st}$", title="Magnification factor", ylim=(0, 5)); ax[0].legend(fontsize=8); ax[1].legend(fontsize=8)
save(fig, "tr_mf"); F["vnc-plot-tr"] = ("tr_mf", "Transmissibility and magnification factor against frequency ratio for several damping ratios.",
 ["TR = sqrt(1+(2 zeta r)^2) / sqrt((1-r^2)^2+(2 zeta r)^2); MF = 1/sqrt((1-r^2)^2+(2 zeta r)^2).", "Both peak near r = 1; damping lowers the peak.", "All TR curves pass through 1 at r = sqrt 2; isolation (TR < 1) only for r > sqrt 2.", "Above sqrt 2, more damping raises TR: use low damping for isolation, enough to pass resonance safely.", "MF tends to 0 for large r; MF = 1 at r = 0."])
fig, ax = plt.subplots(figsize=(6, 3.6))
for z in zs[1:]: ax.plot(r, np.degrees(np.arctan2(2*z*r, 1-r**2)), label=f"$\\zeta$={z}")
ax.axhline(90, color="k", ls=":"); ax.set(xlabel=r"$r=\omega/\omega_n$", ylabel=r"phase $\phi$ (deg)", title="Phase angle: 90° at resonance for every ζ"); ax.legend(fontsize=8)
save(fig, "phase"); F["vnc-plot-phase"] = ("phase", "Phase angle against frequency ratio: 0° well below resonance, 90° at r = 1 for every damping, near 180° well above.", ["tan phi = 2 zeta r/(1 - r^2).", "phi = 90 deg at r = 1 whatever zeta.", "Low damping makes the jump from 0 to 180 sharp."])
# F seismic
r = np.linspace(0.01, 4, 600); fig, ax = plt.subplots(figsize=(7, 3.8))
for z in (0.1, 0.3, 0.7, 1.0): ax.plot(r, np.clip(r**2/np.sqrt((1-r**2)**2+(2*z*r)**2), 0, 4), label=f"$\\zeta$={z}")
ax.axhline(1, color="k", ls=":"); ax.axvspan(0, .3, alpha=.12, color="g"); ax.axvspan(3, 4, alpha=.12, color="b")
ax.text(.02, 3.4, "accelerometer\nr << 1: Z = a/$\\omega_n^2$", fontsize=8); ax.text(2.7, 3.4, "vibrometer\nr >> 1: Z = Y", fontsize=8)
ax.set(xlabel=r"$r=\omega/\omega_n$", ylabel="Z/Y (relative / base amplitude)", title="Seismic instrument response", ylim=(0, 4)); ax.legend(fontsize=8)
save(fig, "seismic"); F["vnc-plot-seismic"] = ("seismic", "Seismic instrument: relative amplitude Z/Y against r. Low r reads acceleration (accelerometer), high r reads displacement (vibrometer).",
 ["Z/Y = r^2 / sqrt((1-r^2)^2 + (2 zeta r)^2).", "r >> 1: Z/Y tends to 1, the mass stays still, reading = base displacement (vibrometer, low natural frequency, heavy).", "r << 1: Z = omega^2 Y/omega_n^2 = a/omega_n^2, reading proportional to acceleration (accelerometer, high natural frequency, light).", "zeta about 0.7 keeps the flat range widest."])
# G FRF point vs cross: wall-k-m-k-m-k-wall, m=k=1, light damping
w = np.linspace(0.05, 2.5, 3000); Kk = np.array([[2, -1], [-1, 2]]); H11 = []; H12 = []
for ww in w:
    Hm = np.linalg.inv(Kk - ww**2*np.eye(2) + 1j*ww*0.03*Kk); H11.append(abs(Hm[0, 0])); H12.append(abs(Hm[0, 1]))
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.semilogy(w, H11, label="point FRF $H_{11}$ (force and response at mass 1)"); ax.semilogy(w, H12, "--", label="cross FRF $H_{12}$ (force at 1, response at 2)")
ax.annotate("anti-resonance\n(only in the point FRF)", (np.sqrt(2), H11[np.argmin(abs(w-np.sqrt(2)))]), (1.6, 0.05), arrowprops=dict(arrowstyle="->"), fontsize=8)
ax.set(xlabel=r"$\omega/\sqrt{k/m}$", ylabel="|H| (log)", title="Point vs cross FRF, 2-DOF (peaks at 1 and 1.732)"); ax.legend(fontsize=8)
save(fig, "frf"); F["vnc-plot-frf"] = ("frf", "Point and cross frequency response functions of a 2-DOF system: both peak at the natural frequencies; only the point FRF has an anti-resonance between the peaks.",
 ["FRF H(omega) = response / force at each frequency (receptance = displacement/force).", "Point FRF H_ii: force and response at the same point; peaks and anti-resonances alternate.", "Cross FRF H_ij: different points; peaks at the same frequencies, a minimum instead of a sharp anti-resonance; H_ij = H_ji (reciprocity).", "Peaks give natural frequencies, the peak width gives damping, the signs across points give mode shapes."])
ATT = {"absorber": ["25-3e", "24-3e", "23-3c", "18-3b"], "loudness": ["25-4e", "24-4c", "19-4c", "18-4b", "m24b-2", "m18b-3"],
       "weighting": ["25-5e", "23-5c", "19-5c", "18-5c", "m24b-3"], "tr": ["23-2b", "25-2c", "m25a-4"], "phase": ["m25a-4"], "seismic": ["m26b-1a"], "frf": ["23-3b", "m26b-3b", "m25b-1or"]}
figs = {k: {"src": f"img/plots/{v[0]}.png", "caption": v[1], "explain": v[2], "alt": v[1]} for k, v in F.items()}
att = {}
for key, ids in ATT.items():
    for i in ids: att.setdefault(i, []).append(f"vnc-plot-{key}")
(SITE/"data"/"figs.js").write_text("window.FIGURES=" + json.dumps(figs, ensure_ascii=False) + ";\nwindow.FIG_ATTACH=" + json.dumps(att) + ";\n", encoding="utf-8")
src = {q["id"] for q in json.load(open("pyq-source.json", encoding="utf-8"))}
bad = [i for i in att if i not in src]; log(f"attached to {len(att)} questions; unknown ids {bad}")
log("PASS" if not bad and len(F) == 7 else "FAIL")
