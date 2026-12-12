# ME46051 Vibration & Noise Control pack: spec for the unit writers (11 Dec 2026)

Exam: Sat 12 Dec 2026, 14:00 IST, 3 h, 70 marks. SGSITS Indore, B.Tech Mechanical, 7th semester.
Paper shape: 5 questions, one per unit, 14 marks each. Recent papers (Dec 2023, Nov 2024, Nov-Dec 2025) split each question into short parts (2, 2, 3 marks) plus a 7-mark long part with an internal OR; the 2018-2019 papers used 7 + 7 parts. MSTs are 20 marks. Read `packs/ME46051/pyq-source.json` for the exact parts and marks.

The student learns by WRITING. Every solution must be the exact answer he would write in the exam, step by step, short lines, every number shown, so he can copy it by hand and then redo it blind. He has not attended much of this course: explain from zero, but the exam answer comes first.

Sources: there are NO faculty notes or assignments for this course on the laptop. Questions (word for word) are in `packs/ME46051/pyq-source.json` (end-sems 2018, 2019, 2023, 2024, 2025 and MSTs 2018, 2019, 2024, 2025, 2026). Method: standard textbook treatment (S. S. Rao, Mechanical Vibrations; W. T. Thomson, Theory of Vibration; G. K. Grover, Mechanical Vibrations; for noise: standard acoustics as taught in Indian B.Tech courses). The scans are in `packs/ME46051/raw/png/` (look at a scan when a figure matters; the `figure` field describes it).

## Topic ids (use exactly these in "topic")
u1 SDOF free vibration
- u1-t1 Harmonic motion: vector method, displacement/velocity/acceleration, work done, superposition, beats, non-harmonic periodic motion and harmonic (Fourier) analysis
- u1-t2 Undamped SDOF free vibration: equilibrium, energy and Rayleigh methods, equivalent springs (series/parallel, rigid bars), torsional systems and stepped shafts (equivalent length), effect of spring mass, pendulums
- u1-t3 Damped free vibration: viscous damping (damping ratio, critical damping, over/critical/under-damped, logarithmic decrement), Coulomb damping, structural damping
u2 Forced vibration, whirling, measurement
- u2-t1 Forced vibration of SDOF (with and without damping): magnification factor, phase, resonance, method of complex algebra, equivalent viscous damping
- u2-t2 Rotating unbalance, support (base / road) motion, transmissibility, vibration isolation, commercial isolators
- u2-t3 Whirling of shafts and critical speed (disc at centre, with/without damping; Rayleigh and Dunkerley for distributed masses)
- u2-t4 Vibration measuring instruments: vibrometer, velocity pickup, accelerometer, frequency-measuring instruments, sensors
u3 Two-DOF systems and modal analysis
- u3-t1 Undamped two-DOF free vibration: equations of motion, frequency equation, mode shapes, two-rotor and three-rotor torsional systems, degenerate (semi-definite) systems
- u3-t2 Coupled vibration: pitch and bounce of a vehicle, vehicle suspension
- u3-t3 Vibration absorbers: undamped dynamic vibration absorber, centrifugal pendulum absorber, friction damper
- u3-t4 Modal analysis: orthogonality of mode shapes, decoupling, modal mass / stiffness / damping, normal mode summation, FRF, experimental modal analysis
u4 Vibration monitoring and sound fundamentals
- u4-t1 Vibration data acquisition, sampling and the Nyquist theorem, analysis of records, vibration monitoring and signature analysis, severity and standards
- u4-t2 Sound and noise basics: sound pressure / intensity / power and their levels, decibel arithmetic, inverse square law, threshold of hearing, audible frequency range
- u4-t3 Sound fields (near, far, free, direct, reverberant, diffuse) and loudness (phon, sone), equal loudness contours
u5 Noise control
- u5-t1 Effects of noise on people, standards and exposure limits, daily noise dose
- u5-t2 Frequency weighting networks (A, B, C), sound spectra and octave / one-third octave bands, background noise correction, adding and subtracting levels, noise measurement
- u5-t3 Acoustic chambers (anechoic, reverberation), sound-absorbing materials, absorption and reflection coefficients, noise reduction coefficient, methods of industrial noise control

