// Rule-based splitter: plain paper text (from pdf.js, OCR or typed) -> header + questions.
// Tolerant of OCR noise: table borders, misread digits in question numbers, misread part letters.
// The caller sets `source` and `needsCleanup`; this file has no browser or server dependencies.
import type { DraftQuestion, PaperDraft, PaperHeader } from "./types";

const PARTS = ["a", "b", "c", "d", "e"] as const;
const MAX_Q = 5; // public.questions.q_no is 1..5
const MAX_MARKS = 30;

// Characters OCR commonly returns for a printed question digit.
const DIGIT_LOOKALIKE: Record<string, number> = {
  "1": 1, i: 1, I: 1, l: 1, "!": 1,
  "2": 2, Z: 2, z: 2,
  "3": 3,
  "4": 4, A: 4,
  "5": 5, s: 5, S: 5,
};

/** Share of letters among the non-space characters of a line (0..1). */
export function letterRatio(line: string): number {
  const chars = line.replace(/\s+/g, "");
  if (!chars) return 0;
  const letters = (chars.match(/[A-Za-z]/g) ?? []).length;
  return letters / chars.length;
}

/** Table borders and paper texture: mostly non-letters, or fewer than 40% letters. */
export function isJunkLine(line: string): boolean {
  const letters = (line.match(/[A-Za-z]/g) ?? []).length;
  if (letters < 2) return true;
  return letterRatio(line) < 0.4;
}

/** A line that only says OR (the paper's internal choice), allowing a little OCR noise around it. */
export function isOrLine(line: string): boolean {
  const tokens = line.split(/\s+/).filter(Boolean);
  // capital R: prose "or" is lower case, the printed choice line is "OR" (OCR sometimes gives "oR")
  if (!tokens.some((t) => /^[\[(|]?[oO]R[.)\]|]?$/.test(t))) return false;
  if (tokens.length > 8) return false;
  return !tokens.some((t) => /[A-Za-z]{5,}/.test(t));
}

/** Column-header row of the question table ("Q. No. | Question | Marks | CO | BL | PI"). */
function isTableHeader(line: string): boolean {
  return /marks/i.test(line) && /\b(CO|BL|PI|Pl)\b/.test(line);
}

type Marker = { q: number | null; part: string | null; ambiguousPart: boolean; rest: string };

