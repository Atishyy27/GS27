#!/usr/bin/env python3
"""Copy the standalone course study sites into GS27 so they are served from public/study/<code>/.

  python scripts/import_study_sites.py            # import every site in SITES
  python scripts/import_study_sites.py me46018    # import one

Stage 1 of moving the course sites into GS27 (plans/super-site.md): the old engine runs unchanged, same origin,
and the subject page links to it. Each source is the clean copy that was deployed to its own Vercel project
(textbook figures already removed by the old dist step). This script:
  - copies the site, skipping deploy-only files (.vercel, vercel.json, api/, package.json, catalogs, notes),
  - deletes images that no page, script or data file points to (the shared engine folder left other
    courses' images in some copies),
  - turns off the old progress sync (it wrote to one shared blob per Vercel project; GS27 accounts replace it),
  - prints files and bytes kept and dropped per site.
Re-running replaces public/study/<code>/ completely.
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.normpath(os.path.join(HERE, "..", "public", "study"))

# code -> site folder to copy. Since 12 Dec 2026 every site is made from its source pack in content/study by
# content/study/tools/publish.py (build -> assemble -> extra), which writes content/study/out/<CODE>/ and then runs
# this script. ME46018's pack has its textbook figures and textbook numericals removed (copyright).
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "content", "study", "out"))
SITES = {c: os.path.join(OUT, c.upper()) for c in ("me46018", "me46020", "me46327", "me46220", "me46051")}

# per-site files that were for one student's exam night, not for GS27 readers (print/ = 30 MB of PDFs whose
# questions are already in the site; tasks/likely/check = personal plan pages, likely is inside Quick revise now)
EXTRA_SKIP = {"me46051": {"print", "tasks.html", "likely.html", "lookup.html"}, "me46220": {"check.html"}}
# menu links that pointed at those files
DROP_LINKS = {"me46051": ("tasks.html", "print/", "likely.html"), "me46220": ("check.html",)}

# one engine for every site: study-engine/app.js + app.css replace each copy's own (older) engine, so a fix lands
# in all subjects at once. index.html loads them with ?v=<ENGINE_TAG>; bump it after editing the engine.
ENGINE = os.path.normpath(os.path.join(HERE, "..", "study-engine"))
ENGINE_TAG = "gs1"
# per-site data fixes for GS27 hosting (absolute links that pointed at the old site's own root)
DATA_FIX = {}  # ME46327 revisionUrl is fixed in its pack now

SKIP_NAMES = {".vercel", "vercel.json", "api", "package.json", "node_modules", "SCHEMA.md", "PAGES.md",
              "catalog.json", "catalog-pages.json", "manifest.json", ".DS_Store"}
TEXT_EXT = {".html", ".js", ".json", ".css", ".webmanifest", ".svg", ".txt"}
REF = re.compile(r"img/[A-Za-z0-9_./-]+")
SYNC_OLD = re.compile(r"const SYNC_ON = /\^https:/\.test\(location\.protocol\) && !SELF;")
SYNC_NEW = "const SYNC_ON = false; // GS27: the old per-site blob sync is off; progress stays on this device"


def size_of(paths):
    return sum(os.path.getsize(p) for p in paths)


def walk(root):
    for d, _, files in os.walk(root):
        for f in files:
            yield os.path.join(d, f)


def import_site(code, src):
    if not os.path.isdir(src):
        sys.exit(f"{code}: source missing: {src}")
    dest = os.path.join(PUBLIC, code)
    if not os.path.normpath(dest).startswith(PUBLIC + os.sep):
        sys.exit(f"{code}: refusing to write outside {PUBLIC}")
    if os.path.exists(dest):
        shutil.rmtree(dest)
    skip = SKIP_NAMES | EXTRA_SKIP.get(code, set())
    shutil.copytree(src, dest, ignore=lambda d, names: [n for n in names if n in skip])
    course = os.path.join(dest, "data", "course.js")
    if DROP_LINKS.get(code) and os.path.exists(course):
        c = open(course, encoding="utf-8").read()
        c2 = re.sub(r'\{"label": "[^"]*", "url": "(?:' + "|".join(re.escape(x) for x in DROP_LINKS[code]) + r')[^"]*"\},? ?', "", c)
        c2 = c2.replace(", ]", "]")
        open(course, "w", encoding="utf-8", newline="").write(c2)
        print(f"{code}: menu links dropped {c.count('url') - c2.count('url')}")

    # every img/... string in text files outside img/ (dims.js lists every image, so it does not count as a use)
    refs = set()
    for p in walk(dest):
        rel = os.path.relpath(p, dest).replace("\\", "/")
        if rel.startswith("img/") or os.path.splitext(p)[1].lower() not in TEXT_EXT:
            continue
        refs.update(REF.findall(open(p, encoding="utf-8", errors="ignore").read()))
    dirs = tuple(r for r in refs if r.endswith("/"))  # e.g. resources.js "local": "img/lab/" -> pages built at runtime

    img_root = os.path.join(dest, "img")
    kept, dropped = [], []
    if os.path.isdir(img_root):
        for p in walk(img_root):
            rel = os.path.relpath(p, dest).replace("\\", "/")
            if rel == "img/dims.js" or rel in refs or rel.startswith(dirs):
                kept.append(p)
            else:
                dropped.append(p)
    dropped_bytes = size_of(dropped)
    for p in dropped:
        os.remove(p)
    for d, subdirs, files in sorted(os.walk(img_root, topdown=False), reverse=False):
        if d != img_root and not os.listdir(d):
            os.rmdir(d)

    for f in ("app.js", "app.css"):
        shutil.copyfile(os.path.join(ENGINE, f), os.path.join(dest, "assets", f))
    idx = os.path.join(dest, "index.html")
    ih = open(idx, encoding="utf-8").read()
    ih = re.sub(r"assets/(app\.js|app\.css)(\?v=[a-z0-9]+)?", lambda m: f"assets/{m.group(1)}?v={ENGINE_TAG}", ih)
    open(idx, "w", encoding="utf-8", newline="").write(ih)
    for rel, old, new in DATA_FIX.get(code, []):
        fp = os.path.join(dest, rel); t = open(fp, encoding="utf-8").read()
        if old not in t:
            sys.exit(f"{code}: data fix not found in {rel}: {old}")
        open(fp, "w", encoding="utf-8", newline="").write(t.replace(old, new))

    # root-absolute links (/vendor/..., /scroll) worked on each site's own domain but point at GS27's root here
    rooted = 0
    for p in walk(dest):
        if p.endswith(".html"):
            t = open(p, encoding="utf-8").read()
            t2, n = re.subn(r'(src|href)="/(vendor|assets|data|img|scroll)', r'\1="\2', t)
            t2, n2 = re.subn(r'href="/#/', 'href="index.html#/', t2); n += n2
            if n:
                open(p, "w", encoding="utf-8", newline="").write(t2); rooted += n
    if rooted:
        print(f"{code}: root-absolute links made relative {rooted}")

    patched = 0
    for p in walk(dest):
        if p.endswith(os.path.join("assets", "app.js")):
            s = open(p, encoding="utf-8").read()
            s2, n = SYNC_OLD.subn(SYNC_NEW, s)
            if n != 1:
                sys.exit(f"{code}: expected one SYNC_ON line in {p}, found {n}")
            open(p, "w", encoding="utf-8", newline="").write(s2)
            patched += n

    total = list(walk(dest))
    print(f"{code}: {len(total)} files, {size_of(total) / 1e6:.1f} MB kept | images kept {len(kept)}, "
          f"dropped {len(dropped)} ({dropped_bytes / 1e6:.1f} MB) | sync patched {patched}")


if __name__ == "__main__":
    want = [a.lower() for a in sys.argv[1:]] or list(SITES)
    for c in want:
        if c not in SITES:
            sys.exit(f"unknown site {c}; known: {', '.join(SITES)}")
        import_site(c, SITES[c])