Repeat classification: order end-sems newest first, then MSTs newest first. The first occurrence is `none`; later twins are `exact` (same data or same words) or `concept` (same method, different data); a question outside the syllabus or beyond it is `extension`.

## Output: three kinds of files per unit, in `packs/ME46051/units/uN/`
Copy the structure of the CFD pack exactly (it builds and renders): look at `packs/ME46220/units/u2/` (unit.json, topic-1.json, pyq-solutions.json) first, and read `packs/ME46220/SPEC.md` sections "Output" and "pyq-solutions.json entry" for every field. Same keys, same nesting. Differences for this course:
- `unit.json`: syllabus text from `packs/ME46051/course.json` units[].short; weight = "Q<unit> slot: 14 marks (2 + 2 + 3 + a 7-mark long part with OR in 2023-2025 papers)".
- `topic-K.json`: exam{} marks use 2, 3 and 7. Figures: own SVG where a drawing earns marks (spring-mass-damper, two-DOF system, absorber, magnification factor vs frequency ratio curve, transmissibility curve, equal loudness contours sketch, sound fields sketch).
- `pyq-solutions.json`: one entry for EVERY question in pyq-source.json whose slotUnit is your unit (build.py fails otherwise).

## Every solution (theory and numerical) must have
1. `asks` in plain words, then `given` and `find` (numericals), then `formulas` (EVERY formula used, each with every symbol and SI unit in `where`), then `why`.
2. `steps`: the exam answer in writing order. Each step's `say` starts with the step name and ends with a one-line WHY (where the equation comes from / what the term means physically). New terms named in full the first time (DOF = degree of freedom, SPL = sound pressure level).
3. The last step is a CHECK line he can write (for example: omega_n has unit rad/s and f_n = omega_n / 2 pi; the two mode shapes have opposite sign in mode 2; adding 3 dB means doubling the power).
4. Theory answers (2, 3 or 7 marks): steps are the points in writing order (2 marks: 2-3 points; 3 marks: 3-4; 7 marks: 6-10 with a figure in `figureHint`). Definitions in one exact line first.
5. LaTeX for every formula and every number with a unit in `latex`.

## Accuracy rules (P0)
1. Every number comes from a Python scratch run you made. Never type a number you did not compute. 3-4 significant figures, units always.
2. Use the paper's own data. Do not invent data. If something is missing or unreadable (`unclear` in pyq-source.json), state the assumption in `assumptions` and solve with it.
3. `check` is REQUIRED for numerical/mixed entries: `py` may use only sqrt sin cos tan atan asin acos radians degrees pi log log10 exp atan2 fabs abs min max round pow and plain arithmetic. Check the final answer AND 2-3 key intermediates.
4. LaTeX inside JSON: every backslash doubled (`\\omega`, `\\frac`, `\\zeta`). No raw tabs or newlines in strings. Write the JSON with a Python script `packs/ME46051/tools/gen_uN.py` (Write tool, never a bash heredoc) that builds a dict and does `json.dump(d, f, ensure_ascii=False, indent=1)`.
5. Do not write the question wording (`text`): it is injected from pyq-source.json. Do not edit any file outside `packs/ME46051/units/uN/`, `packs/ME46051/tools/gen_uN.py` and scratch files.
6. No commits, no pushes, no installs, no network. Disk space is very low: no large files.
7. Style: plain English, short sentences, no em dashes.

## Build and check (run from `C:/Users/Atishay Jain/Desktop/codes masti/masti/cnc/college/auto`)
`python -I tools/build.py --pack ME46051 uN` must exit 0 for your unit. Keep working until it does.
Report: files written, build result (exit code + last 10 lines), the number of questions and checks, and every assumption you had to make.
