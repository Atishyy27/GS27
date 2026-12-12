"""Unit-wise question bank for ME46220: same-domain questions from the MSTs, the April 2025 PYQ and the assignments, with sir's deck slides to speed-read
and where each solution is. Writes built/question-bank.html (no KaTeX needed). Slide numbers: 'Deck 1' = the file named '.pdf (Units I-II, 100 slides),
'Deck 2' = ME46207#UNIT-III&IV.pdf (119 slides), 'Unit V' = ME46207_Unit-V.pdf (11 scanned pages). 'MSTsol' = ME46207_MST Paper Solution.pdf (75 slides).
'Apr sol p' = page of ME46207#Solution.pdf (40 scanned pages). 'Mate A1/A2/A3' = classmate's CFD_Assignment_n.pdf (approximate page)."""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "built"

UNITS = [
    ("Unit 1: governing equations, boundary conditions, type of PDE",
     "Deck 1 slides 5 to 37. Read: 8 (CFD code), 9 to 12 and 18 (transport equations: glance), 23 to 26 (BC types), 27 to 33 (type of PDE, discriminant B&sup2;-4AC), 34 to 37 (velocity-potential example). Skip 6, 7, 13 to 17, 19 to 22.",
     [["Basic structure of a CFD code (flow chart)", "MST-1 Q1 (4); April Q1(a) (7)", "MSTsol slide 3; Apr sol p1"],
      ["Type of PDE: Euler-Tricomi", "April Q1(b) (7); Mate A1 Q1", "Apr sol p2; Mate A1 p1"],
      ["Type of PDE: velocity potential, M = 1/2 or 1/&radic;2, 1, 2", "MST-1 Q2 (6); April Q1(c) (7); A1 Q1", "MSTsol slides 4 to 8; Apr sol p3; Mate A1 pp1-2"]]),
    ("Unit 2: finite difference method (FDM)",
     "Deck 1 slides 38 to 100. Read: 39 to 42 (derivation), 45 to 48 (Gauss elimination), 49 to 52 (procedure), 53 to 59 (steady example), 69 to 76 (unsteady formulation; 72 to 76 has theta and Crank-Nicolson), 77 to 80 (unsteady example), 100 (accuracy). Skip 43-44 (Gauss-Seidel) and the long solution slides 60-68, 81-99.",
     [["Accuracy: consistency, stability, convergence", "April Q2(a) (7)", "Apr sol p4; Deck 1 slide 100"],
      ["Steady FDM with heat source (5 nodes, Gauss elimination)", "MST-1 Q3 (10); April Q2(b) (7); A1 Q2 (two cases)", "MSTsol slides 9 to 17; Apr sol pp5-7; Mate A1 pp3-5"],
      ["Transient FDM, fully implicit (and explicit)", "MST-1 Q4 (10); April Q2(c) (7); A1 Q3", "MSTsol slides 18 to 25; Apr sol pp8-11; Mate A1 pp5-8"]]),
    ("Unit 3: finite volume method (FVM) for diffusion",
     "Deck 2 slides 4 to 62. Read: 5 to 9 (general procedure), 10 to 16 (steady formulation and example), 28 to 36 (unsteady formulation; 31 to 36 has theta and Crank-Nicolson), 37 to 44 (unsteady examples). Skip the long solution slides 17-27 and 45-62. The fin is not in the deck, it is only in the MST solution.",
     [["General solution procedure of FVM", "MST-2 Q1(a) (4); April Q3(a) (7)", "MSTsol slides 26 to 29; Apr sol p12; Deck 2 slides 5 to 9"],
      ["Steady FVM: rod with source, fixed ends", "April Q3(b) (7)", "Apr sol pp13-15"],
      ["Steady FVM: slab with convection on both faces", "A2 Q1", "Mate A2 pp1-3"],
      ["Fin, 4 control volumes", "MST-2 Q1(b) (6); A2 Q2", "MSTsol slides 31 to 40; Mate A2 pp4-6"],
      ["Unsteady FVM (implicit; explicit when asked)", "MST-2 Q1(c) (6); April Q3(c) (7); A2 Q3", "MSTsol slides 41 to 53; Apr sol pp16-20; Mate A2 pp7-9"]]),
    ("Unit 4: finite volume for convection-diffusion (CDS, UDS)",
     "Deck 2 slides 63 to 119. Read: 64 to 72 (formulation, central and upwind, Peclet number), then one example of each: 73 to 74 and 80 to 81 (and 87 to 88). Skip the long solution slides 99-106, 112-119. The three properties (conservativeness, boundedness, transportiveness) are not in the deck: write them from Apr sol pp21-22.",
     [["Assess CDS: conservativeness, boundedness, transportiveness", "April Q4(a) (7)", "Apr sol pp21-22"],
      ["CDS numerical (5 CVs, with or without source)", "MST-2 Q2(a) (10); April Q4(b) (7); A3 Q1", "MSTsol slides 54 to 64; Apr sol pp23-26; Mate A3 pp1-3"],
      ["UDS numerical (5 CVs, inlet flux or fixed)", "MST-2 Q2(b) (10); April Q4(c) (7); A3 Q2", "MSTsol slides 65 to 75; Apr sol pp27-30; Mate A3 pp4-5"],
      ["QUICK (optional, not in sir's notes or April)", "A3 Q3", "Mate A3 pp6-7"]]),
    ("Unit 5: flow field, SIMPLE",
     "Unit V scan, all 11 pages (it is only SIMPLE: pressure-correction derivation, the algorithm, one worked example on pp8 to 11).",
     [["SIMPLE algorithm flow chart", "April Q5(a) (7)", "Apr sol p31; Unit V p6"],
      ["SIMPLE, constant-area duct, 3 nodes (u1=15, P=10)", "April Q5(b) (7); A3 Q4; sir's Unit V example", "Apr sol pp32-35; Unit V pp8-11; Mate A3 pp8-10"],
      ["SIMPLE, constant-area duct, 4 nodes (u1=10, P=0)", "April Q5(c) (7); A3 Q5", "Apr sol pp36-40; Mate A3 pp10-11"],
      ["SIMPLE, tapering duct (areas in the equations)", "A3 Q6", "Mate A3 pp12-13"]]),
]