// Up to two short junk tokens (table borders, stray OCR glyphs) may sit before a marker.
const LEAD = String.raw`^(?:[^\sA-Za-z0-9(\[{]{1,3}\s+|\S{1,3}\s+){0,2}?`;
// "Q1", "Q.1", "Q 1", "[QZ]" (Q2), "QA" (Q4), "Qs" (Q5)
const Q_PREFIX = new RegExp(LEAD + String.raw`[\[|({]?\s*[QO]\s*\.?\s*([1-5iIlZzAsS!])(?![A-Za-z0-9])[\]|)}]?[.,:]?\s*`);
// "1.", "2.,", "3)", or a bare number followed by a table border and the question: "2 [(a) Air ..."
const Q_DIGIT = new RegExp(LEAD + String.raw`[\[|]?([1-5])(?:[.,)]{1,2}|\s+[\[|]\s*(?=\(|[A-Z][a-z]))\s*`);
// "(a)", "a)", "[(a)", "Ta)" and "{ay" (OCR for "(a)")
const PART_CLEAN = /^(?:[\[|{]?\s*[(T]?\s*([a-e])\s*\)|[({]([a-e])y(?=\s))\s*[|\]]?\s*/;
// a part whose letter OCR lost: "(@)", "(0)", "[®)", "(<)"; the letter is then taken from the sequence
const PART_FUZZY = /^[\[|{]?\s*[({\[T]?\s*([@®¢<0o6]|h)\s*[)\]}|1]\s*[|\]]?\s*/;
const PART_ROMAN = /^[\[|{]?\s*\(\s*(i{1,3}|iv|v|I{1,3}|IV|V|1|l)\s*\)\s*[|\]]?\s*/;

const PROSE_SHORT = new Set(["a", "an", "and", "the", "for", "of", "in", "to", "is", "or", "by", "on", "at", "as", "be", "if", "it"]);

function readPart(s: string): { part: string | null; ambiguous: boolean; roman: boolean; rest: string } {
  let m = PART_CLEAN.exec(s);
  if (m) return { part: m[1] ?? m[2], ambiguous: false, roman: false, rest: s.slice(m[0].length) };
  m = PART_ROMAN.exec(s);
  if (m) {
    const r = m[1].toLowerCase().replace(/[1l]/g, "i");
    const idx = ["i", "ii", "iii", "iv", "v"].indexOf(r);
    return { part: PARTS[idx] ?? null, ambiguous: false, roman: true, rest: s.slice(m[0].length) };
  }
  m = PART_FUZZY.exec(s);
  if (m) {
    const g = m[1];
    const part = g === "@" ? "a" : g === "¢" || g === "<" ? "c" : "b";
    return { part, ambiguous: true, roman: false, rest: s.slice(m[0].length) };
  }
  return { part: null, ambiguous: false, roman: false, rest: s };
}

function readMarker(line: string): Marker & { roman: boolean } {
  let q: number | null = null;
  let rest = line;
  const qm = Q_PREFIX.exec(line) ?? Q_DIGIT.exec(line);
  if (qm) {
    const n = DIGIT_LOOKALIKE[qm[1]];
    if (n !== undefined && n >= 1 && n <= MAX_Q) {
      q = n;
      rest = line.slice(qm[0].length);
    }
  }
  // a part marker may follow the question number, or start the line on its own (after a little junk)
  let p = readPart(rest);
  if (!p.part && q === null) {
    // one or two junk tokens first: short glyphs ("7 b (b)", "fas (a)") or a garbled number cell ("[O55] (a)")
    const tokens = rest.split(/\s+/);
    for (let n = 1; n <= 2 && n < tokens.length; n++) {
      const t = tokens[n - 1];
      if (PROSE_SHORT.has(t.toLowerCase()) || !(t.length <= 3 || /^[^a-z]{1,6}$/.test(t))) break;
      const p2 = readPart(tokens.slice(n).join(" "));
      // behind junk, only trust a marker that is followed by the start of a sentence
      if (p2.part && !p2.roman && /^[\s|[\]]*[A-Z]/.test(p2.rest)) {
        p = p2;
        break;
      }
    }
  }
  return { q, part: p.part, ambiguousPart: p.ambiguous, roman: p.roman, rest: p.part ? p.rest : rest };
}

/** Marks for a question line: "(7 marks)", a marks/CO table column, "[14]", or a trailing integer. */
export function readMarks(line: string): { marks: number | null; text: string } {
  const ok = (n: number) => n >= 1 && n <= MAX_MARKS;
  let m = /\(\s*(\d{1,2})\s*marks?\s*\)/i.exec(line);
  if (m && ok(+m[1])) return { marks: +m[1], text: (line.slice(0, m.index) + line.slice(m.index + m[0].length)).trim() };
  // MST table: "... diffusion| 4 CO3 | BL2", "[10 |CO2 |"
  m = /(?:^|[\s|\[(])(\d{1,2})\s*[|§\]]?\s*[|§]?\s*C[O0o][1-9IlS]/.exec(line);
  if (m && ok(+m[1])) return { marks: +m[1], text: line.slice(0, m.index).trim() };
  // bracketed marks column followed by more columns or the end of the line: "| [14] | 2 | 3", "(141 33 11.2"
  m = /(?:^|[\s|])[\[(]\s*(\d{1,2})\s*[\])1|]{1,2}(?=\s*(?:\||$|\]|\d+\s*\||\d+\s+\d))/.exec(line);
  if (m && ok(+m[1])) return { marks: +m[1], text: line.slice(0, m.index).trim() };
  // clean printed text: "Q1 (a) text 7" (checked before the loose bracket rule so "[10] ... [4] 14" reads 14)
  m = /\s(\d{1,2})\s*$/.exec(line);
  if (m && ok(+m[1])) return { marks: +m[1], text: line.slice(0, m.index).trim() };
  // a marks cell with OCR junk after it: "| [14] Ia 3 [112]", "the (14) 3 Tid"
  m = /(?:^|[\s|])(?:\[\s*(\d{1,2})|\(\s*(\d{2}))\s*[\])1|]/.exec(line);
  if (m && ok(+(m[1] ?? m[2]))) return { marks: +(m[1] ?? m[2]), text: line.slice(0, m.index).trim() };
  return { marks: null, text: line.trim() };
}

export function readHeader(lines: string[]): PaperHeader {
  const joined = lines.join("\n");
  const code = /\b([A-Z]{2})\s?(\d{5})\b/.exec(joined);
  const year = /\b(20\d{2})\b/.exec(joined);
  const examLine = lines.find((l) => /\b(MST|Mid\s*Sem|End|Examination)/i.test(l));
  return {
    code: code ? `${code[1]}${code[2]}` : null,
    exam: examLine ? examLine.replace(/[^A-Za-z0-9 ,.()\-:]+/g, " ").replace(/\s+/g, " ").trim() : null,
    year: year ? +year[1] : null,
  };
}

// Lines that belong to the paper's title block, not to a question.
const HEADERISH =
  /examination|\bexam\b|time\s*:|max(imum)?\.?\s*marks|pass\s*marks|questions|note\s*:|subject\s*(code|name)|branch|date\s*:|semester|\bhrs\b|compulsory|attempt/i;

type Building = DraftQuestion & { lines: string[]; marksFromBody: boolean };
type Line = { text: string; or: boolean; header: boolean; junk: boolean; mk: ReturnType<typeof readMarker> };

function classify(text: string): Line {
  const or = isOrLine(text);
  const header = !or && isTableHeader(text);
  const mk = readMarker(text);
  const hasMarker = mk.q !== null || mk.part !== null;
  // a marked line survives the junk filter as long as some real word follows the marker
  const junk = hasMarker ? !/[A-Za-z]{3,}/.test(mk.rest) : isJunkLine(text);
  return { text, or, header, junk, mk };
}

/**
 * The first question often loses its number to OCR ("E17 | Draw ..."). When the first numbered question is Q2, the
 * content between the title block and it is Q1: return the index of the line where that content starts, or -1.
 */
function implicitFirst(lines: Line[]): number {
  const first = lines.findIndex((l) => !l.junk && !l.or && !l.header && l.mk.q !== null);
  if (first < 0 || lines[first].mk.q !== 2) return -1;
  let headerEnd = -1;
  for (let i = 0; i < first; i++) if (lines[i].header || (!lines[i].junk && HEADERISH.test(lines[i].text))) headerEnd = i;
  for (let i = headerEnd + 1; i < first; i++) if (!lines[i].junk && !lines[i].or && !lines[i].header) return i;
  return -1;
}

export function splitPaper(text: string): PaperDraft {
  const lines = text.replace(/\r\n?/g, "\n").split("\n").map((l) => l.trim()).filter(Boolean).map(classify);
  const q1At = implicitFirst(lines);
  const out: Building[] = [];
  const headerLines: string[] = [];
  let pendingOr = false;
  let cur: Building | null = null;

  const start = (q: number, part: string, body: string) => {
    const { marks, text } = readMarks(body);
    const b: Building = { q_no: q, part, is_or: pendingOr, marks, text, lines: text ? [text] : [], marksFromBody: marks !== null };
    out.push(b);
    cur = b;
    pendingOr = false;
  };

  lines.forEach((l, i) => {
    if (l.or) {
      if (cur) pendingOr = true;
      return;
    }
    if (l.header || l.junk) return;
    const { mk, text: line } = l;
    const c = cur as Building | null;
    if (i === q1At) {
      start(1, "a", line);
      return;
    }
    if (mk.q !== null) {
      start(mk.q, mk.part && !mk.roman ? mk.part : "a", mk.rest);
      return;
    }
    if (mk.part && c) {
      const curIdx = PARTS.indexOf(c.part as (typeof PARTS)[number]);
      const siblings = out.filter((x) => x.q_no === c.q_no);
      // (i), (ii) under a question with lettered parts, or directly under an unlettered one, are its sub-items
      const subItem = mk.roman && (siblings.some((x) => x.part !== "a") || (siblings.length === 1 && !pendingOr));
      if (!subItem) {
        let part = mk.part;
        if (mk.ambiguousPart || (part !== "a" && PARTS.indexOf(part as (typeof PARTS)[number]) <= curIdx)) {
          part = PARTS[Math.min(curIdx + 1, PARTS.length - 1)];
        }
        if (part === "a" && !mk.ambiguousPart) {
          if (c.q_no < MAX_Q) start(c.q_no + 1, "a", mk.rest);
          else c.lines.push(line);
        } else {
          start(c.q_no, part, mk.rest);
        }
        return;
      }
    }
    if (c && pendingOr) {
      // an alternative with no readable marker: the next part of the same question
      const curIdx = PARTS.indexOf(c.part as (typeof PARTS)[number]);
      if (curIdx < PARTS.length - 1) {
        start(c.q_no, PARTS[curIdx + 1], line);
        return;
      }
      pendingOr = false;
    }
    if (c) {
      if (!c.marksFromBody && /[\[(|]\s*\d{1,2}\s*[\])|]/.test(line)) {
        const { marks } = readMarks(line);
        if (marks !== null) {
          c.marks = marks;
          c.marksFromBody = true;
        }
      }
      c.lines.push(line);
    } else {
      headerLines.push(line);
    }
  });

  const questions: DraftQuestion[] = out.map((q) => ({
    q_no: q.q_no,
    part: q.part,
    is_or: q.is_or,
    marks: q.marks,
    text: q.lines.join(" ").replace(/\s+/g, " ").trim(),
  }));
  return { header: readHeader(headerLines), questions, source: "ocr", needsCleanup: false };
}
