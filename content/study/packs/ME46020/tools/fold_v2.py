import json, glob, os

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.dirname(HERE)
SRC = {q["id"]: q for q in json.load(open(os.path.join(PACK, "pyq-source.json"), encoding="utf-8"))}

# child -> (type, head). Heads: repeat none. Assignment items only ever point at exam heads, never fold.
LINKS = {
    # U1: Galerkin card, weighted-residual theory card, springs card, Rayleigh-Ritz card
    "23-1a": ("concept", "25-1b"), "25-1a": ("concept", "25-1b"),
    "24-1a": ("concept", "23-1b"), "25-1c": ("concept", "23-1b"),
    "23-1c": ("concept", "m26-1"), "24-1c": ("concept", "m26-1"),
    "24-1b": ("concept", "m26-1or"),
    # U2: stepped-bar card, stiffness card, shape-function card (23-2b R-R stands alone in U2)
    "25-2c": ("concept", "m26-2"), "23-2a": ("concept", "m26-2"), "24-2a": ("concept", "m26-2"), "24-2c": ("concept", "m26-2"),
    "24-2b": ("concept", "25-2b"),
    "25-2a": ("concept", "23-2c"),
    # U3: truss card, beam card, Hermite card, energy-method card
    "m26b-1": ("exact", "25-3b"), "25-3a": ("concept", "25-3b"), "m26-3": ("concept", "25-3b"),
    "23-3a": ("concept", "25-3c"), "24-3a": ("concept", "25-3c"), "m26b-1or": ("concept", "25-3c"),
    "24-3b": ("concept", "23-3c"),
    "24-3c": ("concept", "23-3b"),
    # U4: CST card, quad card, Gauss card (plane stress stands alone)
    "23-4b": ("exact", "25-4b"), "24-4c": ("concept", "25-4b"),
    "m26b-2": ("exact", "25-4c"), "23-4a": ("concept", "25-4c"), "25-4a": ("concept", "25-4c"),
    "24-4b": ("exact", "23-4c"), "m26b-3": ("concept", "23-4c"),
    # U5: mass card, frequency card, Hamilton + modal card
    "23-5b": ("exact", "25-5a"), "24-5a": ("exact", "25-5a"),
    "23-5a": ("concept", "25-5b"), "24-5c": ("exact", "25-5b"),
    "23-5c": ("concept", "24-5b"), "25-5c": ("concept", "24-5b"),
    # assignment -> exam heads (kin chips only, never folded)
    "a1-21": ("concept", "m26-1"), "a1-19": ("concept", "23-2b"), "a1-22": ("concept", "23-2b"),
    "a1-20": ("concept", "25-1c"), "a1-05": ("concept", "23-1b"), "a1-06": ("concept", "23-1b"),
    "a1-10": ("concept", "25-1a"), "a1-11": ("concept", "25-1b"), "a1-18": ("concept", "23-2c"),
    "a1-03": ("concept", "24-3c"),
}
FOLD = {"25-2a", "24-2b", "24-3b", "23-5a", "23-5c"}
SIMILAR = {"24-1a", "24-1b", "m26-3"}
NOTES = {
    "23-5c": "Same as Q5(b) 2024 (that one also asks the procedure for element equations)",
    "24-2b": "Same derivation as Q2(b) 2025 (2025 adds the distributed-load vector)",
}

data = {}
for f in glob.glob(os.path.join(PACK, "units", "u*", "pyq-solutions.json")):
    data[f] = json.load(open(f, encoding="utf-8"))
where = {k: f for f, d in data.items() for k in d}
heads = set(h for _, h in LINKS.values())
for k, (t, h) in LINKS.items():
    assert k in where and h in where, (k, h)
    assert k.startswith("a1-") or h not in LINKS, ("head is also a child", h)

for f, d in data.items():
    for k, v in d.items():
        steps = v["solution"]["steps"]
        steps[:] = [s for s in steps if "Also asked as" not in s.get("say", "")]
        if k in LINKS:
            t, h = LINKS[k]
            same = k in FOLD or t == "exact"
            note = NOTES.get(k) or (("Same answer as " if same else "Same method as ") + SRC[h]["label"] + " " + SRC[h]["year"] + ("" if same else " (different data or wording)"))
            tier = "identical" if same else ("similar" if k in SIMILAR else "different")
            v["repeat"] = {"type": t, "of": h, "note": note, "tier": tier}
        else:
            v["repeat"] = {"type": "none", "of": None, "note": "first appearance; repeats point here" if k in heads else "not repeated"}

for h in sorted(set(LINKS[k][1] for k in FOLD)):
    kids = sorted(k for k in FOLD if LINKS[k][1] == h)
    txt = ", ".join(SRC[k]["label"] + " " + SRC[k]["year"] for k in kids)
    data[where[h]][h]["solution"]["steps"].append({"say": "Also asked as " + txt + ": write this same answer."})

for f, d in data.items():
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("links", len(LINKS), "folded", len(FOLD), "heads", len(heads))