CSS = """body{font:13px/1.45 Georgia,serif;max-width:900px;margin:16px auto;padding:0 12px;color:#111}h1{font-size:19px}h2{font-size:15px;margin:16px 0 4px;border-bottom:1.5px solid #333}
table{border-collapse:collapse;width:100%;margin:6px 0}td,th{border:1px solid #aaa;padding:4px 7px;text-align:left;vertical-align:top}th{background:#eee}
.read{background:#fff6e0;border:1px solid #c80;padding:5px 9px;margin:4px 0}.how{background:#eef5ff;border:1px solid #6a9;padding:6px 10px}
section{break-inside:avoid-page}@media print{body{margin:0}}"""
h = ["<h1>ME46220 CFD: unit-wise question bank (MSTs + April 2025 + assignments)</h1>",
     "<div class='how'><b>How to run each unit (your method):</b> 1) speed-read the deck slides listed (15 to 20 min) 2) write the unit's questions in the order listed, theory first, then the numericals, using the solution column only when stuck 3) redo the hardest one blind. "
     "Assignments are already unit-wise: <b>A1 = Units 1-2, A2 = Unit 3, A3 = Units 4-5</b>. Unit 5 has no MST question.<br>"
     "Files: Deck 1 = the file named <i>'.pdf</i> (Units I-II). Deck 2 = <i>ME46207#UNIT-III&amp;IV.pdf</i>. Unit V = <i>ME46207_Unit-V.pdf</i>. MSTsol = <i>ME46207_MST Paper Solution.pdf</i>. Apr sol = <i>ME46207#Solution.pdf</i>. "
     "Mate = the classmate's <i>CFD_Assignment_n.pdf</i> (page numbers are approximate; his grid layout differs from sir's, so use sir's pages for method). Marks in brackets.</div>"]
for title, read, rows in UNITS:
    h.append(f"<section><h2>{title}</h2><div class='read'><b>Speed-read:</b> {read}</div><table><tr><th style='width:34%'>Question type</th><th style='width:33%'>Where it appeared</th><th>Solution to write alongside</th></tr>"
             + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></section>")
html = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>ME46220 unit-wise question bank</title><style>" + CSS + "</style></head><body>"
        + "".join(h) + "<script>document.body.dataset.ready='1'</script></body></html>")
(OUT / "question-bank.html").write_text(html, encoding="utf-8")
print("wrote", OUT / "question-bank.html")
