function ansOpen() { try { return localStorage.getItem((window.ME_PFX || "app:") + "hideAns") !== "1"; } catch (e) { return true; } }
(function () {
"use strict";

const BASE = window.ME_BASE || "";
const PFX = window.ME_PFX || "app:";
const COURSE = Object.assign({ code: "COURSE", title: "Study platform", college: "", exam: {}, facultyHints: [], units: [], paperShape: "" }, window.COURSE || {});
const RES = Object.assign({ pdfs: {}, playlists: [], videos: [], links: [], legacy: [] }, window.RESOURCES || {});
const UNITS = window.UNITS || {};
const ERRORS = [];

const $ = (s, r) => (r || document).querySelector(s);
const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const arr = x => Array.isArray(x) ? x : (x == null || x === "" ? [] : [x]);
const pad2 = n => String(n).padStart(2, "0");
const asset = p => /^(https?:|data:)/.test(p) ? p : BASE + p;
const clamp = (n, a, b) => Math.max(a, Math.min(b, n));
const uniq = a => Array.from(new Set(a));
const sum = a => a.reduce((s, x) => s + x, 0);

function tex(src, display) {
  if (window.katex) {
    try { return window.katex.renderToString(src, { displayMode: !!display, throwOnError: false, strict: "ignore", trust: false }); } catch (e) { ERRORS.push("katex: " + e.message); }
  }
  return '<code class="tex-raw">' + esc(src) + "</code>";
}

function fmt(s) {
  if (s == null) return "";
  s = String(s);
  const slots = [];
  const hold = h => { slots.push(h); return "" + (slots.length - 1) + ""; };
  s = s.replace(/`([^`]+)`/g, (m, c) => hold("<code>" + esc(c) + "</code>"));
  s = s.replace(/\$\$([\s\S]+?)\$\$/g, (m, t) => hold('<span class="math-d">' + tex(t.trim(), true) + "</span>"));
  s = s.replace(/\$([^$\n]+?)\$/g, (m, t) => hold(tex(t.trim(), false)));
  s = esc(s);
  s = s.replace(/\*\*([^*]+?)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\*)/g, "$1<em>$2</em>");
  return s.replace(/(\d+)/g, (m, i) => slots[+i]);
}

function mathBlock(s) {
  if (s == null || s === "") return "";
  s = String(s);
  return s.indexOf("$") >= 0 ? fmt(s) : '<span class="math-d">' + tex(s, true) + "</span>";
}

function plain(s) {
  return String(s == null ? "" : s)
    .replace(/\\(?:mathrm|text|mathbf|operatorname)\{([^}]*)\}/g, "$1")
    .replace(/\\(?:frac)\{([^}]*)\}\{([^}]*)\}/g, "$1 over $2")
    .replace(/\\[a-zA-Z]+/g, " ")
    .replace(/[$`{}^_\\]/g, " ")
    .replace(/\*\*?/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function para(list, cls) {
  return arr(list).map(x => '<p' + (cls ? ' class="' + cls + '"' : "") + ">" + fmt(x) + "</p>").join("");
}
function ul(list, cls) {
  const a = arr(list);
  return a.length ? "<ul" + (cls ? ' class="' + cls + '"' : "") + ">" + a.map(x => "<li>" + fmt(x) + "</li>").join("") + "</ul>" : "";
}
function ol(list, cls) {
  const a = arr(list);
  return a.length ? "<ol" + (cls ? ' class="' + cls + '"' : "") + ">" + a.map(x => "<li>" + fmt(x) + "</li>").join("") + "</ol>" : "";
}

const store = {
  silent: false,
  mem: {},
  get(k, d) {
    try {
      const v = localStorage.getItem(PFX + k);
      if (v != null) return JSON.parse(v);
    } catch (e) { }
    return k in this.mem ? this.mem[k] : d;
  },
  set(k, v) {
    if (this.silent) return;
    this.mem[k] = v;
    try { localStorage.setItem(PFX + k, JSON.stringify(v)); } catch (e) { }
  },
  del(k) {
    if (this.silent) return;
    delete this.mem[k];
    try { localStorage.removeItem(PFX + k); } catch (e) { }
  }
};

const SECS = [
  ["C", "Pictures"], ["A", "Introduction"], ["B", "Beginner explanation"], ["D", "Academic explanation"], ["J", "Definitions"],
  ["E", "Formulas"], ["F", "Worked examples"], ["G", "Exam answers"], ["H", "Quiz"], ["I", "Summary"]
];
const QUICK_SECS = ["C", "J", "E", "F", "G", "I"];
const JUMPS = [["C", "Pictures"], ["E", "Formulas"], ["F", "Examples"], ["G", "Exam answers"], ["H", "Quiz"]];
const dimsOf = src => { const d = (window.IMGDIMS || {})[src]; return d ? { w: d[0], h: d[1], guess: false } : { w: 800, h: 600, guess: true }; };
const gImages = q => "https://www.google.com/search?tbm=isch&q=" + encodeURIComponent(q);

const UL = (COURSE.units && COURSE.units.length ? COURSE.units : Object.keys(UNITS).sort().map((id, i) => ({ id, no: i + 1, title: (UNITS[id] || {}).title || id, short: "" })))
  .map(u => Object.assign({}, u, { data: UNITS[u.id] || null, topics: [], pyqs: [] }));
const UBY = {};
const TOPICS = [], T = {}, FIGS = {}, FORM = {}, PYQS = [], P = {}, KIDS = {}, NUM = [];
UL.forEach(u => {
  UBY[u.id] = u;
  const d = u.data;
  if (!d) return;
  const order = arr(d.topicOrder);
  u.topics = arr(d.topics).slice().sort((a, b) => {
    const ia = order.indexOf(a.id), ib = order.indexOf(b.id);
    return (ia < 0 ? 999 : ia) - (ib < 0 ? 999 : ib) || (a.order || 0) - (b.order || 0);
  });
  u.pyqs = arr(d.pyqs);
});
UL.forEach(u => {
  u.topics.forEach(t => {
    TOPICS.push(t);
    T[t.id] = t;
    arr(t.figures).forEach(f => { FIGS[f.id] = { fig: f, topic: t }; });
    arr(t.formulas).forEach(f => { FORM[f.id] = { f, topic: t }; });
    arr(t.examples).forEach(e => NUM.push({ item: e, topic: t, kind: "example", level: e.level === "exam" ? "exam" : (e.level || "easy"), marks: null }));
    arr(t.recall && t.recall.numerical).forEach(n => NUM.push({ item: n, topic: t, kind: "recall", level: n.level || "medium", marks: n.marks }));
  });
});
(function () {
  const fa = window.FIG_ATTACH || {};
  Object.keys(UNITS).forEach(k => arr((UNITS[k] || {}).pyqs).forEach(p => { if (fa[p.id] && p.solution) p.solution.figures = arr(p.solution.figures).concat(fa[p.id]); }));
})();
(function () {
  const f = window.FIGURES;
  const list = Array.isArray(f) ? f : (f && typeof f === "object" ? Object.keys(f).map(k => Object.assign({ id: k }, f[k])) : []);
  list.forEach(x => {
    if (!x || !x.id || FIGS[x.id]) return;
    const src = x.src || x.file;
    FIGS[x.id] = { fig: { id: x.id, kind: x.kind === "svg" ? "svg" : "img", src, svg: x.svg, alt: x.alt || x.desc || x.id, caption: x.caption || x.desc || "", explain: arr(x.explain), source: x.source }, topic: null };
  });
})();

const YEAR_RANK = y => { const m = /^(\d{4})$/.exec(String(y)); return m ? 3000 - Number(m[1]) : 3100; };
// pyqOrder (course flag): list the exam families in this order, for example end-sem first, then mid-sems, then assignments
const examRankC = p => { const o = COURSE.pyqOrder; if (!o || !o.length) return 0; const e = String(p.exam || ""); const i = o.findIndex(k => e.indexOf(k) === 0); return i < 0 ? o.length : i; };
UL.forEach(u => u.pyqs.forEach(p => PYQS.push(p)));
PYQS.forEach(p => { P[p.id] = p; });
PYQS.forEach(p => {
  const o = p.repeat && p.repeat.of;
  if (o && p.repeat.type !== "none") (KIDS[o] = KIDS[o] || []).push(p.id);
});
PYQS.sort((a, b) => {
  const ua = pyqUnit(a), ub = pyqUnit(b);
  return ua.localeCompare(ub) || examRankC(a) - examRankC(b) || YEAR_RANK(a.year) - YEAR_RANK(b.year) || String(a.label).localeCompare(String(b.label), undefined, { numeric: true });
});

function anchorOf(p) {
  let cur = p, n = 0;
  while (cur && (repeatClass(cur) === "exact" || repeatClass(cur) === "concept") && cur.repeat && P[cur.repeat.of] && n++ < 8) cur = P[cur.repeat.of];
  return cur;
}
const GRP = {}, HEADOF = {}, OCC = {};
PYQS.forEach(p => { const k = p.topic || ("solo-" + p.id); (GRP[k] = GRP[k] || []).push(p); });
Object.keys(GRP).forEach(k => {
  const m = GRP[k], mk = x => (x.marks != null ? Number(x.marks) : /\((d|e)\)/i.test(String(x.label)) ? 7 : -1), h = m.reduce((b, x) => (mk(x) > mk(b) || (mk(x) === mk(b) && YEAR_RANK(x.year) < YEAR_RANK(b.year))) ? x : b, m[0]);
  if (m.length < 2) return;
  m.forEach(x => { HEADOF[x.id] = h; });
  OCC[h.id] = m.filter(x => x !== h);
});
function solScore(p) { const s = p.solution || {}; return arr(s.steps).length * 3 + arr(s.checklist).length + arr(s.figures).length * 2 + (s.answer ? 2 : 0) + (s.why ? 1 : 0); }
function solSource(p) {
  const g = OCC[p.id], own = (p.solution || {});
  if (arr(own.steps).length || own.answer) return p;
  if (!g || !g.length) return p;
  return g.reduce((b, x) => solScore(x) > solScore(b) ? x : b, p);
}
function similarOf(p) {
  const out = [], add = q => { if (q && q.id !== p.id && !out.some(x => x.id === q.id)) out.push(HEADOF[q.id] || q); };
  if (p.repeat && p.repeat.type === "extension" && P[p.repeat.of]) add(P[p.repeat.of]);
  arr(KIDS[p.id]).forEach(k => { if (P[k] && repeatClass(P[k]) === "extension") add(P[k]); });
  if (p.kind === "sketch" || p.kind === "numerical") PYQS.forEach(q => { if (q.topic === p.topic && q.kind === p.kind && !isCollapsed(q) && q.id !== p.id && !(OCC[p.id] || []).includes(q) && out.length < 3) add(q); });
  return out.filter(q => q.id !== p.id && !(OCC[p.id] || []).includes(q)).slice(0, 3);
}
const yearAsc = (a, b) => YEAR_RANK(b.year) - YEAR_RANK(a.year) || String(a.label).localeCompare(String(b.label), undefined, { numeric: true });
function repMark(p) {
  if (!BYTOPIC()) return "";
  const oc = OCC[p.id];
  if (!oc || !oc.length) return "";
  const all = [p].concat(oc).sort(yearAsc);
  return '<div class="repmark" role="note"><b>Asked ' + all.length + 'x</b><span class="chips">' + all.map(x => '<a class="chip" href="javascript:void(0)" data-act="mem-jump" data-id="' + esc(x.id) + '">' + esc(pyqName(x)) + "</a>").join("") + "</span></div>";
}

function pyqUnit(p) {
  if (p.slotUnit) return p.slotUnit;
  const t = T[p.topic];
  return t ? t.unit : "";
}
function repeatClass(p) {
  const r = p.repeat || {};
  if (r.type === "exact" || r.type === "concept" || r.type === "extension") return r.type;
  return (KIDS[p.id] && KIDS[p.id].length) ? "first" : "none";
}
function rootOf(p) {
  let cur = p, n = 0;
  while (cur && cur.repeat && cur.repeat.of && cur.repeat.type !== "none" && n++ < 8) {
    const nx = P[cur.repeat.of];
    if (!nx) return cur.repeat.of;
    cur = nx;
  }
  return cur ? cur.id : null;
}
function pyqName(p) { return shortYear(p.year) + " " + p.label; }
function marksText(p) { return p.marks == null ? "marks not recorded" : p.marks + (p.marks === 1 ? " mark" : " marks"); }

function topicPictures(t) {
  const figs = arr(t.figures);
  const list = figs.filter(f => f.kind !== "svg").concat(figs.filter(f => f.kind === "svg")).map(f => ({ type: "fig", fig: f }));
  arr(t.gallery).forEach(c => arr(c.items).forEach(it => list.push({ type: "gal", concept: c, item: it })));
  return list;
}
function thumbList(t) {
  const pics = topicPictures(t), out = [];
  pics.forEach((p, i) => {
    if (p.type === "fig" && p.fig.kind !== "svg" && p.fig.src) out.push({ i, src: p.fig.src, alt: p.fig.alt || p.fig.caption || "" });
    else if (p.type === "gal" && p.item.file) out.push({ i, src: p.item.file, alt: p.item.alt || p.item.caption || "" });
  });
  return out;
}
const thumbImg = (x, cls) => { const d = dimsOf(x.src); return '<img class="' + cls + '" loading="lazy" decoding="async" width="' + d.w + '" height="' + d.h + '" src="' + esc(asset(x.src)) + '" alt="' + esc(plain(x.alt)) + '">'; };
function rowStrip(t) {
  const l = thumbList(t).slice(0, 4);
  return l.length ? '<span class="tstrip" aria-hidden="false">' + l.map(x => thumbImg(x, "tth")).join("") + "</span>" : "";
}
function topicStrip(t) {
  const l = thumbList(t);
  if (!l.length) return "";
  return '<div class="tstrip-open no-print" role="list" aria-label="Pictures in this topic">' + l.map(x => '<button type="button" role="listitem" class="tth-btn" data-act="pic-open" data-t="' + esc(t.id) + '" data-i="' + x.i + '" aria-label="Enlarge: ' + esc(plain(x.alt)) + '">' + thumbImg(x, "tth2") + "</button>").join("") + "</div>";
}
function pyqThumb(p) {
  const s = solSource(p).solution || {}, t = T[p.topic];
  const fid = arr(s.figures).find(id => FIGS[id] && FIGS[id].fig.kind !== "svg" && FIGS[id].fig.src);
  if (fid) return '<button type="button" class="pyq-th" data-act="fig-open" data-id="' + esc(fid) + '" aria-label="Enlarge figure">' + thumbImg({ src: FIGS[fid].fig.src, alt: FIGS[fid].fig.alt || FIGS[fid].fig.caption || "Figure for this answer" }, "tth3") + "</button>";
  if (t) { const l = thumbList(t)[0]; if (l) return '<button type="button" class="pyq-th" data-act="pic-open" data-t="' + esc(t.id) + '" data-i="' + l.i + '" aria-label="Enlarge picture">' + thumbImg(l, "tth3") + "</button>"; }
  return "";
}
const SEC_APPLIES = t => ({
  A: true, B: true, C: arr(t.figures).length > 0 || arr(t.gallery).length > 0, D: true, J: true, E: arr(t.formulas).length > 0, F: arr(t.examples).length > 0, G: true, H: true, I: true
});
function topicSecs(t) { const a = SEC_APPLIES(t); return SECS.map(s => s[0]).filter(k => a[k]); }
function progAll() { return store.get("prog", {}); }
function secDone(tid, s) { return !!(progAll()[tid] || {})[s]; }
function topicProg(t) {
  const secs = topicSecs(t), pg = progAll()[t.id] || {};
  if (pg.done) return { done: secs.length, total: secs.length, pct: 100 };
  const done = secs.filter(k => pg[k]).length;
  return { done, total: secs.length, pct: secs.length ? Math.round(100 * done / secs.length) : 0 };
}
function unitProg(u) {
  let d = 0, n = 0;
  u.topics.forEach(t => { const p = topicProg(t); d += p.done; n += p.total; });
  return { done: d, total: n, pct: n ? Math.round(100 * d / n) : 0, topicsDone: u.topics.filter(t => topicProg(t).pct === 100).length };
}
function overallProg() {
  let d = 0, n = 0;
  UL.forEach(u => { const p = unitProg(u); d += p.done; n += p.total; });
  return { done: d, total: n, pct: n ? Math.round(100 * d / n) : 0 };
}

function logAct(text, href) {
  if (store.silent) return;
  const a = store.get("act", []);
  if (a[0] && a[0].text === text) return;
  a.unshift({ t: Date.now(), text, href });
  store.set("act", a.slice(0, 40));
}
function timeAgo(ts) {
  const s = Math.max(1, Math.round((Date.now() - ts) / 1000));
  if (s < 60) return "just now";
  if (s < 3600) return Math.round(s / 60) + " min ago";
  if (s < 86400) return Math.round(s / 3600) + " h ago";
  return Math.round(s / 86400) + " d ago";
}
function bmHas(key) { return !!store.get("bm", {})[key]; }
function pyqState(id) { return store.get("pyq", {})[id] || {}; }
function savePyq(id, patch) {
  const all = store.get("pyq", {});
  all[id] = Object.assign({}, all[id] || {}, patch);
  store.set("pyq", all);
}
function pyqStatus(id) {
  const s = pyqState(id);
  return s.done ? "done" : (s.attempted ? "attempted" : "new");
}
function solvedHas(id) { return !!store.get("solved", {})[id]; }

const SEARCH_CACHE = { idx: null };


const CHECK = "✓";
const badge = (t, c) => '<span class="badge ' + (c || "") + '">' + esc(t) + "</span>";
const pbar = (pct, label) => '<div class="pl"><span>' + esc(label || "") + "</span><span>" + pct + '%</span></div><div class="progress" role="progressbar" aria-valuenow="' + pct + '" aria-valuemin="0" aria-valuemax="100" aria-label="' + esc(label || "Progress") + '"><span style="width:' + pct + '%"></span></div>';
const gapNote = o => (o && o.gap) ? '<div class="gap"><b>Source gap</b>' + fmt(o.gap) + "</div>" : "";
const tickHtml = pct => '<span class="tick ' + (pct === 100 ? "done" : pct > 0 ? "part" : "") + '" aria-hidden="true">' + (pct === 100 ? CHECK : "") + "</span>";
const unitName = id => { const u = UBY[id]; return u ? "Unit " + u.no + ": " + u.title : id; };
const topicHref = id => "#/topic/" + encodeURIComponent(id);
const pyqHref = id => "#/pyq/" + encodeURIComponent(id);
const LEVEL_LABEL = { easy: "Easy", medium: "Medium", exam: "Exam level" };

function bmBtn(key) {
  const on = bmHas(key);
  return '<button type="button" class="btn sm no-print" data-act="bm" data-k="' + esc(key) + '" aria-pressed="' + on + '">' + (on ? "Bookmarked" : "Bookmark") + "</button>";
}

function buildingCard(unitId, big) {
  const u = UBY[unitId];
  const name = u ? "Unit " + u.no + " (" + u.title + ")" : unitId;
  return '<div class="card building-card"><h2>' + esc(name) + " is being built</h2><p class=\"muted\">The lessons, worked examples and past questions for this unit are not in the site yet. Everything else works. Check back shortly, and meanwhile use the PYQ archive, revision sheets and resources.</p>" +
    '<div class="btn-row"><a class="btn" href="#/pyq">PYQ archive</a><a class="btn" href="#/resources">Resources</a><a class="btn" href="#/">Dashboard</a></div></div>';
}

function imgTag(src, alt, cls) {
  const d = dimsOf(src);
  return '<img' + (cls ? ' class="' + cls + '"' : "") + ' loading="lazy" decoding="async" width="' + d.w + '" height="' + d.h + '" style="aspect-ratio:' + d.w + " / " + d.h + '"' + (d.guess ? ' data-guess="1"' : "") + ' src="' + esc(asset(src || "")) + '" alt="' + esc(alt) + '">';
}

function figVisual(fig, pic) {
  const inner = fig.kind === "svg"
    ? '<span class="svgbox" role="img" aria-label="' + esc(fig.alt) + '">' + String(fig.svg || "").replace(/<svg/i, '<svg aria-hidden="true" focusable="false"') + "</span>"
    : imgTag(fig.src, fig.alt);
  const open = pic ? 'data-act="pic-open" data-t="' + esc(pic.t) + '" data-i="' + pic.i + '"' : 'data-act="fig-open" data-id="' + esc(fig.id) + '"';
  return '<button type="button" class="fig-zoom ' + (fig.kind === "svg" ? "svgfig" : "") + '" ' + open + ' aria-label="Zoom figure: ' + esc(plain(fig.caption || fig.alt)) + '">' + inner + "</button>";
}

function sourceReveal(src) {
  return src ? '<details class="src"><summary>Show source</summary><p>' + fmt(src) + "</p></details>" : "";
}

function figureCard(fig, pic) {
  return '<figure class="fig" id="fig-' + esc(fig.id) + '" data-pic><div class="fig-vis">' + figVisual(fig, pic) + '</div><figcaption class="fig-side"><h3>' + fmt(fig.caption) + "</h3>" +
    (arr(fig.explain).length ? ol(fig.explain) : "") + gapNote(fig) + sourceReveal(fig.source) + '<p class="hint no-print">Tap the figure to enlarge.</p></figcaption></figure>';
}

function creditOk(c) { return !!(c && c.author && c.license && /^https?:\/\//.test(c.url || "")); }
function creditLine(c) {
  return creditOk(c) ? '<p class="credit"><a href="' + esc(c.url) + '" target="_blank" rel="noopener noreferrer">Photo: ' + esc(c.author) + ", " + esc(c.license) + "</a></p>" : '<p class="credit credit-missing">Credit missing</p>';
}
function moreImages(c) {
  return '<a class="btn sm more-img" href="' + esc(gImages(c.search || c.concept || "")) + '" target="_blank" rel="noopener">More images</a>';
}
function galleryBlock(t, pics) {
  const gs = arr(t.gallery);
  if (!gs.length) return "";
  return '<h3 class="sub pics-sub">Concept pictures</h3>' + gs.map(c => {
    const items = arr(c.items);
    const cards = items.map(it => {
      const i = pics.findIndex(p => p.type === "gal" && p.item === it);
      return '<figure class="gal-card" role="listitem" data-pic data-gal><button type="button" class="gal-zoom" data-act="pic-open" data-t="' + esc(t.id) + '" data-i="' + i + '" aria-label="Zoom picture: ' + esc(plain(it.caption || it.alt)) + '">' + imgTag(it.file, it.alt) + "</button><figcaption><p class=\"gal-cap\">" + fmt(it.caption) + "</p>" + creditLine(it.credit) + "</figcaption></figure>";
    }).join("");
    return '<section class="concept" id="g-' + esc(c.id) + '" aria-labelledby="gh-' + esc(c.id) + '"><div class="concept-h"><h3 id="gh-' + esc(c.id) + '">' + fmt(c.concept) + "</h3>" + moreImages(c) + "</div>" +
      (items.length ? '<div class="gal-strip" role="list" tabindex="0" aria-label="Pictures: ' + esc(plain(c.concept)) + '">' + cards + "</div>" : "") + gapNote(c) + "</section>";
  }).join("");
}

function symTable(f) {
  const rows = arr(f.symbols);
  if (!rows.length) return "";
  return '<div class="tbl-wrap"><table><thead><tr><th>Symbol</th><th>Meaning</th><th>Unit</th></tr></thead><tbody>' +
    rows.map(r => "<tr><td>" + fmt(r.sym) + "</td><td>" + fmt(r.meaning) + "</td><td>" + fmt(r.unit || "") + "</td></tr>").join("") + "</tbody></table></div>";
}

function mistakesBlock(list, title) {
  const a = arr(list);
  return a.length ? '<div class="mist"><h4>' + esc(title || "Common mistakes") + "</h4>" + ul(a) + "</div>" : "";
}

function formulaCard(f) {
  return '<article class="fcard" id="f-' + esc(f.id) + '"><h3>' + fmt(f.name) + '</h3><div class="eq">' + mathBlock(f.latex) + "</div>" + symTable(f) +
    (f.when ? '<p class="when"><b>Use when.</b> ' + fmt(f.when) + "</p>" : "") +
    (f.conditions ? '<p class="when"><b>Conditions.</b> ' + fmt(f.conditions) + "</p>" : "") +
    mistakesBlock(f.mistakes) + gapNote(f) + "</article>";
}

function stepsHtml(steps) {
  const a = arr(steps);
  if (!a.length) return "";
  return '<ol class="steps">' + a.map(s => {
    if (typeof s === "string") return "<li>" + fmt(s) + "</li>";
    return "<li>" + (s.say ? '<span class="say">' + fmt(s.say) + "</span>" : "") + (s.latex ? mathBlock(s.latex) : "") + "</li>";
  }).join("") + "</ol>";
}

function givenHtml(g) {
  const a = arr(g);
  if (!a.length) return "";
  return '<ul class="given" aria-label="Given data">' + a.map(x => typeof x === "string" ? "<li>" + fmt(x) + "</li>" : "<li>" + fmt(x.sym) + " = " + fmt(x.val) + (x.unit ? " " + fmt(x.unit) : "") + "</li>").join("") + "</ul>";
}

function questionBlock(it) {
  return '<div class="prose">' + para(it.question) + "</div>" +
    (arr(it.given).length ? '<span class="lbl">Given</span>' + givenHtml(it.given) : "") +
    (it.find ? '<p class="find"><b>Required.</b> ' + fmt(it.find) + "</p>" : "");
}

function answerText(a) {
  if (a == null) return "";
  if (typeof a === "string") return a;
  return a.text || "";
}

function formulaBox(fs) {
  fs = arr(fs);
  if (!fs.length) return "";
  return '<div class="fbox"><span class="lbl">Formulas first</span>' + fs.map(x => '<div class="eq">' + (x.name ? '<span class="small muted">' + fmt(x.name) + "</span>" : "") + mathBlock(x.latex || x) + (x.where ? '<div class="fwhere"><b>where</b> ' + fmt(x.where) + "</div>" : "") + "</div>").join("") + "</div>";
}
function solveBody(it, t) {
  const f = it.formulaRef && FORM[it.formulaRef] ? FORM[it.formulaRef].f : null;
  let h = "";
  if (f) {
    h += '<span class="lbl">Formula</span><div class="eq">' + mathBlock(f.latex) + "</div>" + symTable(f);
  }
  h += formulaBox(it.formulas);
  if (it.why) h += '<span class="lbl">Why this formula</span><p>' + fmt(it.why) + "</p>";
  if (arr(it.steps).length) h += '<span class="lbl">Substitution and steps</span>' + stepsHtml(it.steps);
  if (it.answer) h += '<div class="answer"><b class="lbl">Answer with units</b>' + fmt(answerText(it.answer)) + "</div>";
  if (it.interpret) h += '<span class="lbl">What the answer means</span><p>' + fmt(it.interpret) + "</p>";
  const mistakes = arr(it.mistakes).length ? it.mistakes : (f ? f.mistakes : []);
  h += mistakesBlock(mistakes, "Common errors in this type");
  h += gapNote(it);
  if (it.source) h += '<p class="src-line">Source: ' + fmt(it.source) + "</p>";
  h += '<div class="solved-row no-print"><button type="button" class="btn sm" data-act="solved" data-id="' + esc(it.id) + '" aria-pressed="' + solvedHas(it.id) + '">' + (solvedHas(it.id) ? "Marked as solved" : "Mark as solved") + "</button></div>";
  return h;
}

function exampleCard(e, t) {
  return '<article class="ex" id="ex-' + esc(e.id) + '"><div class="ex-h">' + badge(LEVEL_LABEL[e.level] || e.level, "level-" + e.level) +
    '<span class="muted small">' + esc(e.id) + "</span></div>" + questionBlock(e) +
    '<details class="solve" open><summary>Solution</summary><div class="solbody">' + solveBody(e, t) + "</div></details></article>";
}

function shortCard(q) {
  return '<details class="qa"><summary><span class="badge marks">' + esc(q.marks) + " mark" + (q.marks === 1 ? "" : "s") + "</span><span>" + fmt(q.q) + '</span></summary><div class="ans">' + fmt(q.a) + "</div></details>";
}

function mcqCard(q) {
  return '<div class="mcq" data-mcq="' + esc(q.id) + '"><p class="q"><span class="badge marks">' + esc(q.marks || 1) + " mark</span> " + fmt(q.q) + '</p><ul class="opts">' +
    arr(q.options).map((o, i) => '<li><button type="button" class="opt" data-act="mcq" data-q="' + esc(q.id) + '" data-i="' + i + '"><span class="k">' + "ABCD"[i] + "</span><span>" + fmt(o) + "</span></button></li>").join("") +
    '</ul><div class="fb" aria-live="polite"></div></div>';
}

function numericalCard(n, t) {
  return '<article class="ex"><div class="ex-h">' + badge(LEVEL_LABEL[n.level] || n.level || "Practice", "level-" + (n.level || "medium")) + badge((n.marks || "?") + " marks", "marks") + "</div>" + questionBlock(n) +
    '<details class="solve"' + (ansOpen() ? " open" : "") + '><summary>Solution</summary><div class="solbody">' + solveBody(n, t) + "</div></details></article>";
}

function ytId(id) { return /^[\w-]{6,15}$/.test(String(id)) ? id : null; }
function ytBlock(v) {
  const id = ytId(v.id);
  if (!id) return "";
  return '<details class="yt" data-yt="' + esc(id) + '"><summary>Video: ' + fmt(v.label || id) + '</summary><div class="yt-body"></div></details>';
}
function pdfButton(key, page, label) {
  const r = RES.pdfs[key];
  if (!r) return '<span class="badge">' + esc(label || key) + " (unknown PDF key)</span>";
  return '<button type="button" class="btn sm" data-act="pdf" data-key="' + esc(key) + '" data-page="' + esc(page || "") + '">' + esc(label || r.label) + (page ? " (" + esc(page) + ")" : "") + "</button>";
}
function resourceBlock(t) {
  const r = t.resources || {};
  const pdfs = arr(r.pdf), yts = arr(r.yt);
  if (!pdfs.length && !yts.length) return "";
  return '<div class="sect"><h2>Study resources for this topic</h2>' +
    (pdfs.length ? '<div class="btn-row">' + pdfs.map(p => pdfButton(p.key, p.page, p.label)).join("") + "</div>" : "") +
    yts.map(ytBlock).join("") + "</div>";
}

function pyqStatusLabel(s) { return s === "done" ? "Done" : s === "attempted" ? "Attempted" : "New"; }
function repeatBadge(p) {
  const c = repeatClass(p), root = rootOf(p);
  if (c === "exact") return '<a class="badge repeat" href="' + pyqHref(root) + '">REPEAT: same question</a>';
  if (c === "concept") return '<a class="badge repeat" href="' + pyqHref(root) + '">REPEAT: same method</a>';
  if (c === "extension") return '<a class="badge repeat" href="' + pyqHref(root) + '">REPEAT: extended</a>';
  if (c === "first") return badge("FIRST ASKED, repeated " + KIDS[p.id].length + "x", "first");
  return "";
}
function figButton(id) {
  const f = FIGS[id];
  if (!f) return '<span class="badge" title="Figure not in the site yet">Figure ' + esc(id) + " not available yet</span>";
  const cap = plain(f.fig.caption || f.fig.alt || id);
  return '<button type="button" class="btn sm" data-act="fig-open" data-id="' + esc(id) + '">Open figure: ' + esc(cap.length > 60 ? cap.slice(0, 57) + "..." : cap) + "</button>";
}

function partSteps(steps) {
  const a = arr(steps);
  if (!a.some(x => x && x.part)) return stepsHtml(a);
  let h = "", cur = null, buf = [];
  const flush = () => { if (buf.length) h += (cur ? '<div class="partlbl">' + esc(cur) + "</div>" : "") + stepsHtml(buf); buf = []; };
  a.forEach(x => { const pt = (x && x.part) || null; if (pt !== cur) { flush(); cur = pt; } buf.push(x); });
  flush();
  return h;
}
function qfigHtml(p) { return p && p.fig ? '<figure class="qfig"><img loading="lazy" width="' + (p.figW || 600) + '" height="' + (p.figH || 300) + '" src="' + esc(p.fig) + '" alt="Figure from the paper"><figcaption>Figure from the paper</figcaption></figure>' : ""; }
function pyqSolution(p) {
  const s = solSource(p).solution || {};
  const num = p.kind === "numerical" || p.kind === "mixed" || arr(s.given).length;
  let u = "", ans = "";
  if (s.asks) u += '<div class="askbox"><span class="lbl">What the question asks</span><p>' + fmt(s.asks) + "</p></div>";
  if (arr(s.terms).length) u += '<span class="lbl">Terms in the question</span><dl class="terms2">' + s.terms.map(x => "<dt>" + fmt(x.t) + "</dt><dd>" + fmt(x.d) + "</dd>").join("") + "</dl>";
  u += askBox(p.id);
  u += formulaBox(s.formulas);
  const figs = arr(s.figures).filter(id => FIGS[id]);
  if (figs.length) u += '<span class="lbl">Pictures</span><div class="solfigs">' + figs.map(id => '<figure class="sf">' + figVisual(FIGS[id].fig) + '<figcaption>' + fmt(FIGS[id].fig.caption || "") + "</figcaption></figure>").join("") + "</div>";
  else { const th = pyqThumb(p); if (th) u += '<span class="lbl">Picture</span><div class="solfigs">' + th + "</div>"; }
  if (arr(s.pics).length) u += '<span class="lbl">Real pictures</span><div class="solfigs">' + s.pics.map(x => '<figure class="sf"><a href="' + esc(x.src) + '" target="_blank" rel="noopener" class="fig-zoom"><img src="' + esc(x.src) + '" alt="' + esc(plain(x.caption || "")) + '" loading="lazy" width="400" height="300"></a><figcaption>' + fmt(x.caption || "") + (x.credit ? '<br><span class="cred">' + esc(x.credit) + "</span>" : "") + "</figcaption></figure>").join("") + "</div>";
  if (arr(s.videos).length) u += '<span class="lbl">Watch (short)</span>' + s.videos.map(v => ytBlock(v)).join("");
  if (arr(s.explain).length) u += '<details class="xbox"><summary><span class="lbl">Background (how the part works)</span></summary>' + ul(s.explain) + "</details>";
  if (s.why) u += '<p class="why"><b>Why this method.</b> ' + fmt(s.why) + "</p>";
  if (arr(s.assumptions).length) u += '<div class="tip"><h4>Assumptions</h4>' + ul(s.assumptions) + "</div>";
  if (p.repeat && p.repeat.note && p.repeat.type !== "none") u += '<p class="small"><b>Repeat note.</b> ' + fmt(p.repeat.note) + "</p>";
  u += gapNote(s) + gapNote(p);
  ans += '<div class="examhead">Exam answer</div>';
  if (window.SIRPAGES) { const seenSir = {}; [p].concat(typeof OCC !== "undefined" ? arr(OCC[p.id]) : []).forEach(q => { const sp = window.SIRPAGES[q.id]; if (!sp || (q !== p && sp.near) || seenSir[sp.pages.join(",")]) return; seenSir[sp.pages.join(",")] = 1; ans += '<details class="sirsol" open><summary><b>' + esc(sp.label) + '</b></summary>' + sp.pages.map(x => '<a href="' + esc(x) + '" target="_blank" rel="noopener"><img loading="lazy" style="max-width:100%;border:1px solid #ccc;margin:6px 0" src="' + esc(x) + '"></a>').join("") + "</details>"; }); }   // local-only: sir's own handwritten or slide solution for this question and its folded twins
  if (s.short) ans += '<div class="shortans"><b class="lbl">Write this (' + esc(marksText(p)) + ')</b><div>' + fmt(s.short).replace(/\n/g, "<br>") + '</div></div><details class="fullans"><summary>Full explanation</summary><div>';
  if (arr(s.given).length) ans += '<div class="gf"><span class="lbl">Given</span><ul class="given">' + s.given.map(g => "<li>" + fmt(g) + "</li>").join("") + "</ul></div>";
  if (arr(s.find).length) ans += '<div class="gf"><span class="lbl">To find</span><ul class="given">' + s.find.map(g => "<li>" + fmt(g) + "</li>").join("") + "</ul></div>";
  if (arr(s.steps).length) ans += '<span class="lbl">' + (num ? "Solution" : p.kind === "sketch" ? "Draw and write" : "Write") + "</span>" + partSteps(s.steps);
  if (s.answer) ans += '<div class="answer"><b class="lbl">' + (num ? "Answer" : "In one line") + "</b>" + fmt(answerText(s.answer)) + "</div>";
  if (s.examTip) ans += '<p class="etip"><b>Exam tip.</b> ' + fmt(s.examTip) + "</p>";
  if (s.short) ans += "</div></details>";
  const shown = [p];
  arr(BYTOPIC() ? OCC[p.id] : []).slice().sort((a, b) => (Number(b.marks) || 0) - (Number(a.marks) || 0) || YEAR_RANK(a.year) - YEAR_RANK(b.year)).forEach(m => {
    const ms = m.solution || {};
    const twin = shown.find(x => anchorOf(x) === anchorOf(m) && (repeatClass(x) === "exact" || repeatClass(m) === "exact"));
    if (twin) { ans += '<p class="memsame" id="mem-' + esc(m.id) + '"><b>' + esc(pyqName(m)) + " (" + esc(marksText(m)) + "):</b> word-for-word the same as " + esc(pyqName(twin)) + ", same answer.</p>"; return; }
    shown.push(m);
    ans += '<details class="memsol" id="mem-' + esc(m.id) + '" open><summary>' + esc(pyqName(m)) + " (" + esc(marksText(m)) + ")</summary><p class=\"mq\">" + esc(m.text) + "</p>" +
      (ms.asks ? '<p class="small"><b>Asks:</b> ' + fmt(ms.asks) + "</p>" : "") +
      (arr(ms.given).length ? '<div class="gf"><span class="lbl">Given</span><ul class="given">' + ms.given.map(g => "<li>" + fmt(g) + "</li>").join("") + "</ul></div>" : "") +
      (arr(ms.find).length ? '<div class="gf"><span class="lbl">To find</span><ul class="given">' + ms.find.map(g => "<li>" + fmt(g) + "</li>").join("") + "</ul></div>" : "") +
      partSteps(ms.steps) + (ms.answer ? '<div class="answer"><b class="lbl">Answer</b>' + fmt(answerText(ms.answer)) + "</div>" : "") + "</details>";
  });
  const kin = PYQS.some(isAsmt) ? PYQS.filter(x => x !== p && parentOf(x) === p) : [];
  const tierOf = x => (x.repeat && x.repeat.tier) || (repeatClass(x) === "exact" ? "identical" : "different");
  const idn = kin.filter(x => tierOf(x) === "identical"), sim = kin.filter(x => tierOf(x) === "similar"), dif = kin.filter(x => tierOf(x) === "different");
  const full = k => '<details class="exfold"><summary><b>' + esc(pyqName(k)) + "</b> " + esc(marksText(k)) + '<span class="exq">' + esc(String(k.text).slice(0, 120)) + (String(k.text).length > 120 ? "..." : "") + "</span></summary>" + '<div class="osbox osq"><b>Question (' + esc(pyqName(k)) + "):</b> " + esc(k.text) + "</div>" + pyqSolution(k) + "</details>";
  const same = kin.length ? '<div class="samepat"><h4>Same topic in other papers (' + kin.length + ')</h4>' +
    (idn.length ? '<p class="tier"><b>Identical, write the same answer:</b> ' + idn.map(k => esc(pyqName(k))).join(", ") + "</p>" : "") +
    (sim.length ? '<p class="tier"><b>Nearly the same (short):</b></p>' + sim.map(k => '<div class="simrow"><b>' + esc(pyqName(k)) + "</b>: " + esc(String(k.text).slice(0, 140)) + '<div class="qka">' + fmt(answerText((k.solution || {}).answer) || "") + "</div>" + full(k) + "</div>").join("") : "") +
    (dif.length ? '<p class="tier"><b>Same topic, different working (solved in full):</b></p>' + dif.map(full).join("") : "") + "</div>" : "";
  return qfigHtml(p) + '<div class="solgrid"><div class="sg-u">' + u + '</div><div class="sg-a">' + ans + "</div></div>" + same;
}

function pyqCard(p, o) {
  o = o || {};
  const st = pyqStatus(p.id), c = repeatClass(p), u = pyqUnit(p), t = T[p.topic], saved = pyqState(p.id);
  const root = rootOf(p), rp = root && P[root];
  const meta = [];
  meta.push(unitName(u));
  if (t) meta.push('Topic: <a href="' + topicHref(t.id) + '">' + fmt(t.title) + "</a>");
  meta.push(esc(p.exam || ""));
  let rep = "";
  const oc = BYTOPIC() ? (OCC[p.id] || []).slice().sort(yearAsc) : [];
  const sameTopic = BYTOPIC() ? [] : PYQS.filter(x => x !== p && !parentOf(x) && !parentOf(p) && ((x.repeat && x.repeat.of === p.id) || (p.repeat && p.repeat.of === x.id)));
  const mst = null;
  const inside = [];
  const kidsP = BYTOPIC() ? [] : childrenOf(p);
  if (kidsP.length) rep += '<div class="repbox"><b>Repeat &rarr;</b> ' + [p].concat(kidsP).sort((a, b) => YEAR_RANK(a.year) - YEAR_RANK(b.year)).map(x => '<button type="button" class="chip' + (x === p ? " on" : "") + '" data-act="pq-open" data-id="' + esc(x.id) + '">' + esc(pyqName(x)) + " &middot; " + esc(String(x.marks == null ? "?" : x.marks)) + "m</button>").join("") + '<span class="small"> One card answers all of these. Ticking it ticks them.</span></div>';
  const xg = [];
  if (xg.length > 1) rep += '<div class="repmark inpane"><b>Asked ' + xg.length + 'x</b><span class="chips">' + xg.map(x => '<span class="chip' + (x === p ? " on" : "") + '">' + esc(pyqName(x)) + "</span>").join("") + '</span><span class="small"> Same question every time: one answer, one tick.</span></div>';
  if (mst) rep += '<div class="inbanner">&#10548; Also covered inside <b>' + esc(pyqName(mst)) + " (" + esc(marksText(mst)) + ')</b>. Its tick also ticks this one. <button type="button" class="btn sm" data-act="pq-open" data-master="1" data-id="' + esc(p.id) + '">Open the ' + esc(marksText(mst)) + " answer</button></div>";
  if (inside.length) rep += '<div class="inbanner big">This answer also covers: ' + inside.map(x => "<b>" + esc(pyqName(x)) + "</b> (" + esc(marksText(x)) + ")").join(", ") + ". Ticking this ticks them.</div>";
  if (sameTopic.length) rep += '<p class="small kinline"><b>&asymp; Same method, different numbers:</b> ' + sameTopic.map(x => '<a href="javascript:void(0)" data-act="pq-open" data-id="' + esc(x.id) + '">' + esc(pyqName(x)) + " (" + esc(marksText(x)) + ")" + (twinOf(x) === p || twinOf(p) === x ? " = same" : "") + "</a>").join(", ") + "</p>";
  if (oc.length) {
    rep = '<p class="small"><b>Same topic, also in this card:</b> ' + oc.map(x => '<a href="javascript:void(0)" data-act="mem-jump" data-id="' + esc(x.id) + '">' + esc(pyqName(x)) + " (" + esc(marksText(x)) + ")</a>").join(", ") + "</p>";
  } else if (BYTOPIC() && (c === "exact" || c === "concept" || c === "extension") && root) {
    rep = '<p class="small"><b>Asked before.</b> First solution: <a href="' + pyqHref(root) + '">' + esc(rp ? pyqName(rp) : root) + "</a>" + (p.repeat.note ? " (" + fmt(p.repeat.note) + ")" : "") + (p.repeat.of && p.repeat.of !== root && P[p.repeat.of] ? ". Most recent earlier version: <a href=\"" + pyqHref(p.repeat.of) + "\">" + esc(pyqName(P[p.repeat.of])) + "</a>" : "") + "</p>";
  } else if (c === "first") {
    const ek = KIDS[p.id].filter(k => P[k] && repeatClass(P[k]) === "extension");
    if (ek.length) rep = '<p class="small"><b>Extended later.</b> ' + ek.map(k => '<a href="' + pyqHref(k) + '">' + esc(pyqName(P[k])) + "</a>").join(", ") + "</p>";
  }
  const sim = [];
  if (sim.length) rep += '<p class="small similar"><b>Similar question' + (sim.length > 1 ? "s" : "") + ':</b> ' + sim.map(x => '<a href="' + pyqHref(x.id) + '">' + esc(pyqName(x)) + "</a>").join(", ") + "</p>";
  const inner = '<div class="pyq-h"><div class="badges">' + badge(p.year, "") + badge(p.label, "") + badge(marksText(p), "marks") + badge(p.kind || "question", "") + repeatBadge(p) +
    '<span class="badge st-' + st + '" data-st="' + esc(p.id) + '">' + pyqStatusLabel(st) + '</span></div><div class="pyq-r">' + repMark(p) + bmBtn("p:" + p.id) + "</div></div>" +
    '<div class="pyq-q">' + pyqThumb(p) + '<p class="text">' + esc(p.text).replace(/\n/g, "<br>") + "</p>" + "</div>" +
    (p.source === "condensed" ? '<div class="cond"><b>Condensed wording.</b> This question was recorded from a summary, not the printed paper. Data or sub-parts may be abridged, so confirm against the paper if you can.</div>' : "") +
    (p.marksNote ? '<p class="small muted">Marks note: ' + fmt(p.marksNote) + "</p>" : "") +
    '<div class="meta">' + meta.map(m => "<span>" + m + "</span>").join("") + "</div>" + rep +
    '<details class="solve" data-lz="pyq:' + esc(p.id) + '"' + (ansOpen() ? " open" : "") + '><summary>Solution</summary><div class="solbody"></div></details>';
  if (o.card) {
    const dn = !!pyqState(p.id).done, cnt = (OCC[p.id] || []).length + 1;
    return '<details class="pyq qc' + (dn ? " is-done" : "") + '" id="pyq-' + esc(o.pfx || "") + esc(p.id) + '" data-pyq="' + esc(p.id) + '"><summary>' +
      '<button type="button" class="qtick" data-act="pyq-done" data-id="' + esc(p.id) + '" aria-pressed="' + dn + '" aria-label="Mark done" title="Mark done">' + (dn ? "&#10003;" : "") + "</button>" +
      '<span class="qmain"><span class="qmeta">' + badge(shortYear(p.year) + " " + p.label, "") + badge(marksText(p), "marks") + badge(p.kind || "question", "") + (cnt > 1 ? badge("Asked " + cnt + "x", "first") : "") + "</span>" +
      '<span class="qtext">' + esc(p.text) + "</span></span></summary>" + '<div class="pyq-in">' + inner + "</div></details>";
  }
  if (o.mini) {
    return '<details class="pyq mini" data-pyq="' + esc(p.id) + '"' + (o.miniOpen ? " open" : "") + '><summary><span class="badge marks">' + esc(marksText(p)) + "</span>" + badge(p.year + " " + p.label, "") + repeatBadge(p) + '<span class="small">' + esc(p.text.length > 90 ? p.text.slice(0, 87) + "..." : p.text) + '</span></summary><div class="pyq-in">' + inner + "</div></details>";
  }
  return '<article class="pyq" id="pyq-' + esc(o.pfx || "") + esc(p.id) + '" data-pyq="' + esc(p.id) + '">' + inner + "</article>";
}

const LAZY = {
  pyq: id => P[id] ? pyqSolution(P[id]) : "",
  num: id => { const n = NUM.find(x => x.item.id === id); return n ? solveBody(n.item, n.topic) : ""; }
};
function hydrate(root, force) {
  const list = $$("details[data-lz]", root || document);
  if (root && root.matches && root.matches("details[data-lz]")) list.unshift(root);
  list.forEach(d => {
    const b = $(".solbody", d);
    if (!b || b.dataset.done) return;
    if (!force && !d.open) return;
    const [k, id] = d.dataset.lz.split(":");
    b.innerHTML = LAZY[k] ? LAZY[k](id) : "";
    b.dataset.done = "1";
  });
}

const MCQ = {};
TOPICS.forEach(t => arr(t.recall && t.recall.mcq).forEach(q => { MCQ[q.id] = { q, topic: t }; }));

function topicNeighbors(id) {
  const i = TOPICS.findIndex(t => t.id === id);
  return { prev: i > 0 ? TOPICS[i - 1] : null, next: i >= 0 && i < TOPICS.length - 1 ? TOPICS[i + 1] : null };
}
function topicPyqs(t) { return PYQS.filter(p => p.topic === t.id); }

function topicView(q) {
  const v = q && q.v;
  if (v === "full" || v === "quick") return v;
  return store.get("view", "quick") === "full" ? "full" : "quick";
}

function solToggle(scope, open, what) {
  return '<button type="button" class="btn sm no-print sol-all" data-act="sol-all" data-scope="' + esc(scope) + '" data-what="' + esc(what) + '" data-open="' + (open ? 1 : 0) + '">' + (open ? "Hide all " : "Show all ") + esc(what) + "</button>";
}

function sectionShell(tid, letter, title, body, extra) {
  return '<section class="tsec" id="sec-' + esc(tid) + "-" + letter + '" data-sec="' + letter + '"><div class="sec-h"><h2>' + esc(title) + "</h2>" + (extra || "") + "</div>" + body + '<i class="sec-end" data-end="' + letter + '" aria-hidden="true"></i></section>';
}

function secIntro(t) {
  const i = t.intro || {};
  return '<div class="intro-grid prose"><div><h3>What it is</h3>' + para(i.what) + "</div><div><h3>Why it matters</h3>" + para(i.why) + "</div><div><h3>Where you meet it</h3>" + para(i.where) + "</div></div>" +
    (arr(i.learn).length ? '<div class="learn prose"><h3>After this lesson you can</h3>' + ul(i.learn) + "</div>" : "") + gapNote(i);
}
function secBeginner(t) {
  return arr(t.beginner).map(b => '<div class="block prose"><h3>' + fmt(b.h) + "</h3>" + para(b.body) +
    (b.analogy ? '<p class="analogy"><b>Everyday picture</b>' + fmt(b.analogy) + "</p>" : "") +
    (arr(b.terms).length ? '<dl class="terms">' + b.terms.map(x => "<dt>" + fmt(x.t) + "</dt><dd>" + fmt(x.d) + "</dd>").join("") + "</dl>" : "") + gapNote(b) + "</div>").join("") + gapNote({ gap: t.beginnerGap });
}
function secVisual(t) {
  const pics = topicPictures(t), figs = pics.filter(p => p.type === "fig"), hasGal = arr(t.gallery).length > 0;
  return (figs.length && hasGal ? '<h3 class="sub pics-sub">Drawings and diagrams</h3>' : "") + (figs.length ? '<div class="figgrid">' + figs.map(p => figureCard(p.fig, { t: t.id, i: pics.indexOf(p) })).join("") + "</div>" : "") + galleryBlock(t, pics);
}
function secAcademic(t) {
  const a = t.academic || {};
  let h = "";
  if (arr(a.construction).length) h += '<h3 class="sub">Construction</h3><div class="prose">' + para(a.construction) + "</div>";
  if (arr(a.working).length) h += '<h3 class="sub">Working, step by step</h3><div class="prose">' + ol(a.working) + "</div>";
  if (arr(a.types).length) h += '<h3 class="sub">Types</h3><div class="tbl-wrap"><table><thead><tr><th>Type</th><th>What it is</th></tr></thead><tbody>' + a.types.map(x => "<tr><td><b>" + fmt(x.name) + "</b></td><td>" + fmt(x.desc) + "</td></tr>").join("") + "</tbody></table></div>";
  if (arr(a.functions).length) h += '<h3 class="sub">Functions</h3><div class="prose">' + ul(a.functions) + "</div>";
  if (arr(a.advantages).length || arr(a.disadvantages).length) {
    h += '<h3 class="sub">Advantages and disadvantages</h3><div class="compare"><div class="pro"><h3>Advantages</h3>' + ul(a.advantages) + '</div><div class="con"><h3>Disadvantages</h3>' + ul(a.disadvantages) + "</div></div>";
  }
  if (arr(a.applications).length) h += '<h3 class="sub">Applications</h3><div class="prose">' + ul(a.applications) + "</div>";
  if (arr(a.terms).length) h += '<h3 class="sub">Keywords to use in the answer</h3><ul class="chips">' + a.terms.map(k => "<li>" + fmt(k) + "</li>").join("") + "</ul>";
  return h + gapNote(a);
}
function secDefinitions(t) {
  const d = t.definitions || {};
  const D = [["dense", "Exam-ready (dense)"], ["book", "From the book"], ["simple", "In plain words"], ["real", "In real life"]];
  return '<div class="defs">' + D.map(([k, l]) => d[k] ? '<div class="def ' + k + '"><h4>' + l + "</h4><p>" + fmt(d[k]) + "</p></div>" : '<div class="def ' + k + '"><h4>' + l + '</h4><div class="gap"><b>Source gap</b>Not written yet.</div></div>').join("") + "</div>";
}
function secFormulas(t) {
  const f = arr(t.formulas);
  if (!f.length) return '<p class="muted">This topic has no formula to memorise. It is a descriptive topic.</p>';
  return '<div class="fgrid">' + f.map(formulaCard).join("") + "</div>";
}
function secExamples(t) {
  const e = arr(t.examples);
  if (!e.length) {
    const ps = topicPyqs(t).filter(p => !parentOf(p) && !isAsmt(p)).sort((x, y) => examRankC(x) - examRankC(y) || mk7(y) - mk7(x) || YEAR_RANK(x.year) - YEAR_RANK(y.year));
    if (!ps.length) return '<p class="muted">This topic has no calculation.</p>';
    return '<p class="muted small">Solved past questions for this topic. Tap one to open its solution.</p>' + ps.map(p => {
      const s = p.solution || {}, kids = childrenOf(p);
      return '<details class="exfold"><summary><b>' + esc(pyqName(p)) + "</b>" + (kids.length ? ' <span class="repchip">Repeat &times;' + (kids.length + 1) + "</span>" : "") + '<span class="exq">' + esc(String(p.text).slice(0, 110)) + (String(p.text).length > 110 ? "..." : "") + "</span></summary>" +
        '<p class="qkq">' + esc(p.text) + "</p>" +
        (arr(s.given).length ? '<div class="qkg"><b>Given:</b> ' + s.given.map(fmt).join(" &middot; ") + "</div>" : "") +
        (arr(s.find).length ? '<div class="qkg"><b>To find:</b> ' + s.find.map(fmt).join(" &middot; ") + "</div>" : "") +
        (arr(s.formulas).length ? '<div class="qkf">' + s.formulas.map(x => mathBlock(x.latex || x)).join("") + "</div>" : "") +
        (arr(s.steps).length ? '<div class="qks">' + partSteps(s.steps) + "</div>" : "") +
        '<div class="qka"><b>Answer: </b>' + fmt(answerText(s.answer) || "") + "</div>" +
        '<p class="small"><a href="#/pyq/' + esc(p.id) + '">Open full answer card</a></p></details>';
    }).join("");
  }
  const easy = e.filter(x => x.level !== "exam"), exam = e.filter(x => x.level === "exam");
  return (easy.length ? "<h3 class=\"sub\">Start here: easy</h3><div class=\"exgrid\">" + easy.map(x => exampleCard(x, t)).join("") + "</div>" : "") +
    (exam.length ? "<h3 class=\"sub\">Then: exam level</h3><div class=\"exgrid\">" + exam.map(x => exampleCard(x, t)).join("") + "</div>" : "");
}
function secExam(t, full) {
  const x = t.exam || {};
  const card = (k, label, marks) => {
    const e = x[k];
    if (!e) return "";
    return '<div class="exam-card ' + k + '"><h3>' + badge(marks, "marks") + " " + label + "</h3><p>" + fmt(e.format) + "</p>" +
      (e.drawing ? '<p class="small"><b>Diagram.</b> ' + fmt(e.drawing) + "</p>" : "") +
      (arr(e.keywords).length ? '<ul class="chips">' + e.keywords.map(k2 => "<li>" + fmt(k2) + "</li>").join("") + "</ul>" : "") +
      (arr(e.structure).length ? '<p class="small"><b>Structure of the answer</b></p>' + ol(e.structure, "struct") : "") + "</div>";
  };
  let h = '<div class="exam-grid">' + card("two", "2-mark answer", "2 marks") + card("three", "3-mark answer", "3 marks") + card("seven", "7-mark answer", "7 marks") + "</div>";
  h += mistakesBlock(x.mistakes, "Mistakes that lose marks") + gapNote(x);
  if (!full) return h;
  const ps = topicPyqs(t);
  h += '<div class="sub-h"><h3 class="sub">Previous year questions on this topic</h3>' + (ps.length ? solToggle("#pyqs-" + t.id, false, "solutions") : "") + "</div>";
  h += ps.length ? '<p class="muted small">' + ps.length + " question" + (ps.length === 1 ? "" : "s") + ' matched to this topic.</p><div id="pyqs-' + esc(t.id) + '">' + ps.filter(p => !parentOf(p)).sort((x, y) => examRankC(x) - examRankC(y) || mk7(y) - mk7(x) || YEAR_RANK(x.year) - YEAR_RANK(y.year)).map(p => { const kids = childrenOf(p); return '<details class="exfold"><summary><b>' + esc(pyqName(p)) + "</b>" + (isAsmt(p) ? ' <span class="muted small">assignment</span>' : "") + (kids.length ? ' <span class="repchip">Repeat &times;' + (kids.length + 1) + "</span>" : "") + '<span class="exq">' + esc(String(p.text).slice(0, 110)) + (String(p.text).length > 110 ? "..." : "") + "</span></summary>" + pyqCard(p, { mini: true, miniOpen: true }) + "</details>"; }).join("") + "</div>" : '<p class="muted">No past question is matched to this topic yet.</p>';
  return h;
}
function secRecall(t) {
  const r = t.recall || {};
  let h = '<h3 class="sub">Quick questions: answer in your head, then reveal</h3>' + (arr(r.short).map(shortCard).join("") || '<p class="muted">None yet.</p>');
  const mq = arr(r.mcq);
  h += '<h3 class="sub">Multiple choice: pick one, then read why</h3>' + (mq.length ? mq.map(mcqCard).join("") + '<p class="score-line" data-mcqscore="' + esc(t.id) + '" data-n="' + mq.length + '">Score: 0 of ' + mq.length + " answered correctly.</p>" : '<p class="muted">None yet.</p>');
  const nu = arr(r.numerical);
  if (nu.length) h += '<h3 class="sub">Numerical practice</h3>' + nu.map(n => numericalCard(n, t)).join("");
  return h + gapNote(r);
}
function secSummary(t) {
  const s = t.summary || {};
  let h = '<h3 class="sub">Five things to remember</h3><div class="prose">' + ol(s.takeaways) + "</div>";
  if (arr(s.formulas).length) {
    h += '<h3 class="sub">Formulas</h3><div class="grid g2">' + s.formulas.map(id => {
      const x = FORM[id];
      return x ? '<div class="fcard"><h3>' + fmt(x.f.name) + '</h3><div class="eq">' + mathBlock(x.f.latex) + "</div></div>" : '<div class="gap"><b>Source gap</b>Formula ' + esc(id) + " not found.</div>";
    }).join("") + "</div>";
  }
  if (arr(s.mustDraw).length) h += '<h3 class="sub">Diagrams you must be able to draw</h3><div class="btn-row">' + s.mustDraw.map(figButton).join("") + "</div>";
  if (s.oneMinute) h += '<div class="tip prose"><h4>One-minute revision</h4>' + para(s.oneMinute) + "</div>";
  return h + gapNote(s);
}

function topicDoneBtn(t) {
  const on = topicProg(t).pct === 100;
  return '<button type="button" class="btn primary no-print" data-act="topic-done" data-t="' + esc(t.id) + '" aria-pressed="' + on + '">' + (on ? CHECK + " Topic complete (tap to undo)" : "Mark topic complete") + "</button>";
}

function tview(tid) { return (store.get("tview", {}) || {})[tid] === "quick" ? "quick" : "full"; }
function topicKeys(t) { const A = SEC_APPLIES(t), full = tview(t.id) === "full"; return SECS.filter(s => A[s[0]] && (full || QUICK_SECS.indexOf(s[0]) >= 0)).map(s => s[0]); }

function topicInner(t) {
  const tp = topicProg(t), view = tview(t.id), full = view === "full";
  const A = SEC_APPLIES(t);
  const body = { C: () => secVisual(t), A: () => secIntro(t), B: () => secBeginner(t), D: () => secAcademic(t), J: () => secDefinitions(t), E: () => secFormulas(t), F: () => secExamples(t), G: () => secExam(t, full), H: () => secRecall(t), I: () => secSummary(t) + resourceBlock(t) };
  const extra = { F: solToggle("#sec-" + t.id + "-F", true, "solutions"), H: solToggle("#sec-" + t.id + "-H", false, "answers") };
  const shown = SECS.filter(s => A[s[0]] && (full || QUICK_SECS.indexOf(s[0]) >= 0));
  const seg = '<div class="seg" role="group" aria-label="Lesson view"><button type="button" data-act="view" data-t="' + esc(t.id) + '" data-v="quick" aria-pressed="' + !full + '">Quick</button><button type="button" data-act="view" data-t="' + esc(t.id) + '" data-v="full" aria-pressed="' + full + '">Full</button></div>';
  const pills = JUMPS.filter(j => A[j[0]]).map(j => '<button type="button" data-act="jump" data-t="' + esc(t.id) + '" data-s="' + j[0] + '">' + j[1] + "</button>").join("");
  return '<div class="lesson" data-view="' + view + '"><div class="tmeta"><div class="badges">' + bmBtn("t:" + t.id) + '</div><div class="topic-prog" data-topic-prog="' + esc(t.id) + '">' + pbar(tp.pct, tp.done + " of " + tp.total + " sections read") + "</div></div>" + gapNote(t) +
    '<div class="jump no-print">' + seg + '<div class="pills" role="group" aria-label="Jump to a section">' + pills + "</div></div>" +
    shown.map(s => sectionShell(t.id, s[0], s[1], body[s[0]](), extra[s[0]])).join("") +
    '<div class="end-card"><div class="btn-row">' + topicDoneBtn(t) + "</div>" +
    (full ? "" : '<p class="muted small">Quick view: pictures, definitions, formulas, solved examples, answer formats and summary. <button type="button" class="linkish" data-act="view" data-t="' + esc(t.id) + '" data-v="full">Switch to Full view</button> for the introduction, beginner and academic explanations, the quiz and related past questions.</p>') + "</div>" +
    (arr(t.sources).length ? '<p class="small muted" style="margin-top:.8rem">Sources used: ' + t.sources.map(esc).join("; ") + "</p>" : "") + "</div>";
}

const OPEN_KEY = "uopen";
const openSet = () => store.get(OPEN_KEY, {}) || {};
function setOpen(k, on) { const o = openSet(); if (on) o[k] = 1; else delete o[k]; store.set(OPEN_KEY, o); }

function mk7(p) { return p.marks != null ? Number(p.marks) : (/\((d|e)\)/i.test(String(p.label)) ? 7 : 0); }
function topicWeight(t) { return topicPyqs(t).reduce((a, p) => a + mk7(p), 0); }
let WMAX = 0;
function weightBadge(w) {
  if (!WMAX) UL.forEach(u => arr(u.topics).forEach(t => { WMAX = Math.max(WMAX, topicWeight(t)); }));
  const cols = ["#8b5cf6", "#6366f1", "#3b82f6", "#22c55e", "#eab308", "#f97316", "#ef4444"];
  const i = w <= 0 ? 0 : Math.min(6, Math.max(0, Math.round((w / (WMAX || 1)) * 6)));
  return '<span class="wbadge" style="background:' + cols[i] + '">' + (w ? w + " marks" : "not asked") + "</span>";
}
function rowHtml(t, open) {
  const tp = topicProg(t), pn = topicPyqs(t).length;
  return '<details class="urow" id="row-' + esc(t.id) + '" data-t="' + esc(t.id) + '"' + (open ? " open" : "") + '><summary><span class="tt"><strong>' + fmt(t.title) + '</strong></span><span class="rmeta">' + badge(pn + " past Q", "") + weightBadge(topicWeight(t)) + '</span>' + rowStrip(t) + '</summary><div class="ubody" data-topic-body data-t="' + esc(t.id) + '"></div></details>';
}
function fillRow(d) {
  const b = $(".ubody", d), t = T[d.dataset.t];
  if (!b || !t || b.dataset.done) return;
  b.innerHTML = topicStrip(t) + topicInner(t);
  b.dataset.done = "1";
  hydrate(b);
  watchSections(t, topicKeys(t), b);
}
function refreshRow(tid) {
  const d = $("#row-" + tid), t = T[tid];
  if (!d || !t) return;
  const b = $(".ubody", d);
  b.dataset.done = "";
  b.innerHTML = "";
  fillRow(d);
}
function openMm(d) {
  const b = $(".mmbody", d);
  if (!b || b.firstChild || SELF) return;
  b.innerHTML = '<iframe class="mmframe" title="Mind map" src="mindmap.html#' + esc(d.dataset.u) + '" loading="lazy"></iframe>';
}
function pqGroupsFor(uid) { const F = {}; PF_KEYS.forEach(k => { F[k] = ""; }); F.unit = uid; return pyqGroups(F); }
function fillPq(d) {
  const b = $(".pqbody", d), uid = d.dataset.u;
  if (!b || b.dataset.done) return;
  const g = pqGroupsFor(uid);
  b.innerHTML = (g.length ? solToggle("#pq-list-" + uid, false, "solutions") + '<div id="pq-list-' + esc(uid) + '">' + g.map(a => pyqCard(a, { pfx: "u-" })).join("") + "</div>" : '<p class="muted">No past question is loaded for this unit yet.</p>') + '<div class="btn-row"><a class="btn sm" href="#/pyq?unit=' + esc(uid) + '">Open in the full archive</a></div>';
  b.dataset.done = "1";
  hydrate(b);
}
function setAllRows(open) {
  $$("details.urow:not(.mm):not(.pq)").forEach(d => { d.open = open; if (open) fillRow(d); setOpen(d.dataset.t, open); });
}

function viewUnit(id, opt) {
  opt = opt || {};
  const u = UBY[id];
  if (!u) return { title: "Unit", html: '<div class="page"><header><h1>Unit not found</h1></header><p><a href="#/">Back to dashboard</a></p></div>' };
  if (!u.data) return { title: "Unit " + u.no, html: '<div class="page"><header><span class="eyebrow">Unit ' + u.no + "</span><h1>" + esc(u.title) + "</h1></header>" + buildingCard(id) + "</div>" };
  const d = u.data, p = unitProg(u);
  const nt = arr(d.numericalTypes), os = openSet(), focus = opt.focus || "";
  const ng = pqGroupsFor(id).length;
  return {
    title: focus && T[focus] ? plain(T[focus].title) : "Unit " + u.no,
    scrollTo: focus ? (opt.sec ? "#sec-" + focus + "-" + opt.sec : "#row-" + focus) : "",
    html: '<div class="page unit"><header class="uhead"><div class="uh-l"><span class="eyebrow">Unit ' + u.no + "</span><h1>" + esc(d.title || u.title) + '</h1><p class="lead">' + fmt(d.blurb) + '</p></div><div class="uh-r">' +
      '<div class="btn-row"><a class="btn sm primary" href="#/quick/' + id + '">Quick revise</a><a class="btn sm" href="#/test/unit-' + id + '">Unit test</a><a class="btn sm" href="#/pyq?unit=' + id + '">Past questions (' + u.pyqs.length + ')</a><a class="btn sm" href="#/numericals?unit=' + id + '">Numericals</a></div></div>' + gapNote(d) + "</header>" +
      (d.weight ? '<div class="tip"><h4>How this unit is examined</h4><p style="margin:0">' + fmt(d.weight) + "</p></div>" : "") +
      '<div class="ubar no-print"><h2>Topics <span class="muted small">(' + u.topics.length + ')</span></h2><div class="btn-row"><button type="button" class="btn sm" data-act="u-open-all">Open all</button><button type="button" class="btn sm" data-act="u-close-all">Close all</button></div></div>' +
      '<div class="ustack">' + u.topics.slice().sort((x, y) => topicWeight(y) - topicWeight(x)).map(t => rowHtml(t, !!os[t.id] || t.id === focus)).join("") + "</div>" +
      '<details class="urow pq" id="pq-' + id + '" data-u="' + id + '"' + (os["pq-" + id] ? " open" : "") + '><summary><span class="mmic" aria-hidden="true">?</span><span class="tt"><strong>Past questions</strong></span><span class="rmeta">' + badge(ng + " unique", "") + badge(u.pyqs.length + " asked", "") + '</span></summary><div class="pqbody"></div></details>' +
      (nt.length ? '<div class="sect"><h2>Numerical types in this unit</h2><div class="tbl-wrap"><table><thead><tr><th>Type</th><th>Formula</th><th>Recipe</th></tr></thead><tbody>' + nt.map(n => "<tr><td><b>" + fmt(n.name) + "</b></td><td>" + fmt(n.formula) + "</td><td>" + fmt(n.how) + "</td></tr>").join("") + '</tbody></table></div><a class="btn sm" href="#/numericals?unit=' + id + '">Practice these</a></div>' : "") +
      (d.syllabus ? '<div class="sect"><details class="reveal"><summary>Syllabus text</summary><div class="body prose">' + para(d.syllabus) + "</div></details></div>" : "") + "</div>",
    after() {
      $$("details.urow:not(.mm):not(.pq)").forEach(r => { if (r.open) fillRow(r); });
      const mm = $("details.mm"); if (mm && mm.open) openMm(mm);
      const pq = $("details.pq"); if (pq && pq.open) fillPq(pq);
      if (focus && T[focus] && !store.silent) { setOpen(focus, true); store.set("last", { topic: focus, ts: Date.now() }); logAct("Opened " + plain(T[focus].title), topicHref(focus)); }
    }
  };
}

function viewTopic(id, q) {
  const t = T[id];
  if (!t) {
    const uid = ((UL.find(x => String(id || "").indexOf(x.id + "-") === 0)) || {}).id;
    return { title: "Topic", html: '<div class="page"><header><h1>Topic not found</h1></header>' + (uid && !UBY[uid].data ? buildingCard(uid) : '<p>No topic called <code>' + esc(id) + '</code>. <a href="#/">Back to dashboard</a>.</p>') + "</div>" };
  }
  return viewUnit(t.unit, { focus: id, sec: q && /^[A-J]$/.test(q.s || "") ? q.s : "" });
}

function cdInfo() {
  const ex = COURSE.exam || {};
  if (!ex.date) return { big: "Date not set", sub: "", label: "Exam" };
  const t = new Date(ex.date).getTime(), now = Date.now(), dur = (ex.durationH || 3) * 3600e3;
  let big;
  if (now < t) {
    let m = Math.floor((t - now) / 60000);
    const d = Math.floor(m / 1440); m -= d * 1440;
    const h = Math.floor(m / 60); m -= h * 60;
    big = (d ? d + " d " : "") + h + " h " + m + " min";
  } else if (now < t + dur) big = "In progress"; else big = "Exam over";
  let sub = "";
  try { sub = new Date(ex.date).toLocaleString("en-IN", { timeZone: "Asia/Kolkata", weekday: "long", day: "numeric", month: "long", year: "numeric", hour: "numeric", minute: "2-digit" }) + " IST"; } catch (e) { sub = ex.date; }
  sub += (ex.durationH ? ", " + ex.durationH + " h" : "") + (ex.marks ? ", " + ex.marks + " marks" : "");
  return { big, sub, label: ex.label || "Exam" };
}

function nextIncomplete(skipId) {
  const inc = TOPICS.filter(t => topicProg(t).pct < 100 && t.id !== skipId);
  return inc;
}

function numLabel() {
  const ex = NUM.filter(n => n.kind === "example").length, rc = NUM.length - ex;
  const pn = PYQS.filter(p => p.kind === "numerical").length;
  return NUM.length + " practice items (" + ex + " worked examples, " + rc + " recall numericals; " + pn + " past-paper numericals)";
}
function viewDashboard() {
  const cd = cdInfo(), ov = overallProg();
  const built = UL.filter(u => u.data).length;
  const last = store.get("last", null);
  let cont = last && T[last.topic] && topicProg(T[last.topic]).pct < 100 ? T[last.topic] : null;
  if (!cont) cont = nextIncomplete()[0] || null;
  const rec = nextIncomplete(cont && cont.id).find(t => t.priority === "high" && topicProg(t).pct === 0) || nextIncomplete(cont && cont.id)[0] || null;
  const lessonCard = (label, t, note) => '<div class="card"><span class="eyebrow">' + label + "</span>" + (t ? '<h3><a href="' + topicHref(t.id) + '" style="text-decoration:none">' + fmt(t.title) + '</a></h3><p class="muted small">' + esc(unitName(t.unit)) + " &middot; " + topicProg(t).pct + '% done</p><div class="btn-row"><a class="btn primary" href="' + topicHref(t.id) + '">' + (topicProg(t).pct ? "Continue" : "Start lesson") + "</a></div>" : '<p class="muted">' + note + "</p>") + "</div>";
  const acts = store.get("act", []).slice(0, 6);
  const keyRes = ["lab", "notes", "heisler", "course"].filter(k => RES.pdfs[k]);
  const quickPyq = PYQS.length;
  return {
    title: "Dashboard",
    html: '<div class="page"><section class="hero"><div class="intro"><span class="code">' + esc(COURSE.code) + "</span><h1>" + esc(COURSE.title) + '</h1><p class="muted">' + esc(COURSE.college) + "</p>" +
      '<div style="max-width:440px;margin-top:1rem">' + pbar(ov.pct, "Overall progress, " + built + " of " + UL.length + " units built") + "</div></div>" +
      '<div class="countdown" role="timer"><div class="lab">' + esc(cd.label) + '</div><div class="big" data-cd>' + esc(cd.big) + '</div><div class="when">' + esc(cd.sub) + "</div></div></section>" +
      '<div class="grid g2 sect">' + lessonCard("Continue learning", cont, "Everything built so far is complete.") + lessonCard("Recommended next", rec, "Nothing else is pending.") + "</div>" +
      '<div class="sect"><h2>Units</h2><div class="grid g5">' + UL.map(u => {
        if (!u.data) return '<div class="card ucard building"><span class="no">Unit ' + u.no + "</span><h3>" + esc(u.title) + '</h3><p class="muted small">' + esc(u.short || "") + '</p><span class="badge">Being built</span></div>';
        const p = unitProg(u);
        return '<a class="card ucard" href="#/unit/' + u.id + '"><span class="no">Unit ' + u.no + "</span><h3>" + esc(u.title) + '</h3><p class="muted small">' + esc(u.short || u.data.blurb || "") + "</p>" + pbar(p.pct, p.topicsDone + " of " + u.topics.length + " topics done") + "</a>";
      }).join("") + "</div></div>" +
      '<div class="sect"><h2>Quick access</h2><div class="quick">' + (COURSE.revisionUrl ? '<a href="' + esc(COURSE.revisionUrl) + '" style="border:2px solid #1f3a5f"><strong>Revision scroll</strong><span>every question type, steps + why, answers</span></a>' : '') + '<a href="#/pyq"><strong>Past questions</strong><span>' + quickPyq + ' in the archive</span></a>' + (window.MOCKS ? '<a href="#/mocks" style="border:2px solid #1f3a5f"><strong>Mock papers</strong><span>exam-style, 2 papers, solutions</span></a>' : '<a href="#/test/pyq-all"><strong>Mock paper</strong><span>PYQ-based, timed</span></a>') + '<a href="#/tests"><strong>All tests</strong><span>unit, mixed, numerical, rapid-fire</span></a><a href="#/numericals"><strong>Numericals</strong><span>' + numLabel() + '</span></a><a href="#/revise"><strong>Rapid revision</strong><span>printable sheets</span></a></div></div>' +
      '<div class="grid g2 sect"><div class="card"><h2 style="font-size:1.15rem">Recent activity</h2>' + (acts.length ? '<ul class="list-plain">' + acts.map(a => "<li>" + (a.href ? '<a href="' + esc(a.href) + '">' + esc(a.text) + "</a>" : esc(a.text)) + '<span class="act-t">' + timeAgo(a.t) + "</span></li>").join("") + "</ul>" : '<p class="muted">Nothing yet. Open a lesson to begin.</p>') + "</div>" +
      '<div class="card"><h2 style="font-size:1.15rem">What the faculty said</h2>' + ul(COURSE.facultyHints) + (COURSE.paperShape ? '<p class="small muted"><b>Paper shape.</b> ' + esc(COURSE.paperShape) + "</p>" : "") + "</div></div>" +
      '<div class="sect"><h2>Key resources</h2><div class="btn-row">' + keyRes.map(k => pdfButton(k, "", RES.pdfs[k].label)).join("") + '<a class="btn" href="#/resources">All resources</a></div></div></div>',
    timers: [["cd"]]
  };
}

const PF_KEYS = ["q", "year", "unit", "topic", "marks", "kind", "rep", "status", "rv", "grp", "src"];
const isAsmt = p => !COURSE.asmtInPyq && /^Assignment/.test(p.exam || "");   // asmtInPyq: assignments are ordinary past questions
const BYTOPIC = () => PF.grp === "topic";
let PF = {};
function pfFromQuery(q) { PF = {}; PF_KEYS.forEach(k => { PF[k] = (q && q[k]) || ""; }); }
function inSet(v, f) { return !f || String(f).split("|").indexOf(String(v)) >= 0; }
function pyqMatch(p, F) {
  const q = (F.q || "").trim().toLowerCase();
  if (F.src === "asmt" ? !isAsmt(p) : isAsmt(p)) return false;
  if (!inSet(p.year, F.year)) return false;
  if (!inSet(pyqUnit(p), F.unit)) return false;
  if (F.topic && p.topic !== F.topic) return false;
  if (F.marks) { if (F.marks === "none" ? p.marks != null : !inSet(p.marks, F.marks)) return false; }
  if (!inSet(p.kind, F.kind)) return false;
  if (F.status && pyqStatus(p.id) !== F.status) return false;
  if (F.rv && !pyqState(p.id).review) return false;
  if (q && (p.text + " " + p.label + " " + p.year + " " + plain(p.solution && p.solution.answer)).toLowerCase().indexOf(q) < 0) return false;
  return true;
}
const isCollapsed = p => !!HEADOF[p.id] && HEADOF[p.id] !== p;
function twinOf(m) { return PYQS.find(x => x !== m && anchorOf(x) === anchorOf(m) && (repeatClass(x) === "exact" || repeatClass(m) === "exact") && YEAR_RANK(x.year) > YEAR_RANK(m.year)); }
function pyqGroups(F) {
  if (F.grp !== "topic") return PYQS.filter(a => pyqMatch(a, F) && (!F.rv || pyqState(a.id).review));
  return PYQS.filter(a => !isCollapsed(a)).filter(a => {
    const mem = [a].concat(OCC[a.id] || []);
    if (F.rep === "repeated") { if (!((OCC[a.id] || []).length || (KIDS[a.id] || []).length || repeatClass(a) === "extension")) return false; }
    else if (F.rep && !mem.some(m => repeatClass(m) === F.rep)) return false;
    return mem.some(m => pyqMatch(m, F));
  });
}
function shortYear(y) {
  y = String(y);
  const m = y.match(/(?:mid\s*sem\s*test|mst)\s*-?\s*(I{1,2})\b/i), yr = y.match(/20(\d\d)/);
  return m ? "MST-" + m[1].toUpperCase() + (yr ? " '" + yr[1] : "") : y;
}
function chipGroup(k, label, opts, val) {
  return '<span class="cg" role="group" aria-label="' + esc(label) + '"><span class="cl">' + esc(label) + "</span>" + opts.map(o => '<button type="button" class="chip-b" data-act="pf-chip" data-k="' + k + '" data-v="' + esc(o[0]) + '" aria-pressed="' + (!!val && inSet(o[0], val)) + '">' + esc(o[1]) + "</button>").join("") + "</span>";
}
function pyqBarHtml() {
  const years = uniq(PYQS.map(p => p.year)).sort((a, b) => YEAR_RANK(a) - YEAR_RANK(b) || String(a).localeCompare(b));
  const marks = uniq(PYQS.map(p => p.marks).filter(m => m != null)).sort((a, b) => a - b);
  const kinds = uniq(PYQS.map(p => p.kind).filter(Boolean)).sort();
  const more = PF.year || PF.marks || PF.kind || PF.rep || PF.q;
  return '<div class="pbar2 no-print" role="search" aria-label="Filter past questions">' +
    '<div class="prow">' + chipGroup("unit", "Unit", UL.map(u => [u.id, "U" + u.no]), PF.unit) +
    '<button type="button" class="chip-b" data-act="pf-chip" data-k="rv" data-v="1" aria-pressed="' + (PF.rv === "1") + '">&#9873; Review</button><button type="button" class="chip-b" data-act="pf-more" aria-expanded="' + !!more + '">Filters' + (more ? " *" : "") + '</button><button type="button" class="chip-b" data-act="pf-reset">Reset</button></div>' +
    '<div class="pmore"' + (more ? "" : " hidden") + '>' +
    '<label class="vh" for="pf-q">Filter the questions by words</label><input id="pf-q" type="search" data-act="pf" data-k="q" value="' + esc(PF.q) + '" placeholder="Filter by words">' +
    chipGroup("year", "Year", years.map(y => [y, shortYear(y)]), PF.year) +
    chipGroup("marks", "Marks", marks.map(m => [String(m), String(m)]), PF.marks) + chipGroup("kind", "Type", kinds.map(k => [k, k]), PF.kind) +
    '<button type="button" class="chip-b rep" data-act="pf-chip" data-k="rep" data-v="repeated" aria-pressed="' + (PF.rep === "repeated") + '">Only repeated</button></div></div>';
}
function selectHtml(id, label, opts, val) {
  return '<div><label for="' + id + '">' + label + '</label><select id="' + id + '" data-act="pf" data-k="' + id.replace("pf-", "") + '"><option value="">All</option>' + opts.map(o => '<option value="' + esc(o[0]) + '"' + (String(o[0]) === String(val) ? " selected" : "") + ">" + esc(o[1]) + "</option>").join("") + "</select></div>";
}
function pyqListHtml() {
  const g = pyqGroups(PF), merged = PYQS.filter(isCollapsed).length;
  const gf = g.filter(p => !parentOf(p)); if (!PSEL || !P[PSEL] || parentOf(P[PSEL])) PSEL = ((gf.find(p => !effDone(p)) || gf[0]) || {}).id || "";
  const onScreen = new Set(g.map(p => p.id)), full = [], rows = [];
  let thin = 0, n = 0;
  g.forEach(p => {
    const h = parentOf(p);
    if (!h) { full.push(p); rows.push(qRow(p, n++)); return; }
    const single = !!PF.marks && String(PF.marks).indexOf("|") < 0;
    if (onScreen.has(h.id) && !single) return;
    thin++; rows.push(thinRow(p, h));
  });
  return {
    count: full.length + " to study" + (thin ? " + " + thin + " answered inside bigger questions (purple rows)" : "") + (g.length - full.length - thin > 0 ? ", " + (g.length - full.length - thin) + " folded into cards above" : ""),
    done: full.filter(p => effDone(p)).length, total: full.length,
    ids: full.map(p => p.id),
    html: rows.length ? rows.join("") : '<div class="card"><p class="muted">No question matches these filters.</p></div>'
  };
}
let PSEL = "";
function exGroup(p) { const tw = y => repeatClass(y) === "exact" || anchorOf(y) === y; return PYQS.filter(x => anchorOf(x) === anchorOf(p) && (x === p || (tw(x) && tw(p)))); }
function newestTwin(p) { return exGroup(p).reduce((b, x) => YEAR_RANK(x.year) < YEAR_RANK(b.year) ? x : b, p); }
function isTwinOfSel(p) { const s = P[PSEL]; return !!s && s !== p && exGroup(s).indexOf(p) >= 0; }
function isKinOfSel(p) { const s = P[PSEL]; if (!s || s === p || isTwinOfSel(p)) return false; const r = x => (x.repeat && x.repeat.type !== "none" && x.repeat.of) || ""; return r(p) === s.id || r(s) === p.id || (r(p) && r(p) === r(s)); }
function masterOf(m) {
  const h = m.repeat && m.repeat.type === "concept" && P[m.repeat.of];
  if (!h || h === m) return null;
  if (PYQS.some(isAsmt)) return isAsmt(m) || isAsmt(h) ? null : h;
  const txt = JSON.stringify((h.solution || {}).steps || []), yr = (String(m.year).match(/\d{4}/) || ["@@"])[0];
  return txt.indexOf("Also asked as") >= 0 && txt.indexOf(m.label) >= 0 && txt.indexOf(yr) >= 0 ? h : null;
}
function viaMasterOld(p) { const h = masterOf(p); return (!!h && !!pyqState(h.id).done && !pyqState(p.id).done) || (!pyqState(p.id).done && exGroup(p).some(x => x !== p && pyqState(x.id).done)); }
function viaMaster(p) { const h = parentOf(p); return !pyqState(p.id).done && !!h && !!pyqState(h.id).done; }
function twinDone(p) { return exGroup(p).some(x => x !== p && pyqState(x.id).done); }
function effDone(p) { const h = parentOf(p); return !!pyqState(p.id).done || (!!h && !!pyqState(h.id).done) || twinDone(p); }
function upOf(x) { return masterOf(x) || exGroup(x).map(masterOf).find(Boolean) || null; }
const PARENT = {};
function parentOf(p) {
  if (p.id in PARENT) return PARENT[p.id];
  let r = newestTwin(p), n = 0;
  while (n++ < 6) { const u = upOf(r); if (!u) break; r = newestTwin(u); }
  return (PARENT[p.id] = (r === p ? null : r));
}
function childrenOf(h) { return PYQS.filter(x => x !== h && parentOf(x) === h); }
function rowIcons(p) {
  const kids = childrenOf(p);
  return kids.length ? ' <span class="repchip">Repeat &times;' + (kids.length + 1) + "</span>" : "";
}
function thinRow(p, h) {
  const dn = effDone(p);
  return '<div class="qrow thinrow' + (dn ? " is-done" : "") + '" data-pyq="' + esc(p.id) + '"><span class="thintick">' + (dn ? "&#10003;" : "&#10548;") + '</span><button type="button" class="qopen" data-act="pq-open" data-id="' + esc(p.id) + '"><span class="qmeta">' + esc(shortYear(p.year) + " " + p.label) + " &middot; " + esc(marksText(p)) + ' <b>&rarr; answered in ' + esc(pyqName(h)) + " (" + esc(marksText(h)) + ")</b></span><span class=\"qtext\">" + esc(p.text) + "</span></button></div>";
}
function qRow(p, i) {
  const dn = effDone(p), vm = viaMaster(p), cnt = (OCC[p.id] || []).length + 1;
  return '<div class="qrow' + (dn ? " is-done" : "") + (p.id === PSEL ? " sel" : "") + (isTwinOfSel(p) ? " twin" : isKinOfSel(p) ? " kin" : "") + (!BYTOPIC() && masterOf(p) ? " covered" : "") + '" data-pyq="' + esc(p.id) + '">' +
    '<button type="button" class="qtick' + (vm ? " via" : "") + '" data-act="pyq-done" data-id="' + esc(p.id) + '" aria-pressed="' + dn + '" aria-label="Mark done" title="' + (vm ? "Done via the bigger question" : "Mark done") + '">' + (dn ? "&#10003;" : "") + "</button>" +
    '<button type="button" class="qopen" data-act="pq-open" data-id="' + esc(p.id) + '"><span class="qmeta"><b>' + (i + 1) + ".</b> " + esc(shortYear(p.year) + " " + p.label) + " &middot; " + esc(marksText(p)) + (pyqState(p.id).review ? ' <span class="rvflag">&#9873; review</span>' : "") + rowIcons(p) + '</span><span class="qtext">' + esc(p.text) + "</span></button></div>";
}
function pqDetailHtml(ids) {
  if (!PSEL || !P[PSEL]) PSEL = ids.find(id => !pyqState(id).done) || ids[0] || "";
  if (!PSEL) return "";
  const i = ids.indexOf(PSEL), prev = ids[i - 1], next = ids[i + 1];
  const nav = '<div class="qnav"><button type="button" class="btn sm" data-act="pq-open" data-id="' + esc(prev || "") + '"' + (prev ? "" : " disabled") + '>&larr; Prev</button><span class="small muted">' + (i + 1) + " of " + ids.length + '</span><button type="button" class="btn sm" data-act="pq-open" data-id="' + esc(next || "") + '"' + (next ? "" : " disabled") + ">Next &rarr;</button></div>";
  const st = pyqState(PSEL);
  const acts = '<div class="qacts"><button type="button" class="btn sm" data-act="pyq-done" data-id="' + esc(PSEL) + '" aria-pressed="' + !!st.done + '">' + (st.done ? "Done" : "Mark done") + '</button><button type="button" class="btn sm" data-act="pyq-review" data-id="' + esc(PSEL) + '" aria-pressed="' + !!st.review + '">' + (st.review ? "&#9873; In review" : "&#9873; Mark for review") + "</button></div>";
  return acts + pyqCard(P[PSEL], {}) + nav;
}
function askBox(id) {
  return '<div class="askai" data-ai="' + esc(id) + '"><span class="lbl">Doubt? Ask AI (knows this question)</span><textarea class="ai-q" rows="2" aria-label="Your doubt" placeholder="e.g. what does castor look like on a real car?"></textarea>' +
    '<div class="btn-row"><button type="button" class="btn primary sm" data-act="ai-ask" data-id="' + esc(id) + '">Ask</button><button type="button" class="btn sm" data-act="ai-gpt" data-id="' + esc(id) + '">ChatGPT</button><button type="button" class="btn sm" data-act="ai-copy" data-id="' + esc(id) + '">Copy for Gemini</button></div><div class="ai-out" aria-live="polite"></div></div>';
}
const AI_URL = "http://127.0.0.1:8765/ask";
function aiPrompt(id) {
  const p = P[id], s = (solSource(p).solution) || {}, box = $('.askai[data-ai="' + id + '"]'), q = (box && $(".ai-q", box) || {}).value || "";
  const course = (window.COURSE && (COURSE.code + " " + COURSE.title)) || "";
  const parts = ["I am a B.Tech mechanical student revising " + course + " for an end-sem exam tomorrow. Explain simply, exam-oriented, with formulas in plain text.",
    "Past question (" + pyqName(p) + ", " + marksText(p) + "): " + p.text];
  if (s.asks) parts.push("What it asks: " + plain(s.asks));
  if (s.answer) parts.push("Model answer: " + plain(answerText(s.answer)));
  if (arr(s.steps).length) parts.push("Steps: " + s.steps.map((x, i) => (i + 1) + ". " + plain(x.say || "") + (x.latex ? " " + x.latex.replace(/\$/g, "") : "")).join(" ").slice(0, 2500));
  parts.push("My doubt: " + (q.trim() || "Explain this question and its answer step by step, and what a full-marks answer looks like."));
  return parts.join("\n\n");
}
function pqShow(id, scroll) {
  PSEL = id;
  const L = pyqListHtml(), d = $("#pyq-detail");
  if (!d) return;
  d.innerHTML = pqDetailHtml(L.ids);
  hydrate(d, true);
  $$(".qrow").forEach(r => { r.classList.toggle("sel", r.dataset.pyq === PSEL); r.classList.toggle("twin", !!P[r.dataset.pyq] && isTwinOfSel(P[r.dataset.pyq])); r.classList.toggle("kin", !!P[r.dataset.pyq] && isKinOfSel(P[r.dataset.pyq])); });
  if (scroll) d.scrollIntoView({ block: "start" });
}
function viewPyq(q) {
  pfFromQuery(q);
  if (!PYQS.length) return { title: "Past questions", html: '<div class="page"><header><h1>Past questions</h1></header><div class="card"><p>No past questions are loaded yet. They arrive with the unit data, so this archive fills up as units are finished.</p></div></div>' };
  const L = pyqListHtml();
  return {
    title: PF.src === "asmt" ? "Assignment" : "Past questions",
    html: '<div class="page pyqpage"><header><h1>' + (PF.src === "asmt" ? "Assignment" : "Past questions") + '</h1></header>' +
      pyqBarHtml() +
      progHtml(L) + '<p class="muted small" id="pyq-count" aria-live="polite">' + L.count + '</p><div class="pqmd"><div id="pyq-list">' + L.html + '</div><div id="pyq-detail">' + pqDetailHtml(L.ids) + "</div></div></div>"
  };
}
function progHtml(L) {
  const pc = L.total ? Math.round(100 * L.done / L.total) : 0;
  return '<div class="pprog" id="pprog"><span><b>' + L.done + "</b> of " + L.total + " done</span><span class=\"pbarw\"><span style=\"width:" + pc + '%"></span></span><span>' + (L.total - L.done) + ' left</span><span id="syncdot" class="syncdot">' + (SYNC_ON ? "syncing" : "local only") + '</span><label class="hidechk small"><input type="checkbox" data-act="hide-ans"' + (ansOpen() ? "" : " checked") + '> Hide answers</label><a class="small" href="#/sync">Sync</a></div>';
}
function confetti(big) {
  const c = document.createElement("canvas"), W = innerWidth, H = innerHeight, n = big ? 260 : 110;
  c.width = W; c.height = H; c.style.cssText = "position:fixed;inset:0;pointer-events:none;z-index:9999";
  document.body.appendChild(c);
  const x = c.getContext("2d"), cols = ["#22c55e", "#3b82f6", "#f59e0b", "#ef4444", "#a855f7", "#14b8a6"];
  const ps = Array.from({ length: n }, () => ({ x: W / 2 + (Math.random() - .5) * (big ? W * .6 : 120), y: H * (big ? .55 : .35), vx: (Math.random() - .5) * (big ? 16 : 10), vy: -Math.random() * (big ? 18 : 12) - 4, r: Math.random() * 6 + 3, c: cols[n * Math.random() % cols.length | 0], a: Math.random() * 6 }));
  let t = 0;
  (function f() {
    x.clearRect(0, 0, W, H);
    ps.forEach(p => { p.vy += .35; p.x += p.vx; p.y += p.vy; p.a += .2; x.save(); x.translate(p.x, p.y); x.rotate(p.a); x.fillStyle = p.c; x.fillRect(-p.r / 2, -p.r / 4, p.r, p.r / 2); x.restore(); });
    if (++t < (big ? 200 : 120)) requestAnimationFrame(f); else c.remove();
  })();
}
function toast(msg) {
  const d = document.createElement("div");
  d.className = "toast-pop"; d.textContent = msg;
  document.body.appendChild(d);
  setTimeout(() => d.remove(), 2600);
}
function unitAllDone(uid) {
  const F = {}; PF_KEYS.forEach(k => { F[k] = ""; }); F.unit = uid;
  const g = pyqGroups(F);
  return g.length > 0 && g.every(p => pyqState(p.id).done);
}
function progRefresh() {
  const e = $("#pprog");
  if (!e) return;
  const L = pyqListHtml();
  e.outerHTML = progHtml(L);
}
function pyqRefresh() {
  const L = pyqListHtml();
  const c = $("#pyq-count"), l = $("#pyq-list");
  if (!c || !l) return;
  c.textContent = L.count;
  l.innerHTML = L.html;
  progRefresh();
  pqShow(PSEL, false);
  $$("[data-act=pf-chip]").forEach(b => b.setAttribute("aria-pressed", String(!!PF[b.dataset.k] && inSet(b.dataset.v, PF[b.dataset.k]))));
  syncSolBtns();
  const qs = PF_KEYS.filter(k => PF[k]).map(k => k + "=" + encodeURIComponent(PF[k])).join("&");
  try { history.replaceState(null, "", "#/pyq" + (qs ? "?" + qs : "")); } catch (e) { }
}
function viewPyqOne(id) {
  const p = P[id];
  if (!p) return { title: "Question", html: '<div class="page"><header><h1>Question not found</h1></header><p>No past question with id <code>' + esc(id) + '</code>. <a href="#/pyq">Open the archive</a>.</p></div>' };
  const t = T[p.topic];
  return { title: pyqName(p), html: '<div class="page"><div class="crumbs"><a href="#/pyq">Past questions</a> / ' + esc(pyqName(p)) + "</div>" + pyqCard(p, { attemptOpen: true }) + '<div class="btn-row">' + (t ? '<a class="btn" href="' + topicHref(t.id) + '">Study the topic: ' + fmt(t.title) + "</a>" : "") + '<a class="btn" href="#/pyq?unit=' + esc(pyqUnit(p)) + '">More from this unit</a></div></div>', hyd: true };
}

const NF = { unit: "", level: "" };
function numList() {
  const list = NUM.filter(n => (!NF.unit || n.topic.unit === NF.unit) && (!NF.level || n.level === NF.level));
  const order = { easy: 0, medium: 1, exam: 2 };
  list.sort((a, b) => (order[a.level] || 0) - (order[b.level] || 0));
  const solved = list.filter(n => solvedHas(n.item.id)).length;
  return {
    count: "Showing " + list.length + " of " + NUM.length + " practice items. You marked " + solved + " of them as solved.",
    html: list.length ? list.map(n => '<article class="ex" id="num-' + esc(n.item.id) + '"><div class="ex-h">' + badge(LEVEL_LABEL[n.level] || n.level, "level-" + n.level) + (n.marks ? badge(n.marks + " marks", "marks") : "") + '<span class="muted small">' + esc(unitName(n.topic.unit)) + ' &middot; <a href="' + topicHref(n.topic.id) + '">' + fmt(n.topic.title) + "</a></span></div>" + questionBlock(n.item) +
      '<details class="solve" data-lz="num:' + esc(n.item.id) + '"' + (ansOpen() ? " open" : "") + '><summary>Worked solution</summary><div class="solbody"></div></details></article>').join("") : '<div class="card"><p class="muted">No practice item matches.</p></div>'
  };
}
function viewNumericals(q) {
  NF.unit = (q && q.unit) || ""; NF.level = (q && q.level) || "";
  const solvedAll = NUM.filter(n => solvedHas(n.item.id)).length;
  const types = UL.filter(u => u.data && arr(u.data.numericalTypes).length);
  const L = numList();
  return {
    title: "Numericals",
    html: '<div class="page"><header><span class="eyebrow">Practice</span><h1>Numericals hub</h1><p class="lead">Each numerical follows the same layout: question, given, required, formula, why that formula, substitution and steps, answer with units, what it means, and the usual errors.</p>' +
      '<div style="max-width:420px">' + pbar(NUM.length ? Math.round(100 * solvedAll / NUM.length) : 0, solvedAll + " of " + NUM.length + " practice items solved") + "</div></header>" +
      (types.length ? '<div class="sect"><h2>Numerical types by unit</h2>' + types.map(u => '<h3 style="margin:1.2rem 0 .4rem">' + esc(unitName(u.id)) + '</h3><div class="tbl-wrap"><table><thead><tr><th>Type</th><th>Formula</th><th>Recipe</th><th>Asked in</th></tr></thead><tbody>' + u.data.numericalTypes.map(n => "<tr><td><b>" + fmt(n.name) + "</b></td><td>" + fmt(n.formula) + "</td><td>" + fmt(n.how) + "</td><td>" + (arr(n.asked).map(a => P[a] ? '<a href="' + pyqHref(a) + '">' + esc(pyqName(P[a])) + "</a>" : esc(a)).join(", ") || "-") + "</td></tr>").join("") + "</tbody></table></div>").join("") + "</div>" : '<div class="gap"><b>Source gap</b>Numerical types appear when units are built.</div>') +
      '<div class="sect"><h2>Practice items</h2><form class="card pf no-print" onsubmit="return false">' + selectHtml("nf-unit", "Unit", UL.filter(u => u.data).map(u => [u.id, "Unit " + u.no + ": " + u.title]), NF.unit).replace('data-act="pf"', 'data-act="nf"') + selectHtml("nf-level", "Level", [["easy", "Easy"], ["medium", "Medium"], ["exam", "Exam level"]], NF.level).replace('data-act="pf"', 'data-act="nf"') +
      '<div><a class="btn" href="#/pyq?kind=numerical">Past numerical questions</a></div></form><div class="list-bar"><p class="muted" id="num-count" aria-live="polite">' + L.count + "</p>" + solToggle("#num-list", false, "solutions") + '</div><div id="num-list">' + L.html + "</div></div></div>"
  };
}
function numRefresh() {
  const L = numList();
  const c = $("#num-count"), l = $("#num-list");
  if (!c || !l) return;
  c.textContent = L.count; l.innerHTML = L.html;
  syncSolBtns();
}

const T_MIN_PER_MARK = 2.5;
function spread(pool, n, keyf) {
  const groups = {}, order = [];
  pool.forEach(x => { const k = keyf(x); if (!groups[k]) { groups[k] = []; order.push(k); } groups[k].push(x); });
  const out = [];
  while (out.length < n && order.some(k => groups[k].length)) order.forEach(k => { if (out.length < n && groups[k].length) out.push(groups[k].shift()); });
  return out;
}
const iMcq = (q, t) => ({ key: q.id, type: "mcq", marks: q.marks || 1, q, topic: t.id, unit: t.unit });
const iShort = (q, t) => ({ key: q.id, type: "short", marks: q.marks || 2, q, topic: t.id, unit: t.unit });
const iNum = (n, t) => ({ key: n.id, type: "num", marks: n.marks || 3, q: n, topic: t.id, unit: t.unit });
const iPyq = p => ({ key: p.id, type: "pyq", marks: p.marks, q: p, topic: p.topic, unit: pyqUnit(p) });
const poolOf = (units, kind) => {
  const o = [];
  units.forEach(u => u.topics.forEach(t => {
    const r = t.recall || {};
    if (kind === "mcq") arr(r.mcq).forEach(q => o.push(iMcq(q, t)));
    if (kind === "short") arr(r.short).forEach(q => o.push(iShort(q, t)));
    if (kind === "num") arr(r.numerical).forEach(q => o.push(iNum(q, t)));
  }));
  return o;
};
const LEVEL_ORD = { easy: 0, medium: 1, exam: 2 };
function pyqPick(u, marks, n) {
  const c = u.pyqs.filter(p => p.marks === marks && p.source !== "condensed");
  c.sort((a, b) => ((KIDS[b.id] || []).length + (repeatClass(b) === "none" ? 0 : 1)) - ((KIDS[a.id] || []).length + (repeatClass(a) === "none" ? 0 : 1)) || YEAR_RANK(a.year) - YEAR_RANK(b.year));
  return c.slice(0, n).map(iPyq);
}
function breakdown(items) {
  const g = {};
  items.forEach(i => { g[i.marks] = (g[i.marks] || 0) + 1; });
  const ks = Object.keys(g).map(Number).sort((a, b) => a - b);
  const total = sum(items.map(i => i.marks));
  if (!ks.length) return "0 marks";
  return ks.map(k => g[k] + " × " + k).join(" + ") + " = " + ks.map(k => g[k] * k).join(" + ") + " = " + total + " marks";
}
let TEST_CACHE = null;
function testDefs() {
  if (TEST_CACHE) return TEST_CACHE;
  const defs = [], built = UL.filter(u => u.data && u.topics.length);
  const top = t => t.topic;
  built.forEach(u => {
    const items = [].concat(spread(poolOf([u], "mcq"), 4, top), spread(poolOf([u], "short"), 4, top), spread(poolOf([u], "num"), 2, top), pyqPick(u, 7, 1));
    defs.push({ id: "unit-" + u.id, kind: "unit", title: "Unit " + u.no + " test: " + u.title, desc: "Multiple choice, short answers, numericals and one 7-mark past question from this unit only.", items });
  });
  if (built.length) {
    const mix = [];
    built.forEach(u => { mix.push(...spread(poolOf([u], "mcq"), 2, top), ...spread(poolOf([u], "short"), 2, top), ...spread(poolOf([u], "num"), 1, top)); });
    defs.push({ id: "mixed", kind: "mixed", title: "Mixed test: all built units", desc: "Two multiple choice, two short and one numerical from every unit, in unit order.", items: mix });
    const paper = [];
    built.forEach((u, i) => {
      const grp = "Q" + (i + 1) + " (Unit " + u.no + ")";
      [].concat(pyqPick(u, 2, 2), pyqPick(u, 3, 1), pyqPick(u, 7, 1)).forEach(x => paper.push(Object.assign({}, x, { group: grp })));
    });
    defs.push({ id: "pyq-all", kind: "pyq", title: "Mock paper from past questions", desc: "Shaped like the real paper: per unit two 2-mark, one 3-mark and one 7-mark question, chosen from the most repeated past questions.", items: paper });
    built.forEach(u => {
      const l = u.pyqs.filter(p => p.marks != null && p.source !== "condensed");
      const items = spread(l.slice().sort((a, b) => YEAR_RANK(a.year) - YEAR_RANK(b.year)), 10, p => p.year).map(iPyq);
      defs.push({ id: "pyq-" + u.id, kind: "pyq", title: "Past questions: Unit " + u.no, desc: "Up to ten original questions of this unit, spread across the years.", items });
    });
    const nums = poolOf(built, "num").sort((a, b) => (LEVEL_ORD[a.q.level] || 0) - (LEVEL_ORD[b.q.level] || 0));
    defs.push({ id: "num-fresh", kind: "num", title: "Fresh numericals", desc: "Practice numericals with new values, easiest first, from every built unit.", items: spread(nums, 8, i => i.unit) });
    const rap = [], mc = poolOf(built, "mcq"), sh = poolOf(built, "short");
    const a = spread(mc, 10, top), b = spread(sh, 10, top);
    for (let i = 0; i < Math.max(a.length, b.length); i++) { if (a[i]) rap.push(a[i]); if (b[i]) rap.push(b[i]); }
    defs.push({ id: "rapid", kind: "rapid", title: "Rapid-fire recall", desc: "Up to twenty quick questions. Answer in your head, reveal, and score yourself honestly.", items: rap, rapid: true });
  }
  defs.forEach(d => {
    d.items = d.items.filter(i => typeof i.marks === "number" && i.marks > 0);
    d.marks = sum(d.items.map(i => i.marks));
    d.minutes = d.rapid ? Math.max(5, Math.ceil(d.marks * 0.75)) : Math.max(5, Math.ceil(d.marks * T_MIN_PER_MARK));
  });
  TEST_CACHE = defs;
  return defs;
}
const findTest = id => testDefs().find(d => d.id === id);

function viewTests() {
  const defs = testDefs(), hist = store.get("tests", []);
  const perf = {};
  hist.forEach(h => Object.keys(h.topics || {}).forEach(k => { perf[k] = perf[k] || [0, 0]; perf[k][0] += h.topics[k][0]; perf[k][1] += h.topics[k][1]; }));
  const perfRows = Object.keys(perf).filter(k => T[k] && perf[k][1] > 0).map(k => ({ id: k, got: perf[k][0], tot: perf[k][1], pct: Math.round(100 * perf[k][0] / perf[k][1]) })).sort((a, b) => a.pct - b.pct);
  const card = d => {
    const best = hist.filter(h => h.id === d.id).reduce((m, h) => Math.max(m, h.pct), -1);
    const draft = store.get("testdraft:" + d.id, null);
    return '<div class="card"><h3>' + esc(d.title) + '</h3><p class="muted small">' + esc(d.desc) + '</p><p class="small"><b>' + d.items.length + " questions.</b> " + esc(breakdown(d.items)) + ".<br>Suggested time " + d.minutes + " min.</p>" + (best >= 0 ? '<p class="small">Best score so far: ' + best + "%</p>" : "") +
      '<div class="btn-row">' + (d.items.length ? '<a class="btn primary" href="#/test/' + esc(d.id) + '">' + (draft ? "Resume" : "Open") + "</a>" : '<span class="badge">Needs more content</span>') + "</div></div>";
  };
  return {
    title: "Tests",
    html: '<div class="page"><header><span class="eyebrow">Self-test</span><h1>Tests</h1><p class="lead">Built from the lesson questions and past papers. Multiple choice is marked for you; for everything else you reveal the model answer and score yourself. The total marks line shows the sum so you can check it.</p></header>' +
      (defs.length ? '<div class="grid g2">' + defs.map(card).join("") + "</div>" : '<div class="card"><p>No tests yet. They are generated from unit data, so they appear as units are built.</p></div>') +
      '<div class="sect"><h2>Topic-wise performance</h2>' + (perfRows.length ? '<div class="tbl-wrap"><table><thead><tr><th>Topic</th><th>Marks earned</th><th>Score</th></tr></thead><tbody>' + perfRows.map(r => '<tr><td><a href="' + topicHref(r.id) + '">' + fmt(T[r.id].title) + "</a></td><td>" + r.got + " of " + r.tot + '</td><td><div class="bar ' + (r.pct < 50 ? "weak" : r.pct < 75 ? "mid" : "") + '" role="img" aria-label="' + r.pct + ' percent"><i style="width:' + r.pct + '%"></i></div> ' + r.pct + "%</td></tr>").join("") + "</tbody></table></div>" : '<p class="muted">Finish a test and your weak topics show up here.</p>') + "</div>" +
      '<div class="sect"><h2>History</h2>' + (hist.length ? '<div class="tbl-wrap"><table><thead><tr><th>When</th><th>Test</th><th>Score</th></tr></thead><tbody>' + hist.slice(0, 12).map(h => "<tr><td>" + esc(new Date(h.when).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" })) + '</td><td><a href="#/test/' + esc(h.id) + '">' + esc(h.title) + "</a></td><td>" + h.got + " of " + h.total + " (" + h.pct + "%)</td></tr>").join("") + "</tbody></table></div>" : '<p class="muted">No attempts yet.</p>') + "</div></div>"
  };
}

function optionsHtml(it, a, locked) {
  const q = it.q;
  return '<ul class="opts">' + arr(q.options).map((o, i) => '<li><button type="button" class="opt" data-act="t-mcq" data-k="' + esc(it.key) + '" data-i="' + i + '" aria-pressed="' + (a.sel === i) + '"' + (a.sel === i ? ' style="border-color:var(--accent);background:var(--accent-soft)"' : "") + '><span class="k">' + "ABCD"[i] + "</span><span>" + fmt(o) + "</span></button></li>").join("") + "</ul>";
}
function itemQuestion(it) {
  if (it.type === "pyq") return '<p class="text" style="font-family:var(--serif)">' + esc(it.q.text) + "</p>" + (it.q.source === "condensed" ? '<div class="cond">Condensed wording.</div>' : "");
  if (it.type === "num") return questionBlock(it.q);
  return '<p class="q"><b>' + fmt(it.q.q) + "</b></p>";
}
function itemModel(it) {
  if (it.type === "short") return fmt(it.q.a);
  if (it.type === "num") return solveBody(Object.assign({}, it.q, { id: it.q.id + "-t" }), T[it.topic]);
  if (it.type === "pyq") return pyqSolution(it.q);
  return "";
}
function tqHtml(def, it, idx, st) {
  const a = st || {};
  let body;
  if (it.type === "mcq") body = optionsHtml(it, a);
  else {
    body = '<label class="vh" for="ta-' + esc(it.key) + '">Your answer</label><textarea id="ta-' + esc(it.key) + '" data-act="t-text" data-k="' + esc(it.key) + '" placeholder="Write or think through your answer">' + esc(a.text || "") + "</textarea>" +
      '<div class="btn-row"><button type="button" class="btn sm" data-act="t-reveal" data-k="' + esc(it.key) + '" aria-expanded="' + !!a.shown + '">' + (a.shown ? "Hide model answer" : "Reveal model answer") + "</button></div>";
    if (a.shown) {
      body += '<div class="reveal-body"><span class="lbl">Model answer</span>' + itemModel(it) + '<span class="lbl">Score yourself (0 to ' + it.marks + ')</span><div class="score-btns" role="group" aria-label="Self score">' +
        Array.from({ length: it.marks + 1 }, (x, v) => '<button type="button" data-act="t-score" data-k="' + esc(it.key) + '" data-v="' + v + '" aria-pressed="' + (a.score === v) + '">' + v + "</button>").join("") + "</div></div>";
    }
  }
  return '<div class="tq" data-k="' + esc(it.key) + '"><div class="tq-h"><b>Q' + (idx + 1) + ".</b>" + (it.group ? badge(it.group, "") : "") + badge(it.marks + " mark" + (it.marks === 1 ? "" : "s"), "marks") + (T[it.topic] ? '<span class="muted small">' + fmt(T[it.topic].title) + "</span>" : "") + "</div>" + itemQuestion(it) + body + "</div>";
}
function attemptedCount(def, d) {
  return def.items.filter(it => { const a = (d.a || {})[it.key] || {}; return a.sel != null || a.shown || (a.text && a.text.trim()) || a.score != null; }).length;
}
function computeResult(def, d, now) {
  const per = def.items.map(it => {
    const a = (d.a || {})[it.key] || {};
    let got = 0, status = "skipped";
    if (it.type === "mcq") { if (a.sel != null) { status = "attempted"; got = a.sel === it.q.answer ? it.marks : 0; } }
    else { if (a.score != null || a.shown || (a.text && a.text.trim())) status = "attempted"; got = clamp(a.score || 0, 0, it.marks); }
    return { key: it.key, marks: it.marks, got, status, topic: it.topic, sel: a.sel, text: a.text || "" };
  });
  const topics = {};
  per.forEach(r => { if (!r.topic) return; topics[r.topic] = topics[r.topic] || [0, 0]; topics[r.topic][0] += r.got; topics[r.topic][1] += r.marks; });
  const total = sum(per.map(r => r.marks)), got = sum(per.map(r => r.got));
  return { id: def.id, title: def.title, when: now || Date.now(), start: d.start || null, total, got, pct: total ? Math.round(100 * got / total) : 0, per, topics };
}
function testIntroHtml(def) {
  return '<div class="page"><div class="crumbs"><a href="#/tests">Tests</a></div><header><span class="eyebrow">Test</span><h1>' + esc(def.title) + '</h1><p class="lead">' + esc(def.desc) + "</p></header>" +
    '<div class="card"><p><b>' + def.items.length + " questions.</b> " + esc(breakdown(def.items)) + ".</p><p>Time allowed " + def.minutes + " minutes. The timer starts when you press start and the test is submitted when it runs out.</p>" +
    '<div class="btn-row"><button type="button" class="btn primary" data-act="t-start" data-t="' + esc(def.id) + '">Start the test</button></div></div></div>';
}
function testRunHtml(def, d) {
  const end = (d.start || Date.now()) + def.minutes * 60000;
  return '<div class="page"><div class="crumbs"><a href="#/tests">Tests</a></div><h1 style="margin-bottom:.8rem">' + esc(def.title) + '</h1><div class="test-head"><span class="timer" data-timer data-end="' + end + '" data-t="' + esc(def.id) + '" role="timer">' + fmtClock(end - Date.now()) + '</span><span class="sumline" data-tprog>' + attemptedCount(def, d) + " of " + def.items.length + ' attempted</span><span class="sumline"><b>' + esc(breakdown(def.items)) + '</b></span><button type="button" class="btn primary sm" data-act="t-finish" data-t="' + esc(def.id) + '" style="margin-left:auto">Submit and score</button></div>' +
    def.items.map((it, i) => tqHtml(def, it, i, (d.a || {})[it.key])).join("") + '<div class="btn-row"><button type="button" class="btn primary" data-act="t-finish" data-t="' + esc(def.id) + '">Submit and score</button></div></div>';
}
function fmtClock(ms) {
  const s = Math.max(0, Math.round(ms / 1000));
  return pad2(Math.floor(s / 60)) + ":" + pad2(s % 60);
}
function testResultHtml(def, r) {
  const rows = Object.keys(r.topics).map(k => ({ id: k, got: r.topics[k][0], tot: r.topics[k][1], pct: r.topics[k][1] ? Math.round(100 * r.topics[k][0] / r.topics[k][1]) : 0 })).sort((a, b) => a.pct - b.pct);
  const wrong = r.per.filter(x => x.got < x.marks);
  const itemBy = {}; def.items.forEach(i => { itemBy[i.key] = i; });
  const review = wrong.map(x => {
    const it = itemBy[x.key];
    if (!it) return "";
    let model;
    if (it.type === "mcq") {
      const q = it.q;
      model = '<p><b>Correct answer: ' + "ABCD"[q.answer] + ".</b> " + fmt(q.options[q.answer]) + "</p>" + (x.sel != null ? "<p>You chose " + "ABCD"[x.sel] + ". " + fmt(arr(q.why)[x.sel]) + "</p>" : "<p>You did not answer.</p>") + "<p>" + fmt(arr(q.why)[q.answer]) + "</p>";
    } else model = itemModel(it);
    return '<div class="tq"><div class="tq-h">' + badge(x.got + " of " + x.marks, "marks") + (T[it.topic] ? '<a class="small" href="' + topicHref(it.topic) + '">' + fmt(T[it.topic].title) + "</a>" : "") + (x.status === "skipped" ? badge("not attempted", "") : "") + "</div>" + itemQuestion(it) + "<details class=\"reveal\"><summary>Model answer</summary><div class=\"body\">" + model + "</div></details></div>";
  }).join("");
  return '<div class="page"><div class="crumbs"><a href="#/tests">Tests</a></div><header><span class="eyebrow">Result</span><h1>' + esc(def.title) + '</h1></header><div class="card"><div class="res-big">' + r.got + " out of " + r.total + ' marks</div><p class="muted">' + r.pct + "% &middot; " + esc(breakdown(def.items)) + " &middot; attempted " + r.per.filter(x => x.status === "attempted").length + " of " + r.per.length + '</p><div class="btn-row"><button type="button" class="btn primary" data-act="t-retake" data-t="' + esc(def.id) + '">Retake</button><a class="btn" href="#/tests">All tests</a></div></div>' +
    '<div class="sect"><h2>Topic-wise performance</h2><div class="tbl-wrap"><table><thead><tr><th>Topic</th><th>Marks</th><th>Score</th></tr></thead><tbody>' + rows.map(x => "<tr><td>" + (T[x.id] ? '<a href="' + topicHref(x.id) + '">' + fmt(T[x.id].title) + "</a>" : esc(x.id)) + "</td><td>" + x.got + " of " + x.tot + '</td><td><div class="bar ' + (x.pct < 50 ? "weak" : x.pct < 75 ? "mid" : "") + '" role="img" aria-label="' + x.pct + ' percent"><i style="width:' + x.pct + '%"></i></div> ' + x.pct + "%</td></tr>").join("") + "</tbody></table></div></div>" +
    '<div class="sect"><h2>Review: where marks were lost (' + wrong.length + ")</h2>" + (review || '<p class="muted">Full marks. Nothing to review.</p>') + "</div></div>";
}
function viewTest(id) {
  const def = findTest(id);
  if (!def) {
    const um = /^unit-(u\d+)$/.exec(id);
    return { title: "Test", html: '<div class="page"><header><h1>Test not available</h1></header>' + (um && UBY[um[1]] && !UBY[um[1]].data ? buildingCard(um[1]) : '<p>No test called <code>' + esc(id) + '</code>. <a href="#/tests">See all tests</a>.</p>') + "</div>" };
  }
  if (!def.items.length) return { title: def.title, html: '<div class="page"><header><h1>' + esc(def.title) + '</h1></header><div class="card"><p>This test needs more content before it can be generated.</p><a class="btn" href="#/tests">Back to tests</a></div></div>' };
  const res = store.get("testres:" + id, null), draft = store.get("testdraft:" + id, null);
  if (draft) return { title: def.title, html: testRunHtml(def, draft), timers: [["timer"]] };
  if (res) return { title: def.title, html: testResultHtml(def, res), hyd: true };
  return { title: def.title, html: testIntroHtml(def) };
}
function finishTest(id) {
  const def = findTest(id), d = store.get("testdraft:" + id, null);
  if (!def || !d) return;
  const r = computeResult(def, d);
  store.set("testres:" + id, r);
  const hist = store.get("tests", []);
  hist.unshift({ id: r.id, title: r.title, when: r.when, got: r.got, total: r.total, pct: r.pct, topics: r.topics });
  store.set("tests", hist.slice(0, 60));
  store.del("testdraft:" + id);
  logAct("Finished " + def.title + ": " + r.got + " of " + r.total, "#/test/" + id);
}

const unitSheetIds = () => UL.filter(u => u.data);
function reviseSheet(u) {
  const d = u.data, r = d.revision;
  let h = '<section class="rev unit-break" aria-labelledby="rv-' + u.id + '"><h1 id="rv-' + u.id + '" style="margin-bottom:.2rem">' + esc(unitName(u.id)) + ": rapid revision</h1><p class=\"muted\">" + fmt(d.blurb) + "</p>";
  if (!r) return h + '<div class="gap"><b>Source gap</b>The revision pack for this unit is not written yet.</div></section>';
  const sec = (title, body, gap) => body ? "<h2>" + title + "</h2>" + body : "";
  h += sec("Formula sheet", arr(r.formulas).length ? '<div class="rf">' + r.formulas.map(f => '<div><div class="nm">' + fmt(f.name) + "</div>" + mathBlock(f.latex) + '<div class="sy">' + fmt(f.symbols) + "</div></div>").join("") + "</div>" : "");
  h += sec("Definitions", arr(r.definitions).length ? '<dl class="terms">' + r.definitions.map(x => "<dt>" + fmt(x.term) + "</dt><dd>" + fmt(x.def) + "</dd>").join("") + "</dl>" : "");
  h += sec("Diagrams you must be able to draw", arr(r.mustDraw).length ? r.mustDraw.map(m => '<div class="draw"><div class="d"><b>' + fmt(m.title) + "</b> " + (m.marks ? badge(m.marks + " marks", "marks") : "") + '<div class="small muted">' + fmt(m.hint) + '</div></div><span class="no-print">' + figButton(m.figure) + "</span></div>").join("") : "");
  h += sec("Frequently repeated past questions", arr(r.repeatedPYQs).length ? '<ul class="list-plain">' + r.repeatedPYQs.map(x => { const p = P[x.pyq]; return "<li>" + (p ? '<a href="' + pyqHref(p.id) + '"><b>' + esc(pyqName(p)) + "</b></a> (" + esc(marksText(p)) + ") " + esc(p.text.length > 150 ? p.text.slice(0, 147) + "..." : p.text) : "<b>" + esc(x.pyq) + "</b> (not in the archive)") + '<br><span class="muted small">' + fmt(x.note) + "</span></li>"; }).join("") + "</ul>" : "");
  h += sec("Two-mark answers", arr(r.twoMarkers).length ? r.twoMarkers.map(x => '<div class="qa2"><b>' + fmt(x.q) + "</b><br>" + fmt(x.a) + "</div>").join("") : "");
  h += sec("Seven-mark answers: structure and keywords", arr(r.sevenMarkers).length ? r.sevenMarkers.map(x => '<div class="block7"><h3>' + fmt(x.title) + "</h3>" + ol(x.steps) + (arr(x.keywords).length ? '<ul class="chips">' + x.keywords.map(k => "<li>" + fmt(k) + "</li>").join("") + "</ul>" : "") + "</div>").join("") : "");
  h += sec("Numerical patterns", arr(r.numericalPatterns).length ? '<ul class="list-plain">' + r.numericalPatterns.map(x => { const nt = arr(d.numericalTypes).find(n => n.id === x.type); return "<li><b>" + (nt ? fmt(nt.name) : esc(x.type)) + "</b>" + (nt ? " " + fmt(nt.formula) : "") + "<br>" + fmt(x.recipe) + "</li>"; }).join("") + "</ul>" : "");
  const done = store.get("rev:" + u.id, []);
  h += sec("Last-minute checklist", arr(r.checklist).length ? r.checklist.map((c, i) => '<label class="check"><input type="checkbox" data-act="rev-tick" data-u="' + u.id + '" data-i="' + i + '"' + (done.indexOf(i) >= 0 ? " checked" : "") + "><span>" + fmt(c) + "</span></label>").join("") : "");
  return h + gapNote(r) + "</section>";
}
const DRAW = [
  { t: "Drum brakes: duo-servo and leading/trailing (U3, 7m)", q: ["25-3e", "24-3e"], items: [{ fig: "u3-f13" }, { fig: "u3-f14" }, { fig: "u3-f15" }],
    note: "Leading shoe: drum rotation drags it toward its anchor (self-energising). Duo-servo: anchor at the top, primary shoe pushes the secondary through the floating link at the bottom." },
  { t: "Single plate dry clutch (U4, 7m)", q: ["25-4e"], items: [{ fig: "u4-f1" }, { fig: "u4-f3" }],
    note: "Label: flywheel, clutch plate (linings both faces, splined hub), pressure plate, diaphragm/coil springs, cover, release levers, thrust bearing, clutch shaft. Pedal up = engaged, pedal down = disengaged." },
  { t: "Ladder frame and mountings (U1, 7m)", q: ["25-1d"], items: [{ fig: "u1-f1" }, { fig: "u1-f3" }],
    note: "Plan view: two side members + cross members. Front: radiator, engine mounts, front spring hangers. Middle: gearbox, body, fuel tank, steering box. Rear: rear spring hangers/shackles, spare wheel." },
  { t: "Suspension: double wishbone, MacPherson, semi-trailing (U2, 7m)", q: ["24-2e"], items: [{ src: "img/notebook/nb05.jpg", cap: "Double wishbone (lab journal): extend both arms to meet at I, join I to the contact point; crossing on the centreline = roll centre." }, { src: "img/notebook/nb06.jpg", cap: "MacPherson strut (lab journal): perpendicular to the strut at the top mount meets the extended lower arm at I." }, { src: "img/notebook/nb08.jpg", cap: "Semi-trailing arm (lab journal)." }],
    note: "Draw each as a rear-view line diagram: body, arms/strut, wheel, contact point; then the I-point construction for the roll centre." },
  { t: "Tyre tread patterns, 5-6 conditions (U3, 7m, almost sure)", q: ["25-3d"], items: [{ src: "img/web/terms/tread-sketches.svg", cap: "Exam sketch: rib (steered wheel), lug (rear drive wheel, commercial), rib-lug (all-position truck), block + sipes (winter), directional lug (tractor/earthmover)." }, { src: "img/web/terms/tread-winter.jpg", cap: "Winter: small blocks + zig-zag sipes." }, { src: "img/web/terms/tread-offroad.jpg", cap: "Off-road: big open blocks, self-cleaning." }, { src: "img/web/terms/tread-tractor.jpg", cap: "Tractor: deep V lugs." }, { src: "img/web/terms/tread-earthmover.jpg", cap: "Earthmover: very deep heavy blocks." }],
    note: "Rule: ribs = side grip and steering, lugs = traction, grooves drain water, sipes bite snow." },
];
const DRAW_NUM = [
  { t: "Static and dynamic axle load + load transfer (U1)", q: ["25-1e", "23-1d"], f: ["$R_f = \\dfrac{Wb}{l},\\; R_r = \\dfrac{Wa}{l}$", "$\\Delta W = \\dfrac{W (a_x/g) h}{l}$ (braking: to the front)", "slope: $R_f = \\dfrac{W(b\\cos\\theta - h\\sin\\theta)}{l}$, transfer $= \\dfrac{W h \\sin\\theta}{l}$ to the rear"] },
  { t: "Power variation with speed / gear (U5)", q: ["25-5d"], f: ["$P = \\dfrac{2\\pi N T}{60}$ (W), with $N$ in rpm", "$v = \\dfrac{2\\pi r N}{60\\, i}$ (m/s), $F = \\dfrac{\\eta T i}{r}$", "$P_{road} = F_{road}\\, v$"] },
];
function viewDraw() {
  const vis = it => {
    if (it.fig && FIGS[it.fig]) return '<figure class="dw">' + figVisual(FIGS[it.fig].fig) + "<figcaption>" + fmt(FIGS[it.fig].fig.caption || "") + "</figcaption></figure>";
    if (it.src) return '<figure class="dw"><a class="fig-zoom" href="' + esc(it.src) + '" target="_blank" rel="noopener"><img src="' + esc(it.src) + '" alt="' + esc(plain(it.cap || "")) + '" loading="lazy" width="600" height="420"></a><figcaption>' + fmt(it.cap || "") + "</figcaption></figure>";
    return "";
  };
  const qlinks = q => q.filter(id => P[id]).map(id => '<a class="chip" href="#/pyq/' + esc(id) + '">' + esc(pyqName(P[id])) + "</a>").join(" ");
  return { title: "Must draw", html: '<div class="page drawpage"><header><h1>Must-draw diagrams</h1><p class="lead">Topper list. Draw each one from memory, then compare with the lab-manual drawing. Rule for 7-markers: of the 2-3 varieties a unit asks, prepare at least 2.</p></header>' +
    DRAW.map(d => '<section class="dsec"><h2>' + esc(d.t) + "</h2>" + '<p class="dq">Past questions: ' + qlinks(d.q) + "</p>" + '<div class="dgrid">' + d.items.map(vis).join("") + "</div>" + (d.note ? '<p class="dnote">' + fmt(d.note) + "</p>" : "") + "</section>").join("") +
    '<section class="dsec"><h2>Numericals that come most</h2>' + DRAW_NUM.map(n => '<div class="qk"><div class="qkh"><b>' + esc(n.t) + "</b> " + qlinks(n.q) + "</div>" + n.f.map(x => '<div class="qkf">' + fmt(x) + "</div>").join("") + "</div>").join("") + "</section></div>" };
}
function goRevision(u) {
  if (window === window.top && /^#\/(quick|revise)/.test(location.hash)) location.replace(COURSE.revisionUrl + (u ? "#" + u : ""));
  return { title: "Revision", html: '<div class="page"><p><a href="' + esc(COURSE.revisionUrl) + '">Open the revision scroll</a></p></div>' };
}
function viewOneshot() {
  const O = COURSE.oneshot;
  if (!O) return { title: "One-shot", html: '<div class="page"><header><h1>One-shot</h1></header><p class="muted">No one-shot plan for this course.</p></div>' };
  const go = id => ' href="javascript:void 0" onclick="var e=document.getElementById(\'' + id + '\');if(e)e.scrollIntoView({behavior:\'smooth\'})"';
  const imgs = ns => ns.map(n => '<img class="osbk" loading="lazy" src="booklet/p' + n + '.png" alt="Booklet page ' + (n - 1) + '">').join("");
  let n = 0, toc = "", body = "";
  O.plan.forEach(([unit, topics], ui) => {
    body += '<h2 class="osunit">' + esc(unit) + "</h2>";
    toc += '<li class="ostu"><b>' + esc(unit) + "</b> " + '<span class="muted small">(' + topics.length + " topics: #" + (n + 1) + "-" + (n + topics.length) + ")</span></li>";
    topics.forEach(([title, weight, qid, vq]) => {
      const p = P[qid]; if (!p) return;
      n++;
      const s = p.solution || {}, id = "os-t" + n;
      const kids = PYQS.filter(x => x !== p && x.repeat && x.repeat.of === qid);
      toc += "<li><a" + go(id) + ">" + esc(title) + '</a> <span class="muted small">' + esc(weight) + "</span></li>";
      body += '<section class="ostopic" id="' + id + '"><h3>' + n + ". " + esc(title) + '</h3><p class="small oswt">Weight: ' + esc(weight) + "</p>" +
        '<p class="small"><a target="_blank" rel="noopener" href="https://www.youtube.com/results?search_query=' + encodeURIComponent(vq + " " + (O.vqSuffix == null ? "FEM" : O.vqSuffix)) + '&sp=EgIYAw%253D%253D">Watch a 4-20 min video</a> <span class="muted">(then write the PYQ below)</span></p>' +
        (arr(s.formulas).length ? '<div class="osbox osf"><b>Formulas</b>' + s.formulas.map(f => '<div class="osfm"><span class="osfn">' + fmt(f.name || "") + "</span>" + mathBlock(f.latex || f) + '<div class="small muted">' + fmt(f.where || "") + "</div></div>").join("") + "</div>" : "") +
        (s.why ? '<p class="small"><b>Idea:</b> ' + fmt(s.why) + "</p>" : "") +
        '<div class="osbox osq"><b>PYQ ' + esc(pyqName(p)) + "</b><p>" + esc(p.text) + "</p>" + qfigHtml(p) + (kids.length ? '<p class="small">Also came as: ' + kids.map(k => esc(pyqName(k))).join(", ") + "</p>" : "") + "</div>" +
        (arr(s.given).length ? '<p class="small"><b>Given:</b> ' + s.given.map(fmt).join(" &middot; ") + "</p>" : "") +
        (arr(s.find).length ? '<p class="small"><b>To find:</b> ' + s.find.map(fmt).join(" &middot; ") + "</p>" : "") +
        (arr(s.steps).length ? '<div class="qks">' + partSteps(s.steps) + "</div>" : "") +
        '<div class="osbox osa"><b>Answer: </b>' + fmt(answerText(s.answer) || "") + "</div>" +
        (arr(s.assumptions).length ? '<p class="small muted"><b>Assumptions:</b> ' + s.assumptions.map(fmt).join(" ") + "</p>" : "") +
        (s.examTip ? '<p class="small ostip"><b>Exam tip:</b> ' + fmt(s.examTip) + "</p>" : "") + "</section>";
    });
  });
  const B = O.booklet || {};
  const hasB = arr(B.sheet).length || arr(B.diagrams).length || arr(B.quickrev).length;
  const top = !hasB ? "" : '<div class="btn-row"><a class="btn sm"' + go("os-sheet") + '>Formula sheet</a><a class="btn sm"' + go("os-dia") + '>Diagrams</a><a class="btn sm"' + go("os-qr") + '>Quick revision</a></div>';
  const html = '<div class="page ospage"><header><h1>One-shot</h1><p class="lead">' + n + ' topics in order of weight: formula, idea, then the PYQ solved. Read, close, write it yourself.</p>' + top + "</header>" +
    '<div class="ostocw"><p class="small"><b>' + n + ' topics overall, unit-wise</b></p><ol class="ostoc">' + toc + "</ol></div>" +
    (hasB ? '<section id="os-sheet"><h2 class="osunit">A. Formula sheet (booklet pp 41-43)</h2>' + imgs(arr(B.sheet)) + "</section>" +
    '<section id="os-dia"><h2 class="osunit">B. Diagram atlas (booklet pp 44-48)</h2><p class="small">Copy each figure once by hand.</p>' + imgs(arr(B.diagrams)) + "</section>" : "") +
    body + (!hasB ? "</div>" :
    '<section id="os-qr"><h2 class="osunit">C. Quick revision (booklet pp 49-50)</h2>' + (O.correction ? '<div class="tip"><b>Correction:</b> ' + esc(O.correction) + "</div>" : "") + imgs(arr(B.quickrev)) + "</section></div>");
  return { title: "One-shot", html };
}
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('.rvjump a'); if (!a) return; e.preventDefault(); if (a.hasAttribute('data-rvall')) { const o = a.getAttribute('data-rvall') === '1'; document.querySelectorAll('.qkpage details.tyc').forEach(d => d.open = o); return; } const t = document.getElementById(a.getAttribute('data-rv')); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
function viewQuick(uid) {
  const units = UL.filter(u => u.data);
  const pick = uid && UBY[uid] ? [UBY[uid]] : units;
  const sel = '<label class="qsel">Unit <select data-act="quick-unit"><option value="">All units</option>' + units.map(u => '<option value="' + u.id + '"' + (u.id === uid ? " selected" : "") + ">U" + u.no + ": " + esc(u.title) + "</option>").join("") + "</select></label>";
  const unitBlock = u => {
    const qs = PYQS.filter(p => pyqUnit(p) === u.id && !isAsmt(p));
    const parents = qs.filter(p => !parentOf(p)).sort((a, b) => mk7(b) - mk7(a) || childrenOf(b).length - childrenOf(a).length);
    const card = p => {
      const s = (p.solution || {}), kids = childrenOf(p);
      const f = arr(s.formulas).slice(0, 2).map(x => mathBlock(x.latex || x)).join("");
      return '<div class="qk"><div class="qkh"><b>' + esc(pyqName(p)) + "</b> " + badge(mk7(p) ? mk7(p) + "m" : "?", "marks") + (kids.length ? ' <span class="repchip">Repeat &times;' + (kids.length + 1) + "</span>" : "") + ' <a class="small" href="#/pyq/' + esc(p.id) + '">open</a></div><p class="qkq">' + esc(p.text) + '</p>' + qfigHtml(p) +
        (arr(s.given).length ? '<div class="qkg"><b>Given:</b> ' + s.given.map(fmt).join(" &middot; ") + "</div>" : "") +
        (arr(s.find).length ? '<div class="qkg"><b>To find:</b> ' + s.find.map(fmt).join(" &middot; ") + "</div>" : "") +
        (f ? '<div class="qkf">' + f + "</div>" : "") +
        (arr(s.steps).length ? '<div class="qks">' + partSteps(s.steps) + "</div>" : "") +
        '<div class="qka"><b>' + (s.short ? "Write (" + esc(marksText(p)) + "): " : "Answer: ") + "</b>" + fmt(s.short || answerText(s.answer) || "") + "</div>" +
        (arr(s.assumptions).length ? '<div class="qkg"><b>Assumptions:</b> ' + s.assumptions.map(fmt).join(" ") + "</div>" : "") + "</div>";
    };
    const nt = arr(u.data.numericalTypes);
    const pat = nt.length ? '<table class="qkt"><tr><th>Type</th><th>Formula</th><th>Recipe</th></tr>' + nt.map(n => "<tr><td>" + fmt(n.type || n.name || "") + "</td><td>" + mathBlock(n.formula || n.latex || "") + "</td><td>" + fmt(n.recipe || "") + "</td></tr>").join("") + "</table>" : "";
    const seen = {}, defs = [];
    qs.forEach(p => arr((p.solution || {}).terms).forEach(x => { const k = plain(x.t || "").toLowerCase(); if (k && !seen[k]) { seen[k] = 1; defs.push(x); } }));
    return '<section class="qkunit"><h2>U' + u.no + ": " + esc(u.title) + ' <span class="muted small">' + parents.length + " questions to know</span></h2>" +
      (arr(u.data.map).length ? '<details open><summary>Unit map: what comes, how often, what to write</summary><ul class="crisp">' + u.data.map.map(c => "<li><b>" + fmt(c.h) + "</b>" + (arr(c.sub).length ? "<ul>" + c.sub.map(x => "<li>" + fmt(x) + "</li>").join("") + "</ul>" : "") + "</li>").join("") + "</ul></details>" : "") +
      ((PYQS.some(isAsmt) || COURSE.oneshot || COURSE.mergeRevision) && parents.length ? '<details open><summary>Questions with quick steps (' + parents.length + ')</summary>' + parents.map(p => card(p) + (childrenOf(p).length ? '<p class="small muted">Also covers: ' + childrenOf(p).map(k => esc(pyqName(k))).join(", ") + ' (full solutions in Past Qs card)</p>' : "")).join("") + "</details>" : "") +
      (arr(u.data.crisp).length ? '<details open><summary>Crisp theory (most asked)</summary><ul class="crisp">' + u.data.crisp.map(c => "<li>" + fmt(c.h) + (arr(c.sub).length ? "<ul>" + c.sub.map(x => "<li>" + fmt(x) + "</li>").join("") + "</ul>" : "") + "</li>").join("") + "</ul></details>" : "") +
      (() => { const seenF = {}, fl = []; qs.forEach(p => arr((p.solution || {}).formulas).forEach(x => { const key = String(x.latex || x).replace(/\s+/g, ""), nk = plain(x.name || "").toLowerCase().trim(); if (key && !seenF[key] && !(nk && seenF["n:" + nk])) { seenF[key] = 1; if (nk) seenF["n:" + nk] = 1; fl.push(x); } })); return fl.length ? '<details open><summary>All formulas (' + fl.length + ')</summary><div class="fdense">' + fl.map(x => '<div class="fd"><span class="fdn">' + fmt(x.name || "") + "</span>" + mathBlock(x.latex || x) + "</div>").join("") + "</div></details>" : ""; })() +
      (pat ? '<details open><summary>Numerical recipes</summary>' + pat + "</details>" : "") +
      (defs.length ? '<details><summary>Definitions (' + defs.length + ')</summary><dl class="terms2">' + defs.map(x => "<dt>" + fmt(x.t) + "</dt><dd>" + fmt(x.d) + "</dd>").join("") + "</dl></details>" : "") + (COURSE.mergeRevision && u.data.revision ? '<details open><summary>Rapid sheet: formulas, definitions, diagrams to draw, 2- and 7-mark answers, patterns, checklist</summary>' + reviseSheet(u) + "</details>" : "") + "</section>";
  };
  const TY = (window.TYPES || []).filter(t => !uid || String(t.u).toLowerCase() === uid);
  const nEx = t => arr(t.asked).filter(id => !/^a\d/.test(id)).length, nAs = t => arr(t.asked).filter(id => /^a\d/.test(id)).length;
  const freq = t => nEx(t) ? "asked " + nEx(t) + "x in end-sem/MST" + (nAs(t) ? " + " + nAs(t) + " assignment" : "") : (nAs(t) ? nAs(t) + " assignment" : "backup, not asked yet");
  const tyCard = (t, k) => '<details class="qk tyc"' + (nEx(t) >= 2 ? " open" : "") + '><summary class="qkh"><span class="tyk ' + (t.kind === "Theory" ? "th" : "nu") + '">' + esc(t.kind === "Theory" ? "T" : "N") + '</span><b>' + esc(t.u) + " " + fmt(t.name) + '</b> <span class="repchip">' + esc(freq(t)) + "</span></summary>" + '<div class="tycb">' + (arr(t.asked).filter(id => P[id]).length ? '<p class="tyasked">' + arr(t.asked).filter(id => P[id]).map(id => '<a class="chip" href="#/pyq/' + esc(id) + '">' + esc(pyqName(P[id])) + "</a>").join(" ") + "</p>" : "") + '<p class="small"><i>Spot it:</i> ' + fmt(t.spot) + "</p><ol>" + arr(t.steps).map(x => "<li>" + fmt(x) + "</li>").join("") + "</ol>" + (t.key ? '<p class="small"><b>Key:</b> ' + fmt(t.key) + "</p>" : "") + "</div></details>";
  const byW = (a, b) => nEx(b) - nEx(a) || nAs(b) - nAs(a);
  const top = TY.filter(t => nEx(t) >= 2).sort(byW);
  const tyUnits = uniq(TY.map(t => t.u));
  const tyHtml = TY.length ? '<section class="qkunit"><details open><summary><b>Every question type, highest weightage first</b> (' + TY.filter(t => t.kind === "Numerical").length + " numerical, " + TY.filter(t => t.kind === "Theory").length + ' theory). Every unit is 14 marks: (a) theory 7 + (b) numerical 7, so theory is HALF the paper.</summary>' +
    (uid ? "" : '<h3 id="rv-top">1. Asked 2+ times in end-sem/MST: do these first</h3>' + top.map(tyCard).join("")) +
    tyUnits.map(u => '<h3 id="rv-' + esc(u.toLowerCase()) + '">' + esc(u) + ': 14 marks = theory 7 + numerical 7</h3><p class="small"><b>Theory (7 marks)</b></p>' + TY.filter(t => t.u === u && t.kind === "Theory").sort(byW).map(tyCard).join("") + '<p class="small"><b>Numerical (7 marks)</b></p>' + TY.filter(t => t.u === u && t.kind === "Numerical").sort(byW).map(tyCard).join("")).join("") + "</details></section>" : "";
  return { title: "Quick revise", html: '<div class="page qkpage"><header><h1>' + (COURSE.mergeRevision ? "Revise: quick, rapid and one-shot in one page" : "Quick revise") + '</h1>' + sel + ((PYQS.some(isAsmt) || COURSE.oneshot) ? '<a class="btn sm primary" href="#/oneshot">One-shot (formulas, diagrams, PYQs)</a>' : '<a class="btn sm primary" href="#/draw">Must-draw diagrams</a>') + '</header>' + (window.TYPES ? '<nav class="rvjump">' + (!uid ? '<a href="#" data-rv="rv-sheet">Formulas</a><a href="#" data-rv="rv-top">Top weight</a>' : '') + uniq((window.TYPES || []).map(t => t.u)).filter(u => !uid || u.toLowerCase() === uid).map(u => '<a href="#" data-rv="rv-' + u.toLowerCase() + '">' + u + '</a>').join('') + '<a href="#" data-rvall="1">Open all</a><a href="#" data-rvall="0">Close all</a></nav>' : '') + (!uid && window.MOCKS && window.MOCKS.sheet ? '<details open id="rv-sheet"><summary><b>' + esc(window.MOCKS.sheetTitle || "Formula sheet: read the question, GDE, small numbers, FDM | FVM, CDS | UDS, boundary rows, variations, theory frame") + '</b></summary>' + mathHtml(window.MOCKS.sheet) + '</details>' : '') + (!uid && window.MOCKS && window.MOCKS.likely ? '<details id="rv-likely"><summary><b>Not asked yet: likely new topics (15)</b></summary>' + mathHtml(window.MOCKS.likely) + '</details>' : '') + tyHtml + pick.map(unitBlock).join("") + "</div>" };
}
function viewRevise(uid) {
  const built = unitSheetIds();
  const printBtn = '<div class="btn-row no-print"><button type="button" class="btn primary" data-act="print">Print this sheet</button><a class="btn" href="#/revise">All units</a></div>';
  if (uid === "all") {
    return { title: "Revision: all units", html: '<div class="page">' + printBtn + (built.length ? built.map(reviseSheet).join("") : buildingCard((UL[0] || {}).id)) + "</div>" };
  }
  if (uid) {
    const u = UBY[uid];
    if (!u) return { title: "Revision", html: '<div class="page"><header><h1>Unit not found</h1></header></div>' };
    if (!u.data) return { title: "Revision", html: '<div class="page"><header><h1>Revision: ' + esc(unitName(uid)) + "</h1></header>" + buildingCard(uid) + "</div>" };
    return { title: "Revision: Unit " + u.no, html: '<div class="page">' + printBtn + reviseSheet(u) + "</div>" };
  }
  return {
    title: "Rapid revision",
    html: '<div class="page"><header><span class="eyebrow">Last-minute mode</span><h1>Rapid revision</h1><p class="lead">One sheet per unit: formulas, definitions, diagrams to draw, repeated past questions, short answers, seven-mark structures, numerical patterns and a checklist. Every sheet prints cleanly.</p></header><div class="grid g5">' +
      UL.map(u => u.data ? '<a class="card ucard" href="#/revise/' + u.id + '"><span class="no">Unit ' + u.no + "</span><h3>" + esc(u.title) + '</h3><span class="muted small">Open the sheet</span></a>' : '<div class="card ucard building"><span class="no">Unit ' + u.no + "</span><h3>" + esc(u.title) + '</h3><span class="badge">Being built</span></div>').join("") + '</div><div class="btn-row"><a class="btn primary" href="#/revise/all">All built units, one printable page</a></div></div>'
  };
}

function viewResources() {
  const pdfs = Object.keys(RES.pdfs);
  return {
    title: "Resources",
    html: '<div class="page"><header><span class="eyebrow">Library</span><h1>Resources</h1><p class="lead">Documents open in a side panel so you keep your place in the lesson.</p></header>' +
      '<div class="sect"><h2>Documents</h2><ul class="res-list">' + pdfs.map(k => { const r = RES.pdfs[k]; return "<li><span><b>" + esc(r.label) + "</b>" + (r.note ? '<br><span class="muted small">' + esc(r.note) + "</span>" : "") + (r.local ? '<br><span class="muted small">Pages are stored locally and also open offline.</span>' : "") + "</span>" + pdfButton(k, "", "Open") + "</li>"; }).join("") + "</ul></div>" +
      '<div class="sect"><h2>Playlists</h2><ul class="res-list">' + arr(RES.playlists).map(p => '<li><span>' + esc(p.label) + '</span><a class="btn sm" href="' + esc(p.url) + '" target="_blank" rel="noopener noreferrer">Open on YouTube</a></li>').join("") + "</ul></div>" +
      '<div class="sect"><h2>Videos</h2>' + arr(RES.videos).map(v => ytBlock(v).replace("</summary>", (arr(v.units).length ? ' <span class="badge">' + v.units.map(x => x.toUpperCase()).join(", ") + "</span>" : "") + "</summary>")).join("") + "</div>" +
      '<div class="sect"><h2>Links</h2><ul class="res-list">' + arr(RES.links).map(l => "<li><span>" + esc(l.label) + '</span><a class="btn sm" href="' + esc(l.url) + '" target="_blank" rel="noopener noreferrer">Open</a></li>').join("") + "</ul></div>" +
      '<div class="sect"><h2>Earlier study pages</h2><ul class="res-list">' + arr(RES.legacy).map(l => "<li><span>" + esc(l.label) + '</span><a class="btn sm" href="' + esc(l.href) + '">Open</a></li>').join("") + "</ul></div></div>"
  };
}

function buildIndex() {
  if (SEARCH_CACHE.idx) return SEARCH_CACHE.idx;
  const out = [];
  TOPICS.forEach(t => {
    const tt = plain(t.title), href = topicHref(t.id), sub = unitName(t.unit);
    out.push({ type: "Topic", title: tt, text: plain([(t.intro || {}).what, (t.intro || {}).why].join(" ")), href, sub });
    const d = t.definitions || {};
    [["dense", "dense"], ["book", "textbook"], ["simple", "plain"], ["real", "real-life"]].forEach(([k, l]) => { if (d[k]) out.push({ type: "Definition", title: tt + " (" + l + " definition)", text: plain(d[k]), href, sub }); });
    arr(t.formulas).forEach(f => out.push({ type: "Formula", title: plain(f.name), text: plain(f.latex) + " " + arr(f.symbols).map(s => plain(s.sym) + " " + plain(s.meaning)).join(" "), href, sub: tt }));
    const kw = [].concat(arr(t.academic && t.academic.terms), arr(t.exam && t.exam.two && t.exam.two.keywords), arr(t.exam && t.exam.three && t.exam.three.keywords), arr(t.exam && t.exam.seven && t.exam.seven.keywords), arr(t.beginner).reduce((a, b) => a.concat(arr(b.terms).map(x => x.t)), []));
    uniq(kw.map(plain)).forEach(k => out.push({ type: "Keyword", title: k, text: tt, href, sub }));
  });
  PYQS.forEach(p => out.push({ type: "Past question", title: pyqName(p) + " (" + marksText(p) + ")", text: p.text, href: pyqHref(p.id), sub: unitName(pyqUnit(p)) }));
  SEARCH_CACHE.idx = out;
  return out;
}
const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
function hl(text, toks) {
  let s = esc(text);
  toks.forEach(t => { s = s.replace(new RegExp("(" + reEsc(esc(t)) + ")", "gi"), "<mark>$1</mark>"); });
  return s;
}
function snippet(text, toks) {
  const low = text.toLowerCase();
  let at = -1;
  toks.forEach(t => { const i = low.indexOf(t); if (i >= 0 && (at < 0 || i < at)) at = i; });
  const a = Math.max(0, at - 50);
  return (a > 0 ? "..." : "") + text.slice(a, a + 170) + (a + 170 < text.length ? "..." : "");
}
function searchResults(q) {
  const toks = q.toLowerCase().split(/\s+/).filter(Boolean);
  if (!toks.length) return { toks, list: [] };
  const rank = { Topic: 5, Formula: 4, Definition: 3, Keyword: 2, "Past question": 1 };
  const list = [];
  buildIndex().forEach(e => {
    const title = e.title.toLowerCase(), hay = title + " " + e.text.toLowerCase();
    if (!toks.every(t => hay.indexOf(t) >= 0)) return;
    list.push({ e, s: toks.reduce((s, t) => s + (title.indexOf(t) >= 0 ? 4 : 1), 0) + (rank[e.type] || 0) });
  });
  list.sort((a, b) => b.s - a.s);
  return { toks, list: list.slice(0, 80).map(x => x.e) };
}
function searchHtml(q) {
  const r = searchResults(q);
  if (!r.toks.length) return '<p class="muted">Type a word such as <code>ackermann</code>, <code>clutch</code> or <code>brake</code>.</p>';
  if (!r.list.length) return '<p class="muted">Nothing found for <b>' + esc(q) + "</b>. Try a shorter word.</p>";
  return '<p class="muted" aria-live="polite">' + r.list.length + " result" + (r.list.length === 1 ? "" : "s") + "</p>" + r.list.map(e => '<div class="sr"><span class="badge">' + esc(e.type) + '</span><a href="' + esc(e.href) + '">' + hl(e.title, r.toks) + "</a> <span class=\"muted small\">" + esc(e.sub || "") + "</span><p>" + hl(snippet(e.text, r.toks), r.toks) + "</p></div>").join("");
}
function viewSearch(q) {
  const s = (q && q.q) || "";
  return { title: "Search", html: '<div class="page"><header><h1>Search</h1><p class="lead">Searches topic titles, definitions, formulas, keywords and past-question text.</p></header><form class="search-big no-print" role="search" data-act="search-form"><label class="vh" for="sq">Search</label><input id="sq" type="search" data-act="search-live" value="' + esc(s) + '" placeholder="Search the course" autocomplete="off"><button class="btn primary" type="submit">Search</button></form><div id="search-out">' + searchHtml(s) + "</div></div>" };
}

function viewBookmarks() {
  const bm = store.get("bm", {}), keys = Object.keys(bm).filter(k => bm[k]);
  const ts = keys.filter(k => k[0] === "t" && T[k.slice(2)]).map(k => T[k.slice(2)]);
  const ps = keys.filter(k => k[0] === "p" && P[k.slice(2)]).map(k => P[k.slice(2)]);
  return {
    title: "Bookmarks",
    html: '<div class="page"><header><span class="eyebrow">Saved</span><h1>Bookmarks</h1></header>' + (!ts.length && !ps.length ? '<div class="card"><p class="muted">Nothing saved yet. Use the Bookmark button on a topic or a past question.</p></div>' : "") +
      (ts.length ? '<div class="sect"><h2>Topics</h2>' + ts.map(t => '<a class="trow" href="' + topicHref(t.id) + '">' + tickHtml(topicProg(t).pct) + '<span class="tt"><strong>' + fmt(t.title) + "</strong><span>" + esc(unitName(t.unit)) + "</span></span></a>").join("") + "</div>" : "") +
      (ps.length ? '<div class="sect"><h2>Past questions</h2>' + ps.map(p => pyqCard(p)).join("") + "</div>" : "") + "</div>"
  };
}

const JSERR = [];
let CUR = { parts: [], q: {}, raw: "" };
let SELF = false;
let DATA_UNDEF = null, DATA_NAN = null;
let timers = [];
let lastFocus = null;

function parseHash(raw) {
  let h = raw != null ? raw : location.hash;
  h = String(h).replace(/^#/, "");
  const i = h.indexOf("?");
  const path = i >= 0 ? h.slice(0, i) : h, qs = i >= 0 ? h.slice(i + 1) : "";
  const parts = path.split("/").filter(Boolean).map(x => { try { return decodeURIComponent(x); } catch (e) { return x; } });
  const q = {};
  qs.split("&").forEach(kv => {
    if (!kv) return;
    const j = kv.indexOf("=");
    const k = j >= 0 ? kv.slice(0, j) : kv, v = j >= 0 ? kv.slice(j + 1) : "";
    try { q[decodeURIComponent(k)] = decodeURIComponent(v.replace(/\+/g, " ")); } catch (e) { q[k] = v; }
  });
  return { parts, q, raw: h };
}

function viewNotFound(r) {
  return { title: "Not found", html: '<div class="page"><header><h1>Page not found</h1></header><p>Nothing at <code>' + esc(r.raw) + '</code>.</p><div class="btn-row"><a class="btn primary" href="#/">Dashboard</a><a class="btn" href="#/pyq">Past questions</a></div></div>' };
}
function viewSelftest() {
  return { title: "Self-test", html: '<div class="page"><header><h1>Self-test</h1></header><p id="st-status">Running every route...</p><div id="st-table"></div><pre id="selftest-result">running</pre></div>', after() { if (!SELF) setTimeout(runSelftest, 20); } };
}

function syncPack() {
  const o = {};
  ["pyq", "solved", "prog", "bm"].forEach(k => { const v = store.get(k, null); if (v != null) o[k] = v; });
  return btoa(unescape(encodeURIComponent(JSON.stringify(o)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
function mergeDeep(a, b) {
  if (Array.isArray(a) && Array.isArray(b)) return uniq(a.concat(b));
  if (a && b && typeof a === "object" && typeof b === "object") { const r = Object.assign({}, a); Object.keys(b).forEach(k => { r[k] = k in a ? mergeDeep(a[k], b[k]) : b[k]; }); return r; }
  if (typeof a === "boolean" || typeof b === "boolean") return !!(a || b);
  return b == null ? a : b;
}
function viewSync(code) {
  let msg = "";
  if (code) {
    try {
      const s = code.replace(/-/g, "+").replace(/_/g, "/");
      const o = JSON.parse(decodeURIComponent(escape(atob(s + "===".slice((s.length + 3) % 4)))));
      Object.keys(o).forEach(k => store.set(k, mergeDeep(store.get(k, null), o[k])));
      msg = '<div class="answer"><b class="lbl">Synced</b>Progress from the other device is merged into this one (nothing here was lost).</div>';
    } catch (e) { msg = '<div class="tip"><h4>That sync link is broken</h4><p>Copy the whole link again.</p></div>'; }
  }
  const link = location.href.split("#")[0] + "#/sync/" + syncPack();
  return { title: "Sync progress", html: '<div class="page"><header><h1>Sync progress</h1><p class="lead">Done ticks live on each device. To copy them across: tap the button, send the link to yourself (WhatsApp), open it on the other device. Both sides keep everything; ticks only add up.</p></header>' + msg +
    '<div class="btn-row"><button type="button" class="btn primary" data-act="sync-copy" data-link="' + esc(link) + '">Copy sync link</button><a class="btn" href="https://wa.me/?text=' + encodeURIComponent(link) + '" target="_blank" rel="noopener">Send on WhatsApp</a></div><p class="small muted" id="sync-msg"></p></div>' };
}
/* ---- auto sync (online only; file:// and local servers skip it) ---- */
const SYNC_KEYS = ["pyq", "solved", "prog", "bm"];
const SYNC_ON = false; // GS27: the old per-site blob sync is off; progress stays on this device
let syncTimer = null, syncBusy = false;
function syncState() { const o = {}; SYNC_KEYS.forEach(k => { const v = store.get(k, null); if (v != null) o[k] = v; }); return o; }
function syncApply(m) {
  if (!m || typeof m !== "object") return;
  let changed = false;
  SYNC_KEYS.forEach(k => { if (m[k] && JSON.stringify(m[k]) !== JSON.stringify(store.get(k, null))) { store.mem[k] = m[k]; try { localStorage.setItem(PFX + k, JSON.stringify(m[k])); } catch (e) { } changed = true; } });
  if (changed && CUR && (CUR.parts || [])[0] === "pyq") { try { const l = $("#pyq-list"); if (l) { const L = pyqListHtml(); l.innerHTML = L.html; progRefresh(); } } catch (e) { } }
  const b = $("#syncdot"); if (b) { b.textContent = "synced"; b.className = "syncdot ok"; }
}
function syncNow() {
  if (!SYNC_ON || syncBusy) return;
  syncBusy = true;
  fetch("/api/sync", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(syncState()) })
    .then(r => r.ok ? r.json() : null).then(syncApply).catch(() => { const b = $("#syncdot"); if (b) { b.textContent = "offline"; b.className = "syncdot"; } })
    .finally(() => { syncBusy = false; });
}
function syncSoon() { if (!SYNC_ON) return; clearTimeout(syncTimer); syncTimer = setTimeout(syncNow, 1500); }
if (SYNC_ON) {
  const _set = store.set.bind(store);
  store.set = function (k, v) { _set(k, v); if (SYNC_KEYS.indexOf(k) >= 0) syncSoon(); };
  setTimeout(syncNow, 800);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") syncNow(); });
}
const ROUTES = {
  sync: p => viewSync(p[1]),
  "": () => viewDashboard(),
  unit: p => viewUnit(p[1]),
  topic: (p, q) => viewTopic(p[1], q),
  pyq: (p, q) => { if (p[1] && P[p[1]]) { const h = parentOf(P[p[1]]) || P[p[1]]; PSEL = h.id; q = Object.assign({}, q || {}); if (!q.unit) q.unit = pyqUnit(h); } return viewPyq(q); },
  numericals: (p, q) => viewNumericals(q),
  tests: () => viewTests(),
  test: p => viewTest(p[1]),
  revise: p => COURSE.revisionUrl ? goRevision(p[1]) : viewQuick(p[1]),
  quick: p => COURSE.revisionUrl ? goRevision(p[1]) : viewQuick(p[1]),
  oneshot: () => COURSE.mergeRevision ? viewQuick() : viewOneshot(),
  draw: () => viewDraw(),
  resources: () => viewResources(),
  search: (p, q) => viewSearch(q),
  bookmarks: () => viewBookmarks(),
  selftest: () => viewSelftest(),
  mocks: p => viewMocks(p[1])
};
function mathHtml(h) {   // KaTeX on an HTML string whose only $ signs are math (mock papers)
  return String(h).replace(/\$\$([\s\S]+?)\$\$/g, (m, t) => '<span class="math-d">' + tex(t.trim(), true) + "</span>").replace(/\$([^$\n]+?)\$/g, (m, t) => tex(t.trim(), false));
}
function exactPaper(no, spec) {   // a mock built from real past questions (exact values) with the site's own verified solutions; spec item = [unit, id, id, ...]
  const M = window.MOCKS || {};
  const lab = (p, k) => { const m = /\(([a-z])\)/i.exec((p && p.label) || ""); return "(" + (m ? m[1].toLowerCase() : "abcdefgh"[k]) + ")"; };
  const prt = (id, k) => { if (/^T:/.test(id)) { const t = id.split(":"); return mathHtml(((M.theory || {})[t[1]] || [])[+t[2]] || "").replace('<span class="pl">(a)</span>', '<span class="pl">' + "(" + "abcdefgh"[k] + ")" + '</span>'); } const p = P[id]; if (!p) return ""; return (p.or ? '<p style="text-align:center;font-weight:bold;margin:2px 0">OR</p>' : "") + '<div class="part"><div class="pq"><span class="pl">' + lab(p, k) + '</span><div class="ptxt">' + fmt(p.text) + '<div class="rel"><b>' + esc(pyqName(p)) + ', exact values.</b>' + ((M.weights || {})[id] ? " Weight: " + esc(M.weights[id]) : "") + "</div>" + qfigHtml(p) + '</div><span class="pm">' + esc(String(p.marks || 7)) + '</span></div><details class="sol"><summary>Show solution</summary><div class="sbody">' + pyqSolution(p) + "</div></details></div>"; };
  const intro = M.intro ? M.intro.map(x => "<li>" + x + "</li>").join("") : "<li>3 questions, 14 marks each: (a) theory 7 + (b) numerical 7.</li><li>Every part shows its <b>weight</b> (how many times that question or type has been asked). Spend time in proportion.</li><li>Every numerical is a real April 2025 / MST / assignment question with its original values, so if it repeats the numbers will match.</li>";
  return '<div class="paper"><div class="hd"><div class="u">SHRI G. S. INSTITUTE OF TECHNOLOGY AND SCIENCE, INDORE</div><div>B.Tech. VII Semester (Mechanical Engineering) End Semester Examination: ' + esc(((M.labels || {})[no]) || ("MOCK " + no)) + '</div><div class="c">' + esc(COURSE.code + " " + String(COURSE.title).toUpperCase()) + '</div></div><div class="meta"><span>Time: ' + esc(((M.time || {})[no]) || "3 Hours") + '</span><span>Max. Marks: ' + esc(((M.max || {})[no]) || "70") + '</span></div><ol class="ins"><li><b>This mock:</b> ' + esc(((M.purpose || {})[no]) || "") + "</li>" + intro + "</ol>" +
    spec.map((q, i) => '<section class="qn"><h3>Q.' + (i + 1) + ' <span class="un">(Unit ' + q[0] + ")</span></h3>" + q.slice(1).map((id, k) => prt(id, k)).join("") + "</section>").join("") + '<div class="end">*** END OF PAPER ***</div></div>';
}

function viewMocks(n) {   // window.MOCKS (data/mocks.js): exam-style mock papers rendered inside the app
  const M = window.MOCKS;
  if (!M) return viewDashboard();
  const EX = M.exact || {};
  const m = (M["p" + n] || EX[n]) ? n : "1";
  const btn = (h, t, on) => '<a class="btn sm' + (on ? " primary" : "") + '" href="' + h + '">' + t + "</a>";
  const tog = o => "document.querySelectorAll('.mockpage details.sol').forEach(function(d){d.open=" + o + "})";
  return { title: "Mock papers", html: '<style>' + M.css + '</style><div class="page mockpage"><div class="mbar">' +  Object.keys(EX).sort().map(k => btn("#/mocks/" + k, ((M.labels || {})[k]) || ("Mock " + k + " (top weight)"), m === k)).join("") + (EX[m] ? EX[m].map((q, i) => '<a class="btn sm qchip" href="#" onclick="var q=document.querySelectorAll(\'.mockpage .qn\')[' + i + '];if(q)q.scrollIntoView({behavior:\'smooth\',block:\'start\'});return false;">Q' + (i + 1) + '</a>').join("") : "") + '<span style="flex:1"></span><button type="button" class="btn sm" onclick="' + tog(true) + '">Show all solutions</button><button type="button" class="btn sm" onclick="' + tog(false) + '">Hide all</button></div>' + (EX[m] ? exactPaper(m, EX[m]) : mathHtml(M["p" + m])) + "</div>" };
}

function curUnitId(r) {
  const p = r.parts;
  if (p[0] === "topic" && T[p[1]]) return T[p[1]].unit;
  if ((p[0] === "unit" || p[0] === "revise") && UBY[p[1]]) return p[1];
  if (p[0] === "test") { const m = /^unit-(.+)$/.exec(p[1] || ""); if (m) return m[1]; }
  return null;
}

function renderSide() {
  const r = CUR, p = r.parts, cu = curUnitId(r), open = store.get("sideopen", {});
  const nav = [["#/", "Dashboard", p.length === 0], ["#/search", "Search", p[0] === "search"], ["#/pyq", "Past questions", p[0] === "pyq" && PF.src !== "asmt"]].concat(window.MOCKS ? [["#/mocks", "Mock papers", p[0] === "mocks"]] : []).concat(arr(COURSE.navLinks).map(l => [l.url, esc(l.label), false])).concat((PYQS.some(isAsmt) || COURSE.oneshot) ? [["#/oneshot", "One-shot", p[0] === "oneshot"], ["#/quick", "Quick revise", p[0] === "quick"]].concat(PYQS.some(isAsmt) ? [["#/pyq?src=asmt", "Assignment", p[0] === "pyq" && PF.src === "asmt"]] : []) : []).concat([["#/numericals", "Numericals", p[0] === "numericals"], ["#/tests", "Tests", p[0] === "tests" || p[0] === "test"], ["#/revise", "Rapid revision", p[0] === "revise"], ["#/resources", "Resources", p[0] === "resources"], ["#/bookmarks", "Bookmarks", p[0] === "bookmarks"]]);
  if (COURSE.mergeRevision) { for (let i = nav.length - 1; i >= 0; i--) if (["#/oneshot", "#/revise", "#/quick"].indexOf(nav[i][0]) >= 0) nav.splice(i, 1); nav.splice(3, 0, ["#/quick", "Revise (quick + rapid + one-shot)", p[0] === "quick" || p[0] === "revise" || p[0] === "oneshot"]); }   // mergeRevision: one revision page
  const RV = COURSE.revisionUrl;
  if (RV) { for (let i = nav.length - 1; i >= 0; i--) { if (nav[i][0] === "#/revise") nav.splice(i, 1); else if (nav[i][0] === "#/quick") nav[i] = [RV, "Revision scroll", false]; } }
  $("#side").innerHTML = '<div class="brand"><a href="#/"><strong>' + esc(COURSE.code) + "</strong><span>" + esc(COURSE.title) + '</span></a><button type="button" class="btn icon side-x" data-act="nav-close" aria-label="Close course menu">&times;</button></div><nav aria-label="Main"><ul class="navlist">' +
    nav.map(n => '<li><a href="' + n[0] + '"' + (n[2] ? ' aria-current="page"' : "") + ">" + n[1] + "</a></li>").join("") + '</ul></nav><h2>Course</h2><nav aria-label="Units and topics">' +
    UL.map(u => {
      const isOpen = open[u.id] != null ? open[u.id] : u.id === cu;
      const up = u.data ? unitProg(u) : null;
      return '<div class="su"><div class="su-h"><a href="#/unit/' + u.id + '"' + (p[0] === "unit" && p[1] === u.id ? ' aria-current="page"' : "") + '><span class="su-title">Unit ' + u.no + ": " + esc(u.title) + '</span><span class="su-n">' + (up ? up.topicsDone + "/" + u.topics.length : "soon") + '</span></a><button type="button" class="chev" data-act="side-unit" data-u="' + u.id + '" aria-expanded="' + isOpen + '" aria-label="Topics of unit ' + u.no + '"><span class="chev-i" aria-hidden="true">▸</span></button></div>' +
        (u.data ? '<ul class="stopics"' + (isOpen ? "" : " hidden") + ">" + u.topics.map(t => '<li class="stopic"><a href="' + topicHref(t.id) + '"' + (p[0] === "topic" && p[1] === t.id ? ' aria-current="page"' : "") + ">" + tickHtml(topicProg(t).pct) + '<span class="t">' + esc(plain(t.title)) + "</span></a></li>").join("") + "</ul>" : '<div class="building"' + (isOpen ? "" : " hidden") + ">Being built</div>") + "</div>";
    }).join("") + "</nav>";
}

const ICON = {
  home: '<path d="M3 11.5 12 4l9 7.5"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
  units: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  pyq: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
  tests: '<path d="M9 4h6v3H9z"/><path d="M7 5H5v16h14V5h-2"/><path d="m8.5 14 2.2 2.2L15.5 11"/>',
  revise: '<path d="M13 3 5 14h6l-1 7 8-11h-6z"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>'
};
ICON.map = ICON.map || '<circle cx="12" cy="12" r="3"/><circle cx="4" cy="5" r="2"/><circle cx="20" cy="5" r="2"/><circle cx="4" cy="19" r="2"/><circle cx="20" cy="19" r="2"/><path d="M6 6l4 4M18 6l-4 4M6 18l4-4M18 18l-4-4"/>';
const svgIcon = k => '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + ICON[k] + "</svg>";
function themeBtn(dark) {
  return '<button type="button" class="btn sm theme" data-act="theme" aria-pressed="' + dark + '" aria-label="' + (dark ? "Switch to light mode" : "Switch to dark mode") + '"><span class="t-long">' + (dark ? "Light mode" : "Dark mode") + '</span><span class="t-short" aria-hidden="true">' + (dark ? "&#9788;" : "&#9790;") + "</span></button>";
}
function renderTop() {
  const dark = document.documentElement.getAttribute("data-theme") === "dark";
  $("#top").innerHTML = '<button type="button" class="btn icon menu" data-act="nav-toggle" aria-label="Open course menu" aria-expanded="false">&#9776;</button><div class="crumb"><a class="crumb-code" href="#/">' + esc(COURSE.code) + '</a> <span id="crumb-t"></span></div><nav class="utabs" aria-label="Units">' + UL.map(u => '<a href="#/unit/' + u.id + '" data-ut="' + u.id + '" title="' + esc(u.title) + '">U' + u.no + "</a>").join("") + '</nav><span class="top-prog" id="top-prog" hidden></span>' +
    '<form role="search" data-act="top-search"><label class="vh" for="topq">Search the course</label><input id="topq" type="search" placeholder="Search" autocomplete="off"></form>' +
    '<a class="btn icon search-ic" href="#/search" aria-label="Search the course">' + svgIcon("search") + "</a>" + themeBtn(dark);
  syncThemeColor();
}
function syncThemeColor() {
  const m = $('meta[name="theme-color"]');
  if (m) m.setAttribute("content", document.documentElement.getAttribute("data-theme") === "dark" ? "#0a101b" : "#12244a");
}
function updateTop(v) {
  const ct = $("#crumb-t"), tp = $("#top-prog"), cu = curUnitId(CUR);
  if (ct) ct.textContent = v.title || "";
  $$(".utabs a").forEach(a => { if (a.dataset.ut === cu) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  document.body.classList.toggle("on-topic", !!v.topic);
  document.body.classList.toggle("on-pyq", (CUR.parts || [])[0] === "pyq");
  if (tp) {
    if (v.topic) { const p = topicProg(v.topic); tp.hidden = false; tp.textContent = p.pct + "%"; tp.setAttribute("aria-label", "Topic progress " + p.pct + " percent"); } else tp.hidden = true;
  }
}
function renderTabbar() {
  const tb = $("#tabbar");
  if (!tb) return;
  const p = CUR.parts, k = p[0] || "";
  const tab = [["home", "Home", "#/", k === ""], ["units", "Units", null, k === "unit" || k === "topic"], ["pyq", "Past Qs", "#/pyq", k === "pyq" && PF.src !== "asmt"], ["revise", COURSE.revisionUrl ? "Revision" : (COURSE.mergeRevision ? "Revise" : "Quick"), COURSE.revisionUrl ? COURSE.revisionUrl + (curUnitId(CUR) ? "#" + curUnitId(CUR) : "") : "#/quick" + (curUnitId(CUR) ? "/" + curUnitId(CUR) : ""), k === "quick"], PYQS.some(isAsmt) ? ["pyq", "Assignment", "#/pyq?src=asmt", k === "pyq" && PF.src === "asmt"] : COURSE.oneshot ? ["map", "One-shot", "#/oneshot", k === "oneshot"] : ["map", "Draw", "#/draw", k === "draw"]];
  if (PYQS.some(isAsmt)) tab.splice(4, 0, ["map", "One-shot", "#/oneshot", k === "oneshot"]);
  if (window.MOCKS) tab[tab.length - 1] = ["map", "Mock", "#/mocks", k === "mocks"];   // mocksUrl: Mock replaces the last quick tab
  tb.innerHTML = tab.map(x => x[2]
    ? '<a href="' + x[2] + '"' + (x[3] ? ' aria-current="page"' : "") + ">" + svgIcon(x[0]) + "<span>" + x[1] + "</span></a>"
    : '<button type="button" data-act="nav-toggle" aria-expanded="false" aria-controls="side"' + (x[3] ? ' class="on"' : "") + ">" + svgIcon(x[0]) + "<span>" + x[1] + "</span></button>").join("");
}

function clearTimers() { timers.forEach(clearInterval); timers = []; }
function startTimers(kinds) {
  if (SELF) return;
  arr(kinds).forEach(k => {
    if (k[0] === "cd") timers.push(setInterval(() => { const c = cdInfo(); $$("[data-cd]").forEach(e => { e.textContent = c.big; }); }, 30000));
    if (k[0] === "timer") timers.push(setInterval(tickTest, 1000));
  });
}
function tickTest() {
  const el = $("[data-timer]");
  if (!el) return;
  const left = +el.dataset.end - Date.now();
  el.textContent = fmtClock(left);
  el.classList.toggle("low", left < 60000);
  if (left <= 0) { finishTest(el.dataset.t); renderRoute(); }
}

function renderRoute(raw, opt) {
  opt = opt || {};
  const r = parseHash(raw);
  const prevPath = CUR.parts.join("/");
  CUR = r;
  clearTimers();
  stopWatch();
  let v;
  try {
    const f = ROUTES[r.parts[0] || ""];
    v = f ? f(r.parts, r.q) : viewNotFound(r);
  } catch (e) {
    ERRORS.push(String(e && e.stack || e));
    v = { title: "Error", html: '<div class="page"><div class="card"><h1>This page failed to render</h1><pre style="white-space:pre-wrap">' + esc(e && e.stack || e) + "</pre></div></div>", failed: String(e && e.stack || e) };
  }
  const main = $("#main");
  main.innerHTML = v.html;
  document.title = (v.title ? v.title + " | " : "") + COURSE.code;
  updateTop(v);
  renderTabbar();
  renderSide();
  hydrate(main);
  closeNav();
  if (!opt.self) {
    startTimers(v.timers);
    if (v.after && !opt.skipAfter) v.after();
    if (r.parts.join("/") !== prevPath || opt.fresh) {
      window.scrollTo(0, 0);
      if (v.scrollTo) { const el = $(v.scrollTo); if (el) el.scrollIntoView(); }
    }
    updateReadbar();
  } else if (v.after && !opt.skipAfter && r.parts[0] !== "selftest") v.after();
  return v;
}

function updateReadbar() {
  const b = $("#readbar span");
  if (!b) return;
  if (CUR.parts[0] !== "topic" && CUR.parts[0] !== "unit") { b.style.width = "0"; return; }
  const h = document.documentElement, max = h.scrollHeight - h.clientHeight;
  b.style.width = (max > 0 ? clamp(100 * h.scrollTop / max, 0, 100) : 0) + "%";
}

function closeNav() {
  const s = $("#side"), sc = $("#scrim");
  if (s) s.classList.remove("open");
  if (sc) sc.classList.remove("open");
  $$("[data-act=nav-toggle]").forEach(b => b.setAttribute("aria-expanded", "false"));
}

function openDrawer(title, body, foot) {
  const d = $("#drawer");
  lastFocus = document.activeElement;
  d.innerHTML = '<div class="drawer-h"><strong>' + esc(title) + '</strong><button type="button" class="btn sm" data-act="drawer-close">Close</button></div><div class="drawer-b">' + body + '</div><div class="drawer-f">' + (foot || "") + "</div>";
  d.hidden = false;
  d.setAttribute("aria-hidden", "false");
  const c = $("[data-act=drawer-close]", d);
  if (c && !SELF) c.focus();
}
function closeDrawer() {
  const d = $("#drawer");
  if (d.hidden) return;
  d.hidden = true;
  d.setAttribute("aria-hidden", "true");
  d.innerHTML = "";
  if (lastFocus && lastFocus.focus && !SELF) lastFocus.focus();
}
function pdfDrawer(key, page, nOverride) {
  const r = RES.pdfs[key];
  if (!r) { openDrawer("Document", '<p class="muted">This document is not in the library.</p>'); return; }
  const driveView = r.id ? "https://drive.google.com/file/d/" + r.id + "/view" : "";
  if (r.local) {
    const m = /\d+/.exec(page || "");
    const n = nOverride || (m ? +m[0] : 1);
    openDrawer(r.label, '<p class="small muted">Page ' + n + ". " + (r.note ? esc(r.note) : "") + '</p><img alt="' + esc(r.label) + ", page " + n + '" src="' + esc(asset(r.local + "p" + pad2(n) + ".jpg")) + '" data-pdfimg>' ,
      '<button type="button" class="btn sm" data-act="pdf-page" data-key="' + esc(key) + '" data-n="' + Math.max(1, n - 1) + '">Previous page</button><button type="button" class="btn sm" data-act="pdf-page" data-key="' + esc(key) + '" data-n="' + (n + 1) + '">Next page</button>' + (driveView ? '<a class="btn sm" href="' + esc(driveView) + '" target="_blank" rel="noopener noreferrer">Open full PDF in Drive</a>' : ""));
    return;
  }
  const src = "https://drive.google.com/file/d/" + r.id + "/preview";
  openDrawer(r.label, (page ? '<p class="tip"><b>Go to ' + esc(page) + ".</b> " + (r.note ? esc(r.note) + ". " : "") + "The viewer cannot jump pages, so scroll or type the number.</p>" : r.note ? '<p class="small muted">' + esc(r.note) + "</p>" : "") +
    '<iframe title="' + esc(r.label) + '" ' + (SELF ? 'data-src="' : 'src="') + esc(src) + '" allow="autoplay" loading="lazy"></iframe>', '<a class="btn sm" href="' + esc(driveView) + '" target="_blank" rel="noopener noreferrer">Open in a new tab</a>');
}

let LB = { list: [], i: 0 };
function lbEntry(p) {
  if (p.type === "gal") {
    const it = p.item;
    return { vis: '<div class="lb-fig"><img src="' + esc(asset(it.file || "")) + '" alt="' + esc(it.alt) + '"></div>', title: fmt(it.caption || it.alt), explain: "", extra: '<p class="lb-concept muted small">' + fmt(p.concept.concept) + "</p>" + creditLine(it.credit) + moreImages(p.concept) };
  }
  const g = p.fig;
  const vis = g.kind === "svg" ? '<div class="lb-fig svgfig" role="img" aria-label="' + esc(g.alt) + '">' + String(g.svg || "") + "</div>" : '<div class="lb-fig"><img src="' + esc(asset(g.src || "")) + '" alt="' + esc(g.alt) + '"></div>';
  return { vis, title: fmt(g.caption || g.alt), explain: arr(g.explain).length ? ol(g.explain) : "", extra: gapNote(g) + sourceReveal(g.source) };
}
function renderLb() {
  const lb = $("#lightbox"), n = LB.list.length, i = LB.i, e = lbEntry(LB.list[i]);
  lb.innerHTML = '<div class="lb"><div class="lb-h"><span class="lb-count" aria-live="polite">Picture ' + (i + 1) + " of " + n + '</span><button type="button" class="btn" data-act="lb-close">Close</button></div>' +
    '<div class="lb-stage">' + e.vis + (n > 1 ? '<button type="button" class="lb-nav prev" data-act="lb-prev" aria-label="Previous picture"' + (i === 0 ? " disabled" : "") + '>&#8249;</button><button type="button" class="lb-nav next" data-act="lb-next" aria-label="Next picture"' + (i === n - 1 ? " disabled" : "") + ">&#8250;</button>" : "") + "</div>" +
    '<div class="lb-info"><h2>' + e.title + "</h2>" + e.explain + e.extra + "</div></div>";
}
function openPictures(list, i) {
  const lb = $("#lightbox");
  lastFocus = document.activeElement;
  LB = { list, i: clamp(i, 0, list.length - 1) };
  renderLb();
  lb.hidden = false;
  lb.setAttribute("aria-hidden", "false");
  document.body.classList.add("lb-open");
  const c = $("[data-act=lb-close]", lb);
  if (c && !SELF) c.focus();
}
function lbStep(d) {
  const j = LB.i + d;
  if (j < 0 || j >= LB.list.length) return;
  LB.i = j;
  renderLb();
  const lb = $("#lightbox");
  const nb = $(d > 0 ? "[data-act=lb-next]" : "[data-act=lb-prev]", lb) || $("[data-act=lb-close]", lb);
  if (nb && !SELF) nb.focus();
}
function openFigure(id) {
  const f = FIGS[id], lb = $("#lightbox");
  if (!f) {
    lastFocus = document.activeElement;
    LB = { list: [], i: 0 };
    lb.innerHTML = '<div class="lb"><div class="lb-h"><h2>Figure not available</h2><button type="button" class="btn" data-act="lb-close">Close</button></div><div class="gap"><b>Source gap</b>Figure ' + esc(id) + " is not in the site yet.</div></div>";
    lb.hidden = false;
    lb.setAttribute("aria-hidden", "false");
    document.body.classList.add("lb-open");
    const c = $("[data-act=lb-close]", lb);
    if (c && !SELF) c.focus();
    return;
  }
  const list = f.topic ? topicPictures(f.topic) : [{ type: "fig", fig: f.fig }];
  const i = list.findIndex(p => p.type === "fig" && p.fig.id === id);
  openPictures(list, i < 0 ? 0 : i);
}
function closeLightbox() {
  const lb = $("#lightbox");
  if (lb.hidden) return;
  lb.hidden = true;
  lb.setAttribute("aria-hidden", "true");
  lb.innerHTML = "";
  document.body.classList.remove("lb-open");
  if (lastFocus && lastFocus.focus && !SELF) lastFocus.focus();
}

const UIT = {}, WATCH = {};
let IO = null, toastTimer = 0;
function showToast(msg) {
  if (SELF) return;
  let el = $("#toast");
  if (!el) { el = document.createElement("div"); el.id = "toast"; el.className = "toast"; el.setAttribute("role", "status"); document.body.appendChild(el); }
  el.textContent = msg;
  el.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("on"), 2600);
}
function updateSecUi(tid) {
  const t = T[tid];
  if (!t) return;
  const tp = topicProg(t);
  $$('[data-topic-prog="' + tid + '"]').forEach(el => { el.innerHTML = pbar(tp.pct, tp.done + " of " + tp.total + " sections read"); });
  const td = $('[data-act="topic-done"][data-t="' + tid + '"]');
  if (td) { const on = tp.pct === 100; td.setAttribute("aria-pressed", on); td.textContent = on ? CHECK + " Topic complete (tap to undo)" : "Mark topic complete"; }
  $$('[data-rpct="' + tid + '"]').forEach(e => { e.textContent = tp.pct + "%"; });
  const row = $("#row-" + tid), tk = row && $("summary .tick", row);
  if (tk) tk.outerHTML = tickHtml(tp.pct);
  const u = UBY[t.unit], up = $(".uprog");
  if (u && up) { const p = unitProg(u); up.innerHTML = pbar(p.pct, p.topicsDone + " of " + u.topics.length + " topics complete"); }
  renderSide();
}
function stopWatch() { if (IO) { IO.disconnect(); IO = null; } Object.keys(WATCH).forEach(k => delete WATCH[k]); }
function markSeen(t, k, keys) {
  const all = progAll(), pg = all[t.id] = all[t.id] || {};
  let changed = false;
  if (!pg[k]) { pg[k] = 1; changed = true; }
  if (!pg.done && keys.every(x => pg[x])) { pg.done = 1; changed = true; logAct("Completed " + plain(t.title), topicHref(t.id)); showToast("Topic complete"); }
  if (!changed) return;
  store.set("prog", all);
  clearTimeout(UIT[t.id]);
  UIT[t.id] = setTimeout(() => updateSecUi(t.id), 250);
}
function watchSections(t, keys, root) {
  if (SELF || store.silent || !("IntersectionObserver" in window)) return;
  const pg = progAll()[t.id] || {};
  if (!pg.done && keys.every(x => pg[x])) markSeen(t, keys[0], keys);
  WATCH[t.id] = keys;
  if (!IO) {
    const inset = ($("#top") || {}).offsetHeight || 0;
    IO = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        IO.unobserve(en.target);
        const body = en.target.closest("[data-topic-body]"), tt = body && T[body.dataset.t];
        if (tt) markSeen(tt, en.target.dataset.end, WATCH[tt.id] || []);
      });
    }, { rootMargin: "-" + inset + "px 0px 0px 0px", threshold: 0 });
  }
  $$(".sec-end", root).forEach(el => { if (!pg[el.dataset.end]) IO.observe(el); });
}
function syncSolBtns() {
  $$("[data-act=sol-all]").forEach(b => {
    const scope = $(b.dataset.scope);
    const ds = scope ? $$("details.solve, details.qa", scope) : [];
    const open = ds.length > 0 && ds.every(d => d.open);
    b.dataset.open = open ? 1 : 0;
    b.textContent = (open ? "Hide all " : "Show all ") + b.dataset.what;
  });
}
function toggleSolutions(btn) {
  const scope = $(btn.dataset.scope);
  if (!scope) return;
  const ds = $$("details.solve, details.qa", scope);
  const open = !(ds.length > 0 && ds.every(d => d.open));
  if (open) {
    $$("details.pyq.mini", scope).forEach(d => { d.open = true; });
    hydrate(scope, true);
  }
  $$("details.solve, details.qa", scope).forEach(d => { d.open = open; });
  syncSolBtns();
}

function onViewSwitch(tid, v) {
  const m = store.get("tview", {}) || {};
  m[tid] = v;
  store.set("tview", m);
  refreshRow(tid);
  const r = $("#row-" + tid);
  if (r) r.scrollIntoView();
}
function jumpTo(tid, s) {
  let e = $("#sec-" + tid + "-" + s);
  if (!e && s === "H") { onViewSwitch(tid, "full"); e = $("#sec-" + tid + "-H"); }
  if (!e) return;
  e.scrollIntoView();
  const h = $("h2", e);
  if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
}
function updatePyqUi(id) {
  const st = pyqStatus(id), s = pyqState(id);
  $$('[data-st="' + id + '"]').forEach(b => { b.className = "badge st-" + st; b.textContent = pyqStatusLabel(st); });
  $$('[data-act="pyq-attempted"][data-id="' + id + '"]').forEach(b => { b.setAttribute("aria-pressed", !!s.attempted); b.textContent = s.attempted ? "Attempted" : "Mark attempted"; });
  $$('[data-act="pyq-done"][data-id="' + id + '"]').forEach(b => { b.setAttribute("aria-pressed", !!s.done); if (b.classList.contains("qtick")) b.innerHTML = s.done ? "&#10003;" : ""; else b.textContent = s.done ? "Done" : "Mark done"; });
  $$('details.qc[data-pyq="' + id + '"], .qrow[data-pyq="' + id + '"]').forEach(d => d.classList.toggle("is-done", !!s.done));
  const l = $("#pyq-list"); if (l && (PYQS.some(x => masterOf(x) === P[id]) || exGroup(P[id]).length > 1)) { const L = pyqListHtml(); l.innerHTML = L.html; }
  progRefresh();
}
function onMcq(el) {
  const m = MCQ[el.dataset.q];
  const wrap = el.closest(".mcq");
  if (!m || !wrap || wrap.dataset.done) return;
  wrap.dataset.done = "1";
  const i = +el.dataset.i, ans = m.q.answer, ok = i === ans;
  wrap.dataset.ok = ok ? "1" : "0";
  $$(".opt", wrap).forEach((b, k) => {
    b.disabled = true;
    b.classList.toggle("right", k === ans);
    b.classList.toggle("wrong", k === i && !ok);
    const why = arr(m.q.why)[k];
    if (why) b.lastElementChild.insertAdjacentHTML("beforeend", '<span class="why">' + (k === ans ? "Why this is right: " : "Why not: ") + fmt(why) + "</span>");
  });
  $(".fb", wrap).innerHTML = ok ? "<b>Correct.</b>" : "<b>Not quite.</b> The right answer is " + "ABCD"[ans] + ".";
  const sc = $('[data-mcqscore="' + m.topic.id + '"]');
  if (sc) {
    const all = $$(".mcq", sc.parentNode), good = all.filter(x => x.dataset.ok === "1").length, done = all.filter(x => x.dataset.done).length;
    sc.textContent = "Score: " + good + " of " + sc.dataset.n + " correct (" + done + " answered).";
  }
}

function draftOf(id) { return store.get("testdraft:" + id, null); }
function saveDraft(id, d) { store.set("testdraft:" + id, d); }
function refreshTq(id, key) {
  const def = findTest(id), d = draftOf(id);
  if (!def || !d) return;
  const idx = def.items.findIndex(i => i.key === key);
  const old = $('.tq[data-k="' + key + '"]');
  if (idx < 0 || !old) return;
  const tmp = document.createElement("div");
  tmp.innerHTML = tqHtml(def, def.items[idx], idx, (d.a || {})[key]);
  old.replaceWith(tmp.firstElementChild);
  const p = $("[data-tprog]");
  if (p) p.textContent = attemptedCount(def, d) + " of " + def.items.length + " attempted";
}
function tState(id, key, patch) {
  const d = draftOf(id);
  if (!d) return null;
  d.a = d.a || {};
  d.a[key] = Object.assign({}, d.a[key] || {}, patch);
  saveDraft(id, d);
  return d;
}
function curTestId() { return CUR.parts[0] === "test" ? CUR.parts[1] : null; }

const CLICK = {
  skip() { $("#main").focus(); },
  "nav-toggle"() {
    const s = $("#side"), open = !s.classList.contains("open");
    s.classList.toggle("open", open);
    $("#scrim").classList.toggle("open", open);
    $$("[data-act=nav-toggle]").forEach(b => b.setAttribute("aria-expanded", open));
  },
  "nav-close": closeNav,
  theme() {
    const dark = document.documentElement.getAttribute("data-theme") !== "dark";
    document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
    store.set("theme", dark ? "dark" : "light");
    const b = $("[data-act=theme]");
    if (b) b.outerHTML = themeBtn(dark);
    syncThemeColor();
  },
  "side-unit"(el) {
    const o = store.get("sideopen", {}), cu = curUnitId(CUR);
    const cur = o[el.dataset.u] != null ? o[el.dataset.u] : el.dataset.u === cu;
    o[el.dataset.u] = !cur;
    store.set("sideopen", o);
    renderSide();
  },
  view(el) { onViewSwitch(el.dataset.t, el.dataset.v); },
  jump(el) { jumpTo(el.dataset.t, el.dataset.s); },
  "u-open-all"() { setAllRows(true); },
  "u-close-all"() { setAllRows(false); },
  "pf-chip"(el) { const k = el.dataset.k, v = el.dataset.v; if (k === "rep" || k === "rv" || k === "grp") PF[k] = PF[k] === v ? "" : v; else { const cur = PF[k] ? String(PF[k]).split("|") : [], i = cur.indexOf(v); if (i >= 0) cur.splice(i, 1); else cur.push(v); PF[k] = cur.join("|"); } if (k === "unit") PF.topic = ""; pyqRefresh(); },
  "topic-done"(el) {
    const all = progAll(), tid = el.dataset.t, t = T[tid];
    if (!t) return;
    if (topicProg(t).pct === 100) delete all[tid];
    else {
      const pg = all[tid] = all[tid] || {};
      $$(".sec-end", el.closest("[data-topic-body]") || document).forEach(x => { pg[x.dataset.end] = 1; });
      pg.done = 1;
      logAct("Completed " + plain(t.title), topicHref(tid));
    }
    store.set("prog", all);
    updateSecUi(tid);
  },
  "sol-all": toggleSolutions,
  bm(el) {
    const k = el.dataset.k, bm = store.get("bm", {});
    bm[k] = !bm[k];
    if (!bm[k]) delete bm[k];
    store.set("bm", bm);
    $$('[data-act="bm"][data-k="' + k + '"]').forEach(b => { b.setAttribute("aria-pressed", !!bm[k]); b.textContent = bm[k] ? "Bookmarked" : "Bookmark"; });
    if (CUR.parts[0] === "bookmarks") renderRoute(null, { fresh: false });
  },
  "fig-open"(el) { openFigure(el.dataset.id); },
  "pic-open"(el) { const t = T[el.dataset.t]; if (t) openPictures(topicPictures(t), +el.dataset.i); },
  "lb-prev"() { lbStep(-1); },
  "lb-next"() { lbStep(1); },
  "lb-close": closeLightbox,
  "drawer-close": closeDrawer,
  pdf(el) { pdfDrawer(el.dataset.key, el.dataset.page); },
  "pdf-page"(el) { pdfDrawer(el.dataset.key, "", +el.dataset.n); },
  mcq: onMcq,
  solved(el) {
    const s = store.get("solved", {}), id = el.dataset.id;
    s[id] = !s[id];
    if (!s[id]) delete s[id];
    store.set("solved", s);
    $$('[data-act="solved"][data-id="' + id + '"]').forEach(b => { b.setAttribute("aria-pressed", !!s[id]); b.textContent = s[id] ? "Marked as solved" : "Mark as solved"; });
    if (CUR.parts[0] === "numericals") { const c = $("#num-count"); if (c) numRefresh(); }
  },
  "pyq-attempted"(el) { const id = el.dataset.id; savePyq(id, { attempted: !pyqState(id).attempted }); if (pyqState(id).attempted) logAct("Attempted " + pyqName(P[id]), pyqHref(id)); updatePyqUi(id); },
  "sync-copy"(el) { const l = el.dataset.link, m = $("#sync-msg"); try { navigator.clipboard.writeText(l).then(() => { if (m) m.textContent = "Copied. Paste it on the other device."; }, () => { if (m) m.textContent = l; }); } catch (e) { if (m) m.textContent = l; } },
  "pyq-review"(el) { const id = el.dataset.id; savePyq(id, { review: !pyqState(id).review }); const on = pyqState(id).review; $$('[data-act="pyq-review"][data-id="' + id + '"]').forEach(b => { b.setAttribute("aria-pressed", String(on)); b.innerHTML = on ? "&#9873; In review" : "&#9873; Mark for review"; }); const l = $("#pyq-list"); if (l) { const L = pyqListHtml(); l.innerHTML = L.html; } },
  "ai-ask"(el) {
    const id = el.dataset.id, box = el.closest(".askai"), out = $(".ai-out", box), t = aiPrompt(id);
    out.innerHTML = '<p class="small muted">Thinking (about 10 s)...</p>'; el.disabled = true;
    fetch(AI_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ prompt: t }) })
      .then(r => r.json()).then(j => { out.innerHTML = j.answer ? '<div class="ai-ans">' + fmt(j.answer).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\n/g, "<br>") + "</div>" : '<p class="small">Error: ' + esc(j.error || "no answer") + "</p>"; })
      .catch(() => { out.innerHTML = '<p class="small">The local AI server is not running. On the laptop run <code>python tools/ask_server.py</code>, or use the ChatGPT button.</p>'; })
      .finally(() => { el.disabled = false; });
  },
  "ai-gpt"(el) { const t = aiPrompt(el.dataset.id); window.open("https://chatgpt.com/?q=" + encodeURIComponent(t), "_blank", "noopener"); },
  "ai-copy"(el) { const t = aiPrompt(el.dataset.id), m = $(".ai-out", el.closest(".askai")); const done = () => { if (m) m.textContent = "Copied. Paste it in Gemini."; window.open("https://gemini.google.com/app", "_blank", "noopener"); }; try { navigator.clipboard.writeText(t).then(done, () => { if (m) m.textContent = t; }); } catch (e) { if (m) m.textContent = t; } },
  "mem-jump"(el) { const t = document.getElementById("mem-" + el.dataset.id); if (t) { if (t.tagName === "DETAILS") t.open = true; t.scrollIntoView({ behavior: "smooth", block: "start" }); } },
  "pq-open"(el) {
    const id = el.dataset.id; if (!id || !P[id]) return;
    const q = P[id], h = parentOf(q) || q;
    pqShow(h.id, h === q);
    if (h === q) return;
    const tr = $('.qrow[data-pyq="' + id + '"]'); if (tr) tr.classList.add("sel");
    const yr = (String(q.year).match(/\d{4}/) || [""])[0];
    setTimeout(() => {
      $$("#pyq-detail .hlstep").forEach(x => x.classList.remove("hlstep"));
      const li = $$("#pyq-detail .steps li").find(x => x.textContent.indexOf("Also asked as") >= 0 && x.textContent.indexOf(q.label) >= 0 && x.textContent.indexOf(yr) >= 0);
      const t = li || $("#pyq-detail .repbox") || $("#pyq-detail");
      if (li) li.classList.add("hlstep"); else if (t) t.classList.add("hlstep");
      if (t) t.scrollIntoView({ behavior: "smooth", block: "center" });
    }, 150);
  },
  "pf-more"(el) { const m = $(".pmore"); if (!m) return; m.hidden = !m.hidden; el.setAttribute("aria-expanded", String(!m.hidden)); },
  "pyq-done"(el, e) { if (e && el.closest("summary")) e.preventDefault(); const id = el.dataset.id; const on = !pyqState(id).done; const before = pyqListHtml(); savePyq(id, { done: on, attempted: on ? true : pyqState(id).attempted }); if (on) logAct("Finished " + pyqName(P[id]), pyqHref(id)); updatePyqUi(id);
    if (on && $("#pprog")) { const u = pyqUnit(P[id]), after = pyqListHtml(); if (unitAllDone(u)) { confetti(true); toast("Unit " + (UBY[u] ? UBY[u].no : "") + " past questions: all done!"); } else if (after.total && after.done === after.total && before.done < before.total) { confetti(false); toast("This list is done!"); } } },
  "pf-reset"() { pfFromQuery({}); renderRoute("/pyq", { fresh: false }); try { history.replaceState(null, "", "#/pyq"); } catch (e) { } },
  "t-start"(el) {
    const id = el.dataset.t;
    store.del("testres:" + id);
    saveDraft(id, { start: Date.now(), a: {} });
    renderRoute(null, { fresh: true });
  },
  "t-finish"(el) {
    const id = el.dataset.t, d = draftOf(id), def = findTest(id);
    if (!d || !def) return;
    const att = attemptedCount(def, d);
    if (att < def.items.length && !window.confirm("You have attempted " + att + " of " + def.items.length + " questions. Submit anyway?")) return;
    finishTest(id);
    renderRoute(null, { fresh: true });
  },
  "t-retake"(el) { store.del("testres:" + el.dataset.t); renderRoute(null, { fresh: true }); },
  "t-mcq"(el) { const id = curTestId(); if (!id) return; tState(id, el.dataset.k, { sel: +el.dataset.i }); refreshTq(id, el.dataset.k); },
  "t-reveal"(el) { const id = curTestId(), d = draftOf(id); if (!id || !d) return; const cur = ((d.a || {})[el.dataset.k] || {}).shown; tState(id, el.dataset.k, { shown: !cur }); refreshTq(id, el.dataset.k); const q = $('.tq[data-k="' + el.dataset.k + '"]'); if (q) hydrate(q); },
  "t-score"(el) { const id = curTestId(); if (!id) return; tState(id, el.dataset.k, { score: +el.dataset.v }); refreshTq(id, el.dataset.k); },
  print() { window.print(); }
};
const CHANGE = {
  "quick-unit"(el) { location.hash = "#/quick" + (el.value ? "/" + el.value : ""); },
  "hide-ans"(el) { try { localStorage.setItem((window.ME_PFX || "app:") + "hideAns", el.checked ? "1" : "0"); } catch (e) { } $$("details.solve").forEach(d => { d.open = !el.checked; }); const g = $("#ans-toggle input"); if (g) g.checked = el.checked; },
  pf(el) { PF[el.dataset.k] = el.value; if (el.dataset.k === "unit") { PF.topic = ""; location.hash = "#/pyq?" + PF_KEYS.filter(k => PF[k]).map(k => k + "=" + encodeURIComponent(PF[k])).join("&"); return; } pyqRefresh(); },
  nf(el) { NF[el.dataset.k.replace(/^nf-/, "")] = el.value; numRefresh(); },
  "pyq-tick"(el) {
    const id = el.dataset.id, i = +el.dataset.i, t = (pyqState(id).ticks || []).slice();
    const at = t.indexOf(i);
    if (el.checked && at < 0) t.push(i);
    if (!el.checked && at >= 0) t.splice(at, 1);
    savePyq(id, { ticks: t });
    const n = arr(P[id] && P[id].solution && P[id].solution.checklist).length;
    $$('[data-tickcount="' + id + '"]').forEach(x => { x.textContent = t.filter(k => k < n).length + " of " + n + " marking points covered"; });
  },
  "rev-tick"(el) {
    const k = "rev:" + el.dataset.u, t = store.get(k, []).slice(), i = +el.dataset.i, at = t.indexOf(i);
    if (el.checked && at < 0) t.push(i);
    if (!el.checked && at >= 0) t.splice(at, 1);
    store.set(k, t);
  }
};
const INPUT = {
  pf(el) { if (el.dataset.k === "q") { PF.q = el.value; pyqRefresh(); } },
  "pyq-text"(el) { const id = el.dataset.id; savePyq(id, { ans: el.value }); },
  "t-text"(el) { const id = curTestId(); if (!id) return; tState(id, el.dataset.k, { text: el.value }); const p = $("[data-tprog]"), d = draftOf(id), def = findTest(id); if (p && d && def) p.textContent = attemptedCount(def, d) + " of " + def.items.length + " attempted"; },
  "search-live"(el) {
    const out = $("#search-out");
    if (out) out.innerHTML = searchHtml(el.value);
    try { history.replaceState(null, "", "#/search?q=" + encodeURIComponent(el.value)); } catch (e) { }
  }
};
const SUBMIT = {
  "top-search"(el) { const v = $("input", el).value.trim(); location.hash = "#/search?q=" + encodeURIComponent(v); },
  "search-form"(el) { const v = $("input", el).value.trim(); location.hash = "#/search?q=" + encodeURIComponent(v); }
};

function bindEvents() {
  document.addEventListener("click", e => {
    const el = e.target.closest("[data-act]");
    if (!el) return;
    const f = CLICK[el.dataset.act];
    if (!f) return;
    if (el.tagName === "A" || el.dataset.act === "skip") e.preventDefault();
    f(el, e);
  });
  document.addEventListener("change", e => { const el = e.target.closest("[data-act]"); if (el && CHANGE[el.dataset.act]) CHANGE[el.dataset.act](el, e); });
  document.addEventListener("input", e => { const el = e.target.closest("[data-act]"); if (el && INPUT[el.dataset.act]) INPUT[el.dataset.act](el, e); });
  document.addEventListener("submit", e => { const el = e.target.closest("[data-act]"); if (el && SUBMIT[el.dataset.act]) { e.preventDefault(); SUBMIT[el.dataset.act](el, e); } });
  document.addEventListener("toggle", e => {
    const d = e.target;
    if (!d || !d.matches) return;
    if (d.matches("details.urow")) {
      if (d.classList.contains("mm")) { if (d.open) openMm(d); setOpen("mm-" + d.dataset.u, d.open); }
      else if (d.classList.contains("pq")) { if (d.open) fillPq(d); setOpen("pq-" + d.dataset.u, d.open); }
      else {
        if (d.open) { fillRow(d); if (!SELF && !store.silent) store.set("last", { topic: d.dataset.t, ts: Date.now() }); }
        setOpen(d.dataset.t, d.open);
      }
      return;
    }
    if (!d.open) return;
    if (d.matches("details[data-lz]")) hydrate(d);
    if (d.matches("details.yt") && !SELF) {
      const b = $(".yt-body", d);
      if (b && !b.firstChild) {
        const id = d.dataset.yt;
        b.innerHTML = '<iframe title="YouTube video player" src="https://www.youtube-nocookie.com/embed/' + esc(id) + '" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe><p class="small"><a href="https://www.youtube.com/watch?v=' + esc(id) + '" target="_blank" rel="noopener noreferrer">Open on YouTube</a> if the player does not load.</p>';
      }
    }
  }, true);
  document.addEventListener("error", e => {
    const t = e.target;
    if (t && t.matches && t.matches("[data-pdfimg]")) {
      t.replaceWith(Object.assign(document.createElement("p"), { className: "gap", textContent: "No more pages here. Use Previous page." }));
    }
  }, true);
  document.addEventListener("keydown", e => {
    const lbOpen = !$("#lightbox").hidden;
    if (lbOpen && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); lbStep(e.key === "ArrowRight" ? 1 : -1); return; }
    if (lbOpen && e.key === "Tab") {
      const f = $$("button:not([disabled]), a[href], summary", $("#lightbox"));
      if (f.length) {
        const first = f[0], last = f[f.length - 1];
        if (!$("#lightbox").contains(document.activeElement)) { e.preventDefault(); first.focus(); }
        else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
      return;
    }
    if (e.key !== "Escape") return;
    if (lbOpen) closeLightbox();
    else if (!$("#drawer").hidden) closeDrawer();
    else closeNav();
  });
  const lbEl = $("#lightbox");
  lbEl.addEventListener("click", e => { if (e.target.id === "lightbox") closeLightbox(); });
  let sw = null;
  lbEl.addEventListener("touchstart", e => {
    const vv = window.visualViewport;
    if (e.touches.length !== 1 || (vv && vv.scale > 1.05)) { sw = null; return; }
    sw = { x: e.touches[0].clientX, y: e.touches[0].clientY };
  }, { passive: true });
  lbEl.addEventListener("touchend", e => {
    if (!sw) return;
    const t = e.changedTouches[0], dx = t.clientX - sw.x, dy = t.clientY - sw.y;
    sw = null;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) lbStep(dx < 0 ? 1 : -1);
  }, { passive: true });
  document.addEventListener("load", e => {
    const t = e.target;
    if (t && t.tagName === "IMG" && t.dataset.guess && t.naturalWidth) {
      t.style.aspectRatio = t.naturalWidth + " / " + t.naturalHeight;
      t.setAttribute("width", t.naturalWidth);
      t.setAttribute("height", t.naturalHeight);
      delete t.dataset.guess;
    }
  }, true);
  window.addEventListener("hashchange", () => { try { closeLightbox(); } catch (e) { } document.body.classList.remove("lb-open"); renderRoute(); });
  let tick = false;
  window.addEventListener("scroll", () => { if (tick) return; tick = true; requestAnimationFrame(() => { tick = false; updateReadbar(); }); }, { passive: true });
}

function allRoutes() {
  const r = ["/", "/pyq", "/pyq?unit=" + (UL[0] ? UL[0].id : "") + "&rep=concept", "/numericals", "/tests", "/revise", "/revise/all", "/resources", "/search?q=" + encodeURIComponent(((TOPICS[0] && plain(TOPICS[0].title)) || "a").split(/\s+/)[0]), "/search?q=zzzqq", "/bookmarks"];
  UL.forEach(u => { r.push("/unit/" + u.id, "/revise/" + u.id, "/test/unit-" + u.id); });
  TOPICS.forEach(t => r.push("/topic/" + t.id, "/topic/" + t.id + "?v=full"));
  PYQS.forEach(p => r.push("/pyq/" + p.id));
  testDefs().forEach(d => r.push("/test/" + d.id));
  r.push("/topic/u9-t9", "/nonexistent");
  return uniq(r);
}
function countMain() {
  const m = $("#main");
  return { h2: $$("h2", m).length, katex: $$(".katex", m).length, figs: $$(".fig", m).length, details: $$("details", m).length, buttons: $$("button", m).length, links: $$("a", m).length, pyqs: $$(".pyq", m).length, chars: (m.innerText || "").length };
}
function validateMain(routePath) {
  const m = $("#main"), errs = [];
  const txt = m.innerText || "";
  if (txt.trim().length < 20) errs.push("empty page");
  const ke = $$(".katex-error", m);
  if (ke.length) errs.push(ke.length + " KaTeX error(s): " + (ke[0].getAttribute("title") || ke[0].textContent).slice(0, 80));
  if (DATA_UNDEF === null) DATA_UNDEF = (JSON.stringify([UNITS, COURSE, RES]).match(/undefined/g) || []).length;
  const un = txt.match(/\bundefined\b/g) || [];
  if (un.length > DATA_UNDEF) errs.push(un.length + " 'undefined' on page but only " + DATA_UNDEF + " in data");
  if (DATA_NAN === null) DATA_NAN = (JSON.stringify([UNITS, COURSE, RES]).match(/\bNaN\b/g) || []).length;
  const nan = txt.match(/\bNaN\b/g) || [];
  const bad = /\[object /.exec(txt) || (nan.length > DATA_NAN ? /\bNaN\b/.exec(txt) : null);
  if (bad) errs.push("leaked token '" + bad[0] + "' near: " + txt.slice(Math.max(0, bad.index - 40), bad.index + 40).replace(/\s+/g, " "));
  const nb = $$("button", m).filter(b => !(b.textContent.trim() || b.getAttribute("aria-label")));
  if (nb.length) errs.push(nb.length + " button(s) without a name");
  const ni = $$("img", m).filter(i => !i.hasAttribute("alt"));
  if (ni.length) errs.push(ni.length + " img without alt");
  const nd = $$("img", m).filter(i => !(i.getAttribute("width") && i.getAttribute("height")) || i.getAttribute("loading") !== "lazy");
  if (nd.length) errs.push(nd.length + " img without width/height or lazy loading");
  $$("[data-topic-body]", m).forEach(bd => {
    const tt = T[bd.dataset.t];
    if (!tt || !bd.dataset.done) return;
    const pics = topicPictures(tt);
    const np = $$("[data-pic]", bd).length;
    if (np !== pics.length) errs.push(tt.id + ": pictures rendered " + np + " != " + pics.length);
    if (pics.length || arr(tt.gallery).length) { const first = $(".tsec", bd); if (!first || first.dataset.sec !== "C") errs.push(tt.id + ": Pictures is not the first section"); }
    arr(tt.gallery).forEach(c => {
      if (!arr(c.items).length && !c.gap) errs.push("gallery concept " + c.id + " has no items and no gap note");
      if (!$('a[href^="https://www.google.com/search?tbm=isch&q="][target="_blank"][rel~="noopener"]', $("#g-" + c.id, bd) || bd)) errs.push("gallery concept " + c.id + " has no More images link");
      arr(c.items).forEach(it => { if (!creditOk(it.credit)) errs.push("gallery item without credit: " + (it.file || c.id)); if (!it.file || !it.alt || !it.caption) errs.push("gallery item missing file/alt/caption: " + (it.file || c.id)); });
    });
  });
  if ($$(".credit-missing", m).length) errs.push($$(".credit-missing", m).length + " picture(s) show a missing credit");
  if ($$(".sec-h [data-act=sec-done], .tsec .sec-h .btn:not(.sol-all)", m).length) errs.push("per-section button still present");
  if ($$(".sec-nav", m).length) errs.push("old section pill row still present");
  if (CUR.parts[0] === "topic" && T[CUR.parts[1]] && !$("#row-" + CUR.parts[1] + "[open] [data-topic-body][data-done]", m)) errs.push("topic row not opened");
  if (window.innerWidth <= 480) {
    const small = $$("#tabbar a, #tabbar button").filter(x => { const r = x.getBoundingClientRect(); return r.height < 44 || r.width < 44; });
    if (small.length) errs.push(small.length + " tab bar target(s) under 44px");
  }
  const nf = $$("input,textarea,select", m).filter(x => !(x.labels && x.labels.length) && !x.getAttribute("aria-label"));
  if (nf.length) errs.push(nf.length + " form field(s) without a label");
  const de = document.documentElement;
  if (de.scrollWidth > window.innerWidth + 1) {
    const scroller = x => { for (let n = x.parentElement; n && n.id !== "main"; n = n.parentElement) { const o = getComputedStyle(n).overflowX; if (o === "auto" || o === "scroll" || o === "hidden") return true; } return false; };
    const off = $$("#main *").find(x => x.getBoundingClientRect().right > window.innerWidth + 1 && !scroller(x));
    errs.push("horizontal overflow " + de.scrollWidth + ">" + window.innerWidth + "px viewport" + (off ? " at <" + off.tagName.toLowerCase() + " class='" + (off.className && off.className.baseVal === undefined ? off.className : "") + "'>" : ""));
  }
  return errs;
}
function interact() {
  const m = $("#main");
  if (CUR.parts[0] === "unit") $$("details.urow", m).forEach(d => { d.open = true; if (d.classList.contains("mm")) openMm(d); else if (d.classList.contains("pq")) fillPq(d); else fillRow(d); });
  $$(".mcq", m).forEach(q => { const b = $(".opt", q); if (b) b.click(); });
  $$("details.qa,details.solve,details.reveal", m).forEach(d => { d.open = true; });
  hydrate(m, true);
  const td = $('[data-act="topic-done"]', m);
  if (td) { td.click(); td.click(); }
  $$('[data-act="sol-all"]', m).forEach(b => { b.click(); b.click(); });
  const bm = $('[data-act="bm"]', m);
  if (bm) bm.click();
  const fo = $('[data-act="pic-open"], [data-act="fig-open"]', m);
  if (fo) {
    fo.click();
    const nx = $("[data-act=lb-next]"), pv = $("[data-act=lb-prev]");
    if (nx && !nx.disabled) { nx.click(); const pv2 = $("[data-act=lb-prev]"); if (pv2) pv2.click(); }
    else if (pv && !pv.disabled) { pv.click(); }
    closeLightbox();
  }
  const pd = $('[data-act="pdf"]', m);
  if (pd) { pd.click(); closeDrawer(); }
  const tk = $('[data-act="pyq-tick"]', m);
  if (tk) { tk.checked = true; tk.dispatchEvent(new Event("change", { bubbles: true })); }
}
function fakeDraft(def, mode) {
  const a = {};
  def.items.forEach((it, i) => {
    if (it.type === "mcq") a[it.key] = { sel: mode === "good" ? it.q.answer : (it.q.answer + 1) % 4 };
    else a[it.key] = mode === "good" ? { shown: true, text: "x", score: it.marks } : (i % 2 ? { shown: true, score: 0 } : {});
  });
  return { start: Date.now() - 60000, a };
}
function runSelftest() {
  const prevSilent = store.silent;
  store.silent = true;
  SELF = true;
  const results = [];
  const add = (route, fn) => {
    const rec = { route, ok: true, error: "", counts: {} };
    try { fn(rec); const errs = validateMain(route); if (errs.length) { rec.ok = false; rec.error = (rec.error ? rec.error + "; " : "") + errs.join("; "); } rec.counts = countMain(); } catch (e) { rec.ok = false; rec.error = String(e && e.stack || e).slice(0, 500); }
    if (rec.error && rec.ok) rec.ok = false;
    results.push(rec);
  };
  allRoutes().forEach(r => add(r, rec => {
    const v = renderRoute(r, { self: true });
    if (v.failed) { rec.error = "render exception: " + v.failed.slice(0, 300); return; }
    interact();
  }));
  testDefs().forEach(def => {
    if (!def.items.length) return;
    const total = sum(def.items.map(i => i.marks));
    add("/test/" + def.id + "#running", rec => {
      renderRoute("/selftest", { self: true, skipAfter: true });
      $("#main").innerHTML = testRunHtml(def, fakeDraft(def, "good"));
      interact();
      if (total !== def.marks) rec.error = "marks sum " + total + " != " + def.marks;
      const shown = /= (\d+) marks/.exec($("#main").textContent);
      if (!shown || +shown[1] !== def.marks) rec.error = (rec.error ? rec.error + "; " : "") + "displayed total " + (shown && shown[1]) + " != " + def.marks;
    });
    ["good", "bad"].forEach(mode => add("/test/" + def.id + "#result-" + mode, rec => {
      renderRoute("/selftest", { self: true, skipAfter: true });
      const r = computeResult(def, fakeDraft(def, mode));
      $("#main").innerHTML = testResultHtml(def, r);
      hydrate($("#main"), true);
      if (r.total !== def.marks) rec.error = "result total " + r.total + " != " + def.marks;
      if (mode === "good" && r.got !== r.total) rec.error = (rec.error ? rec.error + "; " : "") + "good draft scored " + r.got + "/" + r.total;
      if (sum(Object.keys(r.topics).map(k => r.topics[k][1])) !== r.total) rec.error = (rec.error ? rec.error + "; " : "") + "topic totals do not sum";
    }));
  });
  store.silent = prevSilent;
  SELF = false;
  const embedded = window.parent !== window;
  const build = (list, extra) => {
    const bad = list.filter(r => !r.ok);
    return Object.assign({ done: true, when: new Date().toISOString(), viewport: window.innerWidth + "x" + window.innerHeight, katex: !!window.katex, missingData: window.ME_MISSING || [], summary: { routes: list.length, ok: list.length - bad.length, failed: bad.length, jsErrors: JSERR.slice(0, 20).concat(ERRORS.slice(0, 10)) }, results: list }, extra || {});
  };
  const show = o => {
    const bad = o.results.filter(r => !r.ok);
    renderRoute("/selftest", { self: true, skipAfter: true });
    $("#selftest-result").textContent = JSON.stringify(o);
    $("#st-status").textContent = o.summary.routes + " routes checked, " + bad.length + " failed, " + o.summary.jsErrors.length + " script errors.";
    $("#st-table").innerHTML = bad.length ? '<div class="tbl-wrap"><table><thead><tr><th>Route</th><th>Error</th></tr></thead><tbody>' + bad.map(f => "<tr><td>" + esc(f.route) + "</td><td>" + esc(f.error) + "</td></tr>").join("") + "</tbody></table></div>" : '<p class="answer">All routes rendered without errors.</p>';
  };
  if (embedded) {
    const out = build(results);
    show(out);
    try { window.parent.postMessage({ selftest: out }, "*"); } catch (e) { }
    return out;
  }
  const PENDING = "[360px] run";
  const desktop = results.slice();
  const withMobile = (mob, err) => {
    const list = desktop.slice();
    if (mob) {
      const vw = parseInt(mob.viewport, 10);
      if (vw !== 360) list.push({ route: PENDING, ok: false, error: "mobile frame is " + mob.viewport + ", expected 360 wide", counts: {} });
      mob.results.forEach(r => list.push(Object.assign({}, r, { route: "[360px] " + r.route })));
      mob.summary.jsErrors.forEach(x => ERRORS.push("360px: " + x));
    } else list.push({ route: PENDING, ok: false, error: err, counts: {} });
    return build(list, { mobile: mob ? { viewport: mob.viewport, routes: mob.results.length, failed: mob.results.filter(r => !r.ok).length } : null });
  };
  let out = withMobile(null, "the 360px iframe run has not reported yet");
  show(out);
  const fr = document.createElement("iframe");
  fr.title = "360px selftest";
  fr.setAttribute("aria-hidden", "true");
  fr.style.cssText = "position:fixed;left:-9999px;top:0;width:360px;height:800px;border:0;visibility:hidden";
  let fin = false;
  const timer = setTimeout(() => { if (fin) return; fin = true; out = withMobile(null, "the 360px iframe run did not report within 20 s"); show(out); }, 20000);
  window.addEventListener("message", e => {
    if (fin || e.source !== fr.contentWindow || !e.data || !e.data.selftest) return;
    fin = true;
    clearTimeout(timer);
    out = withMobile(e.data.selftest);
    show(out);
  });
  fr.src = location.href.replace(/[?#].*$/, "") + "?m=1#/selftest";
  document.body.appendChild(fr);
  return out;
}

function boot() {
  window.addEventListener("error", e => { JSERR.push((e.message || "error") + " @" + String(e.filename || "").split("/").pop() + ":" + (e.lineno || 0)); });
  window.addEventListener("unhandledrejection", e => { JSERR.push("promise: " + (e.reason && e.reason.message || e.reason)); });
  const qt = /[?&]theme=(light|dark)/.exec(location.search), th = qt ? qt[1] : store.get("theme", null);
  if (th) document.documentElement.setAttribute("data-theme", th);
  document.title = COURSE.code + " " + COURSE.title + ": study platform";
  const at = $('meta[name="apple-mobile-web-app-title"]'); if (at) at.setAttribute("content", COURSE.code);
  renderTop();
  bindEvents();
  renderRoute(null, { fresh: true });
  window.ME_APP = { renderRoute, runSelftest, store, T, P, UL };
}
boot();
})();
