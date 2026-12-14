#!/usr/bin/env python3
"""Publish one course study site into GS27 from its source pack.

  python content/study/tools/publish.py ME46051          # one subject
  python content/study/tools/publish.py all              # every pack

Steps: questions_md.py turns packs/<CODE>/questions/*.md into the JSON the build reads -> build.py checks the pack and writes packs/<CODE>/built/ (stops on any error) -> assemble.py makes the
site in content/study/out/<CODE>/ -> packs/<CODE>/extra/ is copied on top (pages and data the generators made
once: mocks, graphs, plain-text sheets, print pages) -> apps/web/scripts/import_study_sites.py copies it into
apps/web/public/study/<code>/ with the shared engine. Each step is logged to ~/claude-logs or ./logs and the
run ends with PASS or FAIL.
"""
import datetime, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(STUDY))
IMPORT = os.path.join(REPO, "apps", "web", "scripts", "import_study_sites.py")
LOGDIR = os.path.join(os.path.expanduser("~"), "claude-logs") if os.path.isdir(os.path.join(os.path.expanduser("~"), "claude-logs")) else os.path.join(STUDY, "logs")
os.makedirs(LOGDIR, exist_ok=True)
LOG = os.path.join(LOGDIR, f"publish-{datetime.datetime.now():%Y%m%d-%H%M%S}.log")


def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def run(args):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"$ {' '.join(args)}\n{r.stdout}{r.stderr}\n")
    last = (r.stdout.strip().splitlines() or [""])[-1]
    return r.returncode, last


def publish(code):
    code = code.upper()
    if not os.path.isfile(os.path.join(STUDY, "packs", code, "course.json")):
        log(f"{code}: no packs/{code}/course.json"); return False
    if os.path.isdir(os.path.join(STUDY, "packs", code, "questions")):
        rc, last = run([os.path.join(HERE, "questions_md.py"), "import", code])
        log(f"{code}: questions -> {last}")
        if rc != 0:
            return False
    rc, last = run([os.path.join(HERE, "build.py"), "--pack", code])
    log(f"{code}: build -> {last}")
    if rc != 0:
        return False
    out = os.path.join(STUDY, "out", code)
    rc, last = run([os.path.join(HERE, "assemble.py"), "--pack", code, "--out", out])
    log(f"{code}: assemble -> {last}")
    if rc != 0:
        return False
    extra = os.path.join(STUDY, "packs", code, "extra")
    if os.path.isdir(extra):
        shutil.copytree(extra, out, dirs_exist_ok=True)
        log(f"{code}: extra copied on top")
    rc, last = run([IMPORT, code.lower()])
    log(f"{code}: import -> {last}")
    return rc == 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    want = sys.argv[1]
    codes = sorted(d for d in os.listdir(os.path.join(STUDY, "packs"))) if want.lower() == "all" else [want]
    ok = all([publish(c) for c in codes])
    log("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
