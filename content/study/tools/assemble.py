#!/usr/bin/env python3
"""Assemble one servable site for a subject pack.

  python tools/assemble.py --pack ME46018 --out C:/tmp/site-ME46018

Copies the shell (site/, minus dev/) into --out, then overwrites from the pack:
  data/uN.js, data/report.json   from packs/<code>/built/ (run build.py --pack first)
  data/course.js, data/resources.js, manifest.webmanifest   generated from course.json
  index.html  storage-prefix meta  from course.json storagePrefix
Never touches site/ itself. Refuses to write into site/ or the pack.
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.join(ROOT, "site")


def opt(name):
    a = sys.argv[1:]
    for i, x in enumerate(a):
        if x == name and i + 1 < len(a):
            return a[i + 1]
        if x.startswith(name + "="):
            return x.split("=", 1)[1]


def js(o):
    return json.dumps(o, indent=2, ensure_ascii=False)


def main():
    code, out = opt("--pack"), opt("--out")
    if not code or not out:
        sys.exit("usage: assemble.py --pack CODE --out DIR")
    pack = os.path.join(ROOT, "packs", code)
    cj = os.path.join(pack, "course.json")
    if not os.path.isfile(cj):
        sys.exit(f"no {cj}")
    out = os.path.abspath(out)
    for guard in (SITE, pack):
        g = os.path.abspath(guard)
        if out == g or out.startswith(g + os.sep):
            sys.exit(f"refusing to write inside {g}")
    course = json.load(open(cj, encoding="utf-8"))
    resources = course.pop("resources", {})
    built = os.path.join(pack, "built")
    unit_ids = [u["id"] for u in course["units"]]
    missing = [u for u in unit_ids if not os.path.isfile(os.path.join(built, u + ".js"))]
    if missing:
        sys.exit(f"built/ missing {missing}; run: python tools/build.py --pack {code}")
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(SITE, out, ignore=shutil.ignore_patterns("dev", "src", ".vercel"))
    data = os.path.join(out, "data")
    os.makedirs(data, exist_ok=True)
    for u in unit_ids:
        shutil.copyfile(os.path.join(built, u + ".js"), os.path.join(data, u + ".js"))
    if os.path.isfile(os.path.join(built, "report.json")):
        shutil.copyfile(os.path.join(built, "report.json"), os.path.join(data, "report.json"))
    with open(os.path.join(data, "course.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("window.COURSE = " + js(course) + ";\n")
    with open(os.path.join(data, "resources.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("window.RESOURCES = " + js(resources) + ";\n")
    mpath = os.path.join(out, "manifest.webmanifest")
    man = json.load(open(mpath, encoding="utf-8"))
    man["name"] = f"{course['code']} {course['title']}"
    man["short_name"] = course["code"]
    man["description"] = f"Study site for {course['code']} {course['title']}"
    with open(mpath, "w", encoding="utf-8", newline="\n") as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
        f.write("\n")
    pfx = course.get("storagePrefix") or course["code"].lower() + ":"
    ipath = os.path.join(out, "index.html")
    html = open(ipath, encoding="utf-8", newline="").read()
    html, n = re.subn(r'(<meta name="storage-prefix" content=)"[^"]*"', lambda m: m.group(1) + json.dumps(pfx), html, count=1)
    # course.json "extraData": more data files the page must load (mocks.js, figs.js), kept in packs/<CODE>/extra/
    extra = course.get("extraData") or []
    if extra:
        html, k = re.subn(r'(window\.ME_DATA = \[[^\]]*)\]', lambda m: m.group(1) + "".join(", " + json.dumps(x) for x in extra) + "]", html, count=1)
        if k != 1:
            sys.exit("index.html has no window.ME_DATA list to extend")
        n = n or k
    if n:
        with open(ipath, "w", encoding="utf-8", newline="") as f:
            f.write(html)
    print(f"ASSEMBLED {code} -> {out} ({len(unit_ids)} units, prefix {pfx})")


if __name__ == "__main__":
    main()
