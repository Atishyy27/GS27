"""Append a past-paper map to each site text file (text/unitN.txt) so ChatGPT knows when/where/how much each unit and type is asked."""
import json, sys, re, datetime, pathlib
SITE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("C:/Users/Atishay Jain/Desktop/vnc-study")
LOG = pathlib.Path.home()/"claude-logs"/f"gen_pyq_map_txt-{datetime.datetime.now():%Y%m%d-%H%M%S}.log"
def log(m): LOG.parent.mkdir(exist_ok=True); open(LOG,"a",encoding="utf-8").write(m+"\n"); print(m)
def where(b, i):
    return f"{b[i]['exam']} {b[i]['label']} [{b[i]['marks']}m]" if i in b else i
MARK = "\n\n===== PAST PAPER MAP"
Q = json.load(open("pyq-source.json", encoding="utf-8"))
ES = ["End-sem Nov-Dec 2025","End-sem Nov 2024","End-sem Dec 2023","End-sem Nov 2019","End-sem Nov 2018"]
ok = True
_fj = (SITE/"data"/"figs.js").read_text(encoding="utf-8")
FG = json.loads(re.search(r"window.FIGURES=(.*?);\n", _fj).group(1)); FA = json.loads(re.search(r"window.FIG_ATTACH=(.*?);\n", _fj).group(1))
for k in range(1, 6):
    u = json.load(open(f"units/u{k}/unit.json", encoding="utf-8"))
    qs = [q for q in Q if q["slotUnit"] == f"u{k}"]
    byid = {q["id"]: q for q in qs}
    tmap = {}
    SOL = json.load(open(f"units/u{k}/pyq-solutions.json", encoding="utf-8"))
    L = [f"{MARK} (Unit {k}: {u['title']}) =====",
         "Source: real ME46051 papers, SGSITS Indore. End-sem = 3 h, 70 marks, 5 questions (one per unit, usually 2+2+3+7 style parts, OR options). MST = mid-sem test.",
         f"Total past parts in this unit: {len(qs)} ({sum(1 for q in qs if q['exam'].startswith('End'))} end-sem, {sum(1 for q in qs if q['exam'].startswith('MST'))} MST).", "",
         "Marks from this unit in each end-sem (OR options counted):"]
    for e in ES:
        m = [q for q in qs if q["exam"] == e]
        L.append(f"- {e}: {sum(q['marks'] or 0 for q in m)} marks over {len(m)} parts")
    L += ["", "How often each numerical type was asked (ids = year-question+part, m = MST):"]
    for t in u.get("numericalTypes", []):
        a = t.get("asked", [])
        for i in a: tmap.setdefault(i, t["id"])
        miss = [i for i in a if i not in byid]
        if miss: log(f"WARN u{k} {t['id']} ids not in source: {miss}")
        L.append(f"- {t['id']} {t['name']}: asked {len(a)} times -> {', '.join(where(byid, i) for i in a) or 'not yet asked'}")
    L += ["", "Every past question in this unit with its full worked answer, newest first. The answers and numbers were computed and checked in Python; explain them, do not change them."]
    for q in sorted(qs, key=lambda q: (q["exam"].startswith("MST"), -int(re.search(r"20\d\d", q["exam"]).group()), q["id"])):
        L += ["", f"### {q['exam']} | {q['label']}{' (OR)' if q.get('or') else ''} | {q['marks']} marks | type {tmap.get(q['id'], 'theory/other')} | id {q['id']}", "QUESTION: " + q["text"]]
        if q.get("figure"): L.append("FIGURE IN PAPER: " + q["figure"])
        s_ = SOL.get(q["id"], {}).get("solution", {})
        if not s_: L.append("(no worked answer)"); continue
        if s_.get("given"): L.append("GIVEN: " + "; ".join(map(str, s_["given"])))
        if s_.get("find"): L.append("TO FIND: " + "; ".join(map(str, s_["find"])))
        for f_ in s_.get("formulas", []): L.append(f"FORMULA ({f_.get('name','')}): {f_.get('latex','')}" + (f"  where {f_['where']}" if f_.get("where") else ""))
        if s_.get("why"): L.append("WHY THIS METHOD: " + s_["why"])
        for st in s_.get("steps", []):
            L.append("  " + (st.get("say", "") if isinstance(st, dict) else str(st)) + ((" " + st["latex"]) if isinstance(st, dict) and st.get("latex") else ""))
        ans = s_.get("answer"); ans = ans.get("text") if isinstance(ans, dict) else ans
        L.append("ANSWER: " + str(ans))
        if s_.get("assumptions"): L.append("ASSUMPTIONS: " + " | ".join(s_["assumptions"]))
        for fid in FA.get(q["id"], []):
            fg = FG.get(fid, {}); L.append("GRAPH TO DRAW (picture: https://vnc-study.vercel.app/" + fg.get("src", "") + "): " + fg.get("caption", "") + " Points: " + " | ".join(fg.get("explain", [])))
        if s_.get("figureHint"): L.append("SKETCH: " + s_["figureHint"])
        if s_.get("examTip"): L.append("EXAM TIP: " + s_["examTip"])
    f = SITE/"text"/f"unit{k}.txt"
    body = f.read_text(encoding="utf-8").split(MARK)[0]
    f.write_text(body + "\n".join(L) + "\n", encoding="utf-8")
    log(f"u{k}: {len(qs)} questions, {len(tmap)} tagged to a type -> {f}")
allf = SITE/"text"/"all-units.txt"
head = allf.read_text(encoding="utf-8").split("UNIT 1:")[0]
allf.write_text(head + "\n\n".join((SITE/"text"/f"unit{k}.txt").read_text(encoding="utf-8") for k in range(1, 6)), encoding="utf-8")
n = sum(1 for _ in Q); got = sum(int(re.search(r"u\d: (\d+)", l).group(1)) for l in open(LOG, encoding="utf-8") if re.match(r"u\d:", l))
log(f"questions in source {n}, written {got}"); log("PASS" if n == got else "FAIL")
