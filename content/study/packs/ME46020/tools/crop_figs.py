import json, os, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
RAW = os.path.join(PACK, "raw")
OUT = os.path.join(PACK, "built", "qfig")
os.makedirs(OUT, exist_ok=True)

# question id -> (source image, (x0, y0, x1, y1) as fractions of width/height) or a ready crop file
CROPS = {
    "23-1c": ("png/Feb2023FEM22A_p1.png", (0.18, 0.405, 0.52, 0.50)),
    "23-2a": ("png/Feb2023FEM22A_p1.png", (0.18, 0.56, 0.67, 0.66)),
    "23-3a": ("png/Feb2023FEM22A_p1.png", (0.32, 0.745, 0.71, 0.835)),
    "23-4a": ("png/Feb2023FEM22A_p2.png", (0.18, 0.30, 0.50, 0.49)),
    "23-4b": ("png/Feb2023FEM22A_p2.png", (0.53, 0.33, 0.82, 0.46)),
    "25-2c": ("png/April2025ME4667_p1.png", (0.12, 0.66, 0.73, 0.895)),
    "25-3b": ("png/April2025ME4667_p2.png", (0.14, 0.13, 0.49, 0.315)),
    "25-3c": ("png/April2025ME4667_p2.png", (0.53, 0.15, 0.95, 0.315)),
    "25-4a": ("png/April2025ME4667_p2.png", (0.18, 0.44, 0.51, 0.64)),
    "25-4b": ("png/April2025ME4667_p2.png", (0.60, 0.49, 0.90, 0.64)),
    "24-1c": ("zip-2211/crop_q1c.png", None),
    "24-2a": ("png/April2024_p1.jpeg", (0.19, 0.45, 0.66, 0.59)),
    "24-2c": ("zip-2211/crop_q2c.png", None),
    "24-3a": ("zip-2211/crop_q3a.png", None),
    "m26-1": ("WhatsApp Image 2026-11-21 at 1.43.13 AM.jpeg", (0.14, 0.235, 0.66, 0.40)),
    "m26-1or": ("WhatsApp Image 2026-11-21 at 1.43.13 AM.jpeg", (0.71, 0.185, 0.90, 0.395)),
    "m26-2": ("WhatsApp Image 2026-11-21 at 1.43.13 AM.jpeg", (0.16, 0.58, 0.87, 0.71)),
    "m26b-1": ("mst12/p2.png", (0.13, 0.31, 0.42, 0.61)),
    "m26b-1or": ("mst12/p2.png", (0.48, 0.39, 0.88, 0.61)),
    "a1-19": ("png/Assignment01Uni_p2.png", (0.19, 0.28, 0.71, 0.40)),
    "a1-21": ("png/Assignment01Uni_p2.png", (0.19, 0.60, 0.73, 0.77)),
    "a1-23": ("png/Assignment01Uni_p3.png", (0.18, 0.345, 0.57, 0.48)),
    "a1-24": ("png/Assignment01Uni_p3.png", (0.18, 0.62, 0.53, 0.76)),
}

done = {}
for qid, (src, box) in CROPS.items():
    im = Image.open(os.path.join(RAW, src)).convert("RGB")
    if box:
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    if im.width > 900:
        im = im.resize((900, int(im.height * 900 / im.width)))
    im.convert("P", palette=Image.ADAPTIVE, colors=64).save(os.path.join(OUT, qid + ".png"), optimize=True)
    done[qid] = "qfig/" + qid + ".png"

p = os.path.join(PACK, "pyq-source.json")
src = json.load(open(p, encoding="utf-8"))
for q in src:
    if q["id"] in done:
        q["fig"] = done[q["id"]]
    elif q["id"] == "m26b-1":
        q["fig"] = done.get("m26b-1")
json.dump(src, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# contact sheet for checking
ims = [Image.open(os.path.join(OUT, k + ".png")).convert("RGB") for k in done]
ims = [i.resize((300, max(1, int(i.height * 300 / i.width)))) for i in ims]
cols = 6
rows = (len(ims) + cols - 1) // cols
hmax = max(i.height for i in ims)
sheet = Image.new("RGB", (cols * 300, rows * hmax), "white")
for n, i in enumerate(ims):
    sheet.paste(i, ((n % cols) * 300, (n // cols) * hmax))
sheet.save(os.path.join(OUT, "_sheet.png"))
print("figures", len(done), list(done))
