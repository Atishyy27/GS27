"""One PDF of the original DS/ML question papers, as printed, in year order (scans, not retyped).
Every sheet is a full A4: short pages are packed (each year on one sheet where it fits, the three MSTs on one sheet),
scaled down only as much as needed."""
import fitz
from PIL import Image, ImageDraw, ImageFont

D = "C:/Users/Atishay Jain/Downloads/"
MST = "C:/Users/Atishay Jain/Desktop/codes masti/padhai masti/Sem 7/Mixed-Bundles/pyq/MST-I and MST-II 2026 all subjects.pdf"
OUT = "C:/Users/Atishay Jain/Desktop/codes masti/padhai masti/Sem 7/DS-ML/print/DS-ML all question papers (original).pdf"
W, H, M, LAB = 1654, 2339, 40, 56          # A4 at 200 dpi, margin, label height
FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 32)


def page(path, i, box, dpi=200):
    pix = fitz.open(path)[i].get_pixmap(dpi=dpi)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    w, h = im.size
    return im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))


def photo(path, box):
    im = Image.open(path).convert("RGB"); w, h = im.size
    return im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))


def sheet(blocks):
    """blocks = [(image, label or None)]; stack at full width, shrink all together until they fit one A4."""
    cw = W - 2 * M
    need = sum((LAB if lab else 0) + im.height * cw / im.width for im, lab in blocks) + 20 * (len(blocks) - 1)
    s = min(1.0, (H - 2 * M) / need)
    out = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(out); y = M
    for im, lab in blocks:
        if lab:
            dr.text((M, y + 8), lab, fill=(20, 40, 90), font=FONT); y += LAB
        tw = int(cw * s); th = int(im.height * tw / im.width)
        out.paste(im.resize((tw, th)), (M + (cw - tw) // 2, y)); y += th + 20
    return out, s


ds = D + "Data Science PYQs+Important.pdf"
pq = D + "pyq.pdf"
SHEETS = [
    [(page(ds, 1, (0.03, 0.10, 0.97, 0.925)), "Nov-Dec 2022 end-sem (ME46317 Data Science)"), (page(ds, 2, (0.03, 0.12, 0.97, 0.43)), None)],
    [(page(ds, 4, (0.05, 0.10, 0.92, 0.885)), "Nov-Dec 2023 end-sem (ME46327/ME46317)"), (page(ds, 5, (0.05, 0.21, 0.92, 0.70)), None)],
    [(page(ds, 3, (0, 0.21, 0.5, 0.79), dpi=260), "Nov-Dec 2024 end-sem (ME46327/ME46317), page 1 (photo, left half)")],
    [(page(ds, 3, (0.5, 0.21, 1, 0.79), dpi=260), "Nov-Dec 2024 end-sem, page 2 (photo, right half)")],
    [(page(pq, 0, (0.04, 0.04, 0.97, 0.97)), "Nov-Dec 2025 end-sem (ME46327/ME46317), page 1")],
    [(page(pq, 1, (0.04, 0.04, 0.97, 0.97)), "Nov-Dec 2025 end-sem, page 2")],
    [(photo(D + "WhatsApp Image 2026-11-29 at 6.47.31 PM (1).jpeg", (0, 0.12, 1, 0.62)), "MST-2, 15 Oct 2025"),
     (page(MST, 6, (0, 0.12, 1, 0.86)), "MST-1, 3 Sep 2026"),
     (page(MST, 7, (0, 0.14, 1, 0.82)), "MST-2, 15 Oct 2026")],
]
imgs = []
for b in SHEETS:
    im, s = sheet(b); imgs.append(im); print(f"sheet {len(imgs)}: scale {s:.2f}")
imgs[0].save(OUT, save_all=True, append_images=imgs[1:], resolution=200)
print(len(imgs), "A4 pages ->", OUT)
