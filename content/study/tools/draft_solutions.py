#!/usr/bin/env python3
"""Draft a new paper's questions and worked solutions with your own AI key. Nothing reaches the site until a
person has read each answer and removed `draft: true`.

  set GEMINI_API_KEY=...      (free key from aistudio.google.com; or OPENAI_API_KEY / ANTHROPIC_API_KEY)
  python content/study/tools/draft_solutions.py --pack ME46051 --paper paper.pdf --exam "End-sem Nov-Dec 2026" --year 2026
  python content/study/tools/draft_solutions.py ... --dry-run      # show what would be sent, send nothing

What it sends: the paper's text, the subject's unit titles, the writing standard (SPEC.md if the pack has one)
and two existing question files as examples. What it writes: packs/<CODE>/questions/<id>.md, one per question
part, each with `draft: true`. Existing files are never overwritten. The key is read from your environment and
is not written anywhere.

Then for every draft: check the question text against the paper word for word, re-do every number (add a
`check` entry so the build recomputes it), fix the unit, delete the `draft: true` line, and open a pull request.
"""
import argparse, glob, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PACKS = os.path.join(os.path.dirname(HERE), "packs")

PROVIDERS = [  # (env var, name, default model)
    ("GEMINI_API_KEY", "gemini", "gemini-2.5-flash"),
    ("OPENAI_API_KEY", "openai", "gpt-4o-mini"),
    ("ANTHROPIC_API_KEY", "anthropic", "claude-haiku-4-5"),
]


def paper_text(path):
    if path.lower().endswith(".pdf"):
        try:
            import fitz  # PyMuPDF
            return "\n".join(p.get_text() for p in fitz.open(path))
        except ImportError:
            from pypdf import PdfReader  # pip install pypdf
            return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    return open(path, encoding="utf-8").read()


def call(provider, model, key, prompt):
    if provider == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        headers = {"Content-Type": "application/json"}
    elif provider == "openai":
        url = "https://api.openai.com/v1/chat/completions"
        body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}"}
    else:
        url = "https://api.anthropic.com/v1/messages"
        body = {"model": model, "max_tokens": 16000, "messages": [{"role": "user", "content": prompt}]}
        headers = {"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.load(r)
    if provider == "gemini":
        return "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
    if provider == "openai":
        return d["choices"][0]["message"]["content"]
    return "".join(b.get("text", "") for b in d["content"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--paper", required=True, help="the paper as PDF (with a text layer) or .txt")
    ap.add_argument("--exam", required=True, help='as students say it, e.g. "End-sem Nov-Dec 2026" or "MST-1 Sep 2026"')
    ap.add_argument("--year", required=True)
    ap.add_argument("--model", help="override the provider's default model")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    code = a.pack.upper()
    pack = os.path.join(PACKS, code)
    qdir = os.path.join(pack, "questions")
    if not os.path.isdir(qdir):
        sys.exit(f"{code}: no questions/ folder; run questions_md.py export {code} first")
    course = json.load(open(os.path.join(pack, "course.json"), encoding="utf-8"))
    units = "\n".join(f"- {u['id']}: {u.get('title', '')}" for u in course["units"])
    spec_p = os.path.join(pack, "SPEC.md")
    spec = open(spec_p, encoding="utf-8").read() if os.path.exists(spec_p) else ""
    examples = sorted(glob.glob(os.path.join(qdir, "*.md")), key=os.path.getsize)
    ex = "\n\n".join(open(p, encoding="utf-8").read() for p in (examples[len(examples) // 2:len(examples) // 2 + 2]))
    text = paper_text(a.paper)
    prompt = f"""You are writing worked solutions for a past exam paper of {code} {course.get('title', '')} at SGSITS Indore.
Exam: {a.exam}. Year: {a.year}.

Units of this subject:
{units}

Writing standard for solutions:
{spec[:12000]}

Two existing question files, showing the exact file format (YAML front matter between --- lines, then the question text):
{ex}

The new paper's text:
{text[:30000]}

Write one file per question part. For each file output exactly:
=== FILE <id>.md ===
<the file>
Use ids like {a.year[-2:]}-<question number><part letter> (e.g. {a.year[-2:]}-3b); for an MST use m{a.year[-2:]}a-<n>.
Copy the question text word for word from the paper. Set year: '{a.year}', exam: {a.exam}, slotUnit and unit to the best unit,
draft: true, and leave check: [] unless you are sure of a number. Every formula in LaTeX between $ signs."""
    if a.dry_run:
        print(prompt[:3000] + f"\n... [{len(prompt)} characters in total; nothing sent]")
        return
    prov = next(((env, name, model) for env, name, model in PROVIDERS if os.environ.get(env)), None)
    if not prov:
        sys.exit("set one of GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY (a free Gemini key works)")
    env, name, model = prov
    out = call(name, a.model or model, os.environ[env], prompt)
    written, skipped = [], []
    for m in re.finditer(r"=== FILE ([\w.-]+)\.md ===\n(.*?)(?=\n=== FILE |\Z)", out, re.S):
        fid, body = m.group(1), m.group(2).strip().strip("`")
        if not body.startswith("---"):
            body = "---\n" + body
        if "draft: true" not in body:
            body = body.replace("---\n", "---\ndraft: true\n", 1)
        p = os.path.join(qdir, fid + ".md")
        if os.path.exists(p):
            skipped.append(fid); continue
        open(p, "w", encoding="utf-8", newline="\n").write(body + "\n")
        written.append(fid)
    print(f"{name} {a.model or model}: wrote {len(written)} drafts ({', '.join(written)})" + (f"; kept existing {', '.join(skipped)}" if skipped else ""))
    print("Next: read every draft against the paper, fix it, remove 'draft: true', then run publish.py " + code)


if __name__ == "__main__":
    main()
