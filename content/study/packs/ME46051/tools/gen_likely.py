"""Syllabus items never or rarely asked in 134 ME46051 PYQs -> site page likely.html with the definitions/formulas the site already has for them."""
import json, re, html, pathlib, sys, datetime
SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Users/Atishay Jain/Desktop/vnc-study")
LOG = pathlib.Path.home()/"claude-logs"/f"gen_likely-{datetime.datetime.now():%Y%m%d-%H%M%S}.log"
def log(m): open(LOG, "a", encoding="utf-8").write(m+"\n"); print(m)
E = html.escape
ITEMS = {
 "u1": [("Harmonic motion, SHM", r"harmonic|\bshm\b", "u1-t1", "T"), ("Beats", r"\bbeat", "u1-t1", "N"), ("Fourier series of a periodic motion", r"fourier", "u1-t1", "T"),
        ("Energy method for natural frequency", r"energy method|energy", "u1-t2", "N"), ("Rayleigh's method", r"rayleigh", "u1-t2", "N"),
        ("Equivalent springs (series, parallel)", r"series|parallel|equivalent (spring|stiff)", "u1-t2", "N"), ("Equivalent / stepped shafts (torsional)", r"shaft|torsion", "u1-t2", "N"),
        ("Viscous damping, damping ratio, critical damping", r"viscous|damping (ratio|factor)|critical(ly)? damp", "u1-t3", "N"), ("Coulomb (dry friction) damping", r"coulomb|dry friction", "u1-t3", "N"),
        ("Structural (hysteresis) damping", r"structural|hysteres", "u1-t3", "T"), ("Logarithmic decrement", r"logarithmic|log(\.|arithmic)? dec", "u1-t3", "N")],
 "u2": [("Forced vibration, magnification factor, resonance", r"forced|magnification|resonan", "u2-t1", "N"), ("Quality factor, half-power bandwidth", r"quality factor|half.power|bandwidth|sharpness", "u2-t1", "N"),
        ("Rotating / reciprocating unbalance", r"unbalanc|eccentric|reciprocating", "u2-t2", "N"), ("Transmissibility (force and motion)", r"transmissib", "u2-t2", "N"),
        ("Support (base) motion, vehicle on road", r"support|base (motion|excit)|road", "u2-t2", "N"), ("Vibration isolation, isolators", r"isolat", "u2-t2", "T"),
        ("Whirling of shafts, critical speed", r"whirl|critical speed", "u2-t3", "N"), ("Vibrometer, accelerometer, seismic instruments", r"vibrometer|accelerometer|seismic", "u2-t4", "T"),
        ("Frequency measuring instruments (Frahm, Fullarton)", r"frahm|fullarton|reed|frequency measur", "u2-t4", "T"), ("Velocity pickup", r"velocity (pick|meter|transducer)", "u2-t4", "T")],
 "u3": [("Two-DOF spring-mass systems", r"two.d(egree|of)|2.dof|two masses|degrees of freedom", "u3-t1", "N"), ("Two-rotor / torsional two-DOF", r"rotor|torsional", "u3-t1", "N"),
        ("Degenerate (semi-definite) systems", r"degenerate|semi.definite|rigid.body", "u3-t1", "T"), ("Coordinate coupling, principal coordinates", r"coupl|principal coordinate", "u3-t2", "T"),
        ("Pitch and bounce of a vehicle", r"pitch|bounce", "u3-t2", "N"), ("Undamped dynamic vibration absorber", r"absorber", "u3-t3", "T"),
        ("Centrifugal pendulum absorber", r"centrifugal pendulum", "u3-t3", "T"), ("Friction / Houdaille damper, damped absorber", r"houdaille|friction damper|damped (vibration )?absorber|lanchester", "u3-t3", "T"),
        ("Orthogonality of modes", r"orthogonal", "u3-t4", "T"), ("Modal analysis, decoupling", r"modal|decoupl", "u3-t4", "T"), ("FRF, point and cross", r"\bfrf\b|frequency response function", "u3-t4", "T")],
 "u4": [("Data acquisition system", r"data acquisition|\bdaq\b", "u4-t1", "T"), ("Nyquist sampling, aliasing", r"nyquist|alias|sampling", "u4-t1", "N"), ("FFT, frequency resolution", r"\bfft\b|resolution", "u4-t1", "N"),
        ("Vibration monitoring and severity charts", r"monitor|severity|condition", "u4-t1", "T"), ("SPL, SWL, sound intensity", r"sound power|intensity|\bswl\b|\bspl\b|sound pressure level", "u4-t2", "N"),
        ("Inverse square law, distance effect", r"inverse square|distance", "u4-t2", "N"), ("Sound fields: near, far, free, reverberant", r"near field|far field|free field|reverberant|diffuse|sound field", "u4-t3", "T"),
        ("Loudness, phon, sone, equal loudness", r"loudness|phon|sone", "u4-t3", "T")],
 "u5": [("Effects of noise on people", r"effect|hearing|impact|affect", "u5-t1", "T"), ("Exposure limits and daily noise dose", r"dose|osha|exposure", "u5-t1", "N"),
        ("Weighting networks", r"weighting", "u5-t2", "T"), ("Octave and 1/3 octave bands", r"octave", "u5-t2", "N"), ("Background noise correction", r"background", "u5-t2", "N"),
        ("Combining SPLs", r"third source|combin|add(ed|ing)? .*(sound|level)|two sound sources", "u5-t2", "N"), ("Anechoic and reverberation chambers", r"anechoic|reverberation chamber|chamber", "u5-t3", "T"),
        ("Absorbing materials, absorption coefficient, NRC", r"absorb|absorption|\bnrc\b", "u5-t3", "N"), ("Reverberation time (Sabine)", r"reverberation time|sabine", "u5-t3", "N"),
        ("Industrial noise control: source, path, receiver", r"noise control|enclosure|barrier|muffler|silencer|at source", "u5-t3", "T")]}
