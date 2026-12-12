"""Render a built/*.html page (KaTeX) to PDF with headless Chromium. Usage: python -I tools/render_pdf.py exam-pack ME46220_CFD_exam_pack
Also counts KaTeX errors and prints the page count."""
import os, sys, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
BUILT = HERE.parent / "built"
src, dst = sys.argv[1], sys.argv[2]
url = (BUILT / f"{src}.html").as_uri()
with sync_playwright() as p:
    exe = str(next((pathlib.Path.home() / "AppData/Local/ms-playwright").glob("chromium-*/chrome-win64/chrome.exe")))
    b = p.chromium.launch(executable_path=exe, args=["--password-store=basic", "--mute-audio"])
    pg = b.new_page()
    pg.goto(url)
    pg.wait_for_selector("body[data-ready='1']", timeout=30000)
    errs = pg.evaluate("document.querySelectorAll('.katex-error').length")
    n = pg.evaluate("document.querySelectorAll('.katex').length")
    pg.pdf(path=str(BUILT / f"{dst}.pdf"), format="A4", print_background=True, margin={"top": "12mm", "bottom": "12mm", "left": "10mm", "right": "10mm"})
    b.close()
import fitz
print("pages", len(fitz.open(str(BUILT / f"{dst}.pdf"))), "formulas", n, "katex errors", errs)
