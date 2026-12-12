import json, glob, os

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = os.path.join(os.path.dirname(HERE), "units")
SRC = {q["id"]: q for q in json.load(open(os.path.join(os.path.dirname(HERE), "pyq-source.json"), encoding="utf-8"))}

# child -> (type, head). Heads get repeat none. Same-answer children are folded (Also asked as).
LINKS = {
    "23-1c": ("concept", "m26-1"), "a1-21": ("concept", "m26-1"),
    "23-2b": ("concept", "m26-1or"), "a1-19": ("concept", "m26-1or"), "a1-22": ("concept", "m26-1or"),
    "25-1c": ("concept", "a1-20"),
    "a1-05": ("concept", "23-1b"), "a1-06": ("concept", "23-1b"),
    "a1-10": ("concept", "25-1a"),
    "a1-11": ("concept", "25-1b"), "23-1a": ("concept", "25-1b"),
    "25-2c": ("concept", "m26-2"), "23-2a": ("concept", "m26-2"),
    "25-2a": ("concept", "23-2c"), "a1-18": ("concept", "23-2c"),
    "23-3a": ("concept", "25-3c"),
    "m26-3": ("concept", "25-3a"),
    "23-4a": ("concept", "25-4c"), "25-4a": ("concept", "25-4c"),
    "23-4b": ("exact", "25-4b"),
    "23-5a": ("concept", "25-5b"),
    "23-5b": ("exact", "25-5a"),
}
FOLD = {"25-2a", "a1-18", "23-5a"}
NOTES = {"25-1c": "Same method as A1 Q20 2026 (weak form only, variable source q(x))"}
HEADS = set(h for _, h in LINKS.values())

data = {}
for f in glob.glob(os.path.join(UNITS, "u*", "pyq-solutions.json")):
    data[f] = json.load(open(f, encoding="utf-8"))
where = {k: f for f, d in data.items() for k in d}

for f, d in data.items():
    for k, v in d.items():
        if k in LINKS:
            t, h = LINKS[k]
            note = "Same answer as " + SRC[h]["label"] + " " + SRC[h]["year"] if (k in FOLD or t == "exact") else "Same method as " + SRC[h]["label"] + " " + SRC[h]["year"] + " (different data)"
            v["repeat"] = {"type": t, "of": h, "note": NOTES.get(k, note)}
        elif k in HEADS or v["repeat"]["type"] != "none":
            v["repeat"] = {"type": "none", "of": None, "note": "first appearance; repeats point here"}

for k in list(FOLD) + ["25-1c"]:  # 25-1c is no longer folded: strip the stale "Also asked as" line from its head
    h = LINKS[k][1]
    steps = data[where[h]][h]["solution"]["steps"]
    steps[:] = [s for s in steps if "Also asked as" not in s.get("say", "")]
for h in sorted(set(LINKS[k][1] for k in FOLD)):
    kids = [k for k in FOLD if LINKS[k][1] == h]
    txt = ", ".join(SRC[k]["label"] + " " + SRC[k]["year"] for k in sorted(kids))
    data[where[h]][h]["solution"]["steps"].append({"say": "Also asked as " + txt + ": write this same answer."})

for f, d in data.items():
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("links", len(LINKS), "folded", len(FOLD), "heads", len(HEADS))
