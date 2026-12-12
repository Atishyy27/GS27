"""LOCAL-ONLY step after tools/assemble.py: puts sir's own solution pages inside each past-question solution of the assembled ME46220 site.
Sources: his handwritten April 2025 solution (ME46207#Solution.pdf, 40 pages) and his MST solution slides (ME46207_MST Paper Solution.pdf, 75 slides).
They are the lecturer's material, so this is never run for the public deploy.
Usage: python -I tools/add_sir_pages.py <assembled site dir>"""
import json, pathlib, shutil, sys
import fitz

OUT = pathlib.Path(sys.argv[1])
DL = pathlib.Path(r"C:/Users/Atishay Jain/Downloads")
SC = pathlib.Path(r"C:/Users/ATISHA~1/AppData/Local/Temp/claude/s/851228401473/scratchpad/sol")
IMG = OUT / "img" / "sir"; (IMG / "apr25").mkdir(parents=True, exist_ok=True); (IMG / "mst").mkdir(parents=True, exist_ok=True)
for i in range(1, 41):
    shutil.copyfile(SC / f"s{i:02d}.png", IMG / "apr25" / f"s{i:02d}.png")
d = fitz.open(str(DL / "ME46207_MST Paper Solution.pdf"))
for i in range(len(d)):
    d[i].get_pixmap(dpi=75).save(str(IMG / "mst" / f"m{i + 1:02d}.png"))


def A(a, b): return [f"img/sir/apr25/s{i:02d}.png" for i in range(a, b + 1)]
def M(a, b): return [f"img/sir/mst/m{i:02d}.png" for i in range(a, b + 1)]


apr = lambda a, b, q: {"label": f"Sir's own handwritten solution, {q} (pages {a} to {b} of his April 2025 solution)", "pages": A(a, b)}
mst = lambda a, b, q: {"label": f"Sir's own solution slides, {q} (slides {a} to {b} of his MST solution)", "pages": M(a, b)}
near = lambda base, why: {"label": base["label"] + " . Closest solved example in sir's material: " + why, "pages": base["pages"], "near": True}
S = {
    "25-1a": apr(1, 1, "Q1(a)"), "25-1b": apr(2, 2, "Q1(b)"), "25-1c": apr(3, 3, "Q1(c)"), "25-2a": apr(4, 4, "Q2(a)"),
    "25-2b": apr(5, 7, "Q2(b)"), "25-2c": apr(8, 11, "Q2(c)"), "25-3a": apr(12, 12, "Q3(a)"), "25-3b": apr(13, 15, "Q3(b)"), "25-3c": apr(16, 20, "Q3(c)"),
    "25-4a": apr(21, 22, "Q4(a)"), "25-4b": apr(23, 26, "Q4(b)"), "25-4c": apr(27, 30, "Q4(c)"), "25-5a": apr(31, 31, "Q5(a)"), "25-5b": apr(32, 35, "Q5(b)"), "25-5c": apr(36, 40, "Q5(c)"),
    "m26-1": mst(3, 3, "MST-1 Q1"), "m26-2": mst(4, 8, "MST-1 Q2"), "m26-3": mst(9, 17, "MST-1 Q3"), "m26-4": mst(18, 25, "MST-1 Q4"),
    "m26b-1a": mst(26, 29, "MST-2 Q1(a)"), "m26b-1b": mst(31, 40, "MST-2 Q1(b)"), "m26b-1c": mst(41, 53, "MST-2 Q1(c)"), "m26b-2a": mst(54, 64, "MST-2 Q2(a)"), "m26b-2b": mst(65, 75, "MST-2 Q2(b)"),
    # assignment questions: sir's solved twin or nearest example
    "a1-01": near(apr(3, 3, "April Q1(c)"), "the same velocity-potential question"),
    "a1-02": near(mst(9, 17, "MST-1 Q3"), "steady FDM with a heat source, same method"),
    "a1-03": near(mst(18, 25, "MST-1 Q4"), "transient FDM, same method (his is half the slab, insulated centre)"),
    "a2-01": near(apr(13, 15, "April Q3(b)"), "steady FVM with a source (convective faces are the only difference)"),
    "a2-02": near(mst(31, 40, "MST-2 Q1(b)"), "the same fin question, word for word"),
    "a2-03": near(mst(41, 53, "MST-2 Q1(c)"), "the same unsteady slab question"),
    "a3-01": near(mst(54, 64, "MST-2 Q2(a)"), "CDS with a heat source, same method"),
    "a3-02": near(mst(65, 75, "MST-2 Q2(b)"), "UDS with a heated inlet, same method"),
    "a3-04": near(apr(32, 35, "April Q5(b)"), "the same problem"),
    "a3-05": near(apr(36, 40, "April Q5(c)"), "the same problem"),
    "a3-06": near(apr(32, 35, "April Q5(b)"), "SIMPLE on a duct (this one has a tapering area)"),
}
S["m26-1"] = {"label": "Sir's own solution: MST-1 Q1 (slide 3 of his MST solution) and April Q1(a) (page 1 of his April 2025 solution)", "pages": M(3, 3) + A(1, 1)}
S["25-1a"] = S["m26-1"]
(OUT / "data" / "sirpages.js").write_text("window.SIRPAGES = " + json.dumps(S, ensure_ascii=False) + ";\n", encoding="utf-8")
html = (OUT / "index.html").read_text(encoding="utf-8")
tag = '<script src="data/sirpages.js"></script>'
if tag not in html:
    i = html.index("assets/app.js"); j = html.rfind("<script", 0, i)
    html = html[:j] + tag + html[j:]
    (OUT / "index.html").write_text(html, encoding="utf-8")
print("sir pages added for", len(S), "questions; images:", len(list(IMG.rglob("*.png"))))