Q = json.load(open("pyq-source.json", encoding="utf-8"))
topics = {}
for k in range(1, 6):
    for i in range(1, 5):
        p = pathlib.Path(f"units/u{k}/topic-{i}.json")
        if p.exists(): t = json.load(open(p, encoding="utf-8")); topics[t["id"]] = t
def hits(rx, unit):
    return [q for q in Q if re.search(rx, (q["text"] + " " + (q.get("figure") or "")).lower())]
def notes(t, rx):
    out = []
    d = t.get("definitions") or {}
    txt = " ".join(str(d.get(k, "")) for k in ("dense", "simple", "book")) if isinstance(d, dict) else " ".join(map(str, d))
    for sent in re.split(r"(?<=[.;])\s+(?=[A-Z$])", txt):
        if re.search(rx, sent.lower()) and len(out) < 3: out.append(f"<li>{E(sent)}</li>")
    for f in t.get("formulas", []) or []:
        nm = f.get("name", ""); lx = f.get("latex", ""); wh = f.get("when", "")
        sy = " ".join(str(x.get("meaning", "")) for x in f.get("symbols", []) if isinstance(x, dict))
        if re.search(rx, (nm + " " + wh + " " + sy).lower()): out.append(f"<li><b>{E(nm)}:</b> {E(lx)}" + (f" <span class=w>({E(wh)})</span>" if wh else "") + "</li>")
    return out[:6]
rows = []; never = rare = 0
for u, items in ITEMS.items():
    for name, rx, tid, kind in items:
        h = hits(rx, u); n = len(h)
        if n > 1: continue
        if n == 0: never += 1
        else: rare += 1
        t = topics.get(tid, {}); nt = notes(t, rx)
        last = f"once: {E(h[0]['exam'])} {E(h[0]['label'])}" if n == 1 else "never asked"
        likely = (f"Write a short note on {name.lower()}." if kind == "T" else f"A numerical on {name.lower()} (method: see the formulas below).")
        rows.append((u, f'<div class=card><h3>{E(name)} <span class="{"n0" if n == 0 else "n1"}">{last}</span> <span class=k>{"theory" if kind == "T" else "numerical"}</span></h3>'
                        f'<p class=lq>Likely form: {E(likely)}</p>' + (f"<ul>{''.join(nt)}</ul>" if nt else "<p class=w>No matching definition line on the site; read the topic page.</p>") +
                        f'<p><a href="index.html#/topic/{tid}">Read it: topic {tid} ({E(t.get("title", ""))})</a></p></div>'))
        log(f"{u} {name}: {n} hits")
TITLE = {f"u{k}": json.load(open(f"units/u{k}/unit.json", encoding="utf-8"))["title"] for k in range(1, 6)}
body = "".join(f"<h2>U{u[1]} {E(TITLE[u])}</h2>" + "".join(r for uu, r in rows if uu == u) for u in ["u5", "u4", "u2", "u1", "u3"] if any(uu == u for uu, _ in rows))
css = """body{font:15px/1.45 system-ui,sans-serif;margin:0 auto;max-width:860px;padding:12px;color:#111}h1{font-size:20px;margin:4px 0}h2{font-size:16px;background:#1f3a5f;color:#fff;padding:4px 8px;border-radius:4px;margin:18px 0 6px}
.card{border:1px solid #ccd;border-radius:6px;padding:8px 10px;margin:8px 0}.card h3{font-size:15px;margin:0 0 4px}.n0{background:#fde2e1;color:#9b1c1c;font-size:12px;padding:1px 6px;border-radius:9px}.n1{background:#fff3cd;color:#8a5a00;font-size:12px;padding:1px 6px;border-radius:9px}
.k{font-size:12px;color:#555}.lq{font-style:italic;margin:2px 0}.w{color:#555;font-size:13px}ul{padding-left:18px;margin:4px 0}.katex{font-size:1.02em}.katex-display{overflow-x:auto;overflow-y:hidden}a{color:#1f5fbf}@media(prefers-color-scheme:dark){body{background:#111;color:#eee}.card{border-color:#334}.w,.k{color:#aaa}a{color:#8ab4ff}}"""
page = f"""<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>VNC: not asked yet</title>
<link rel=stylesheet href="vendor/katex/katex.min.css"><style>{css}</style></head><body><p><a href="index.html">Back to the site</a></p>
<h1>Syllabus topics not asked yet (or asked only once)</h1><p class=w>Checked against all 134 past questions (end-sems 2018-2025, MSTs 2018-2026). {never} never asked, {rare} asked once. Red = never, yellow = once. Each card: the likely form, the lines to learn, the topic page.</p>
{body}<script src="vendor/katex/katex.min.js"></script><script src="vendor/katex/contrib/auto-render.min.js"></script><script>renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}],throwOnError:false}})</script></body></html>"""
(SITE/"likely.html").write_text(page, encoding="utf-8"); log(f"never {never}, once {rare}, total items {sum(len(v) for v in ITEMS.values())}"); log("PASS")
