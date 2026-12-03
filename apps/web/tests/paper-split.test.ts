import { readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { isJunkLine, isOrLine, readHeader, readMarks, splitPaper } from "@/lib/paper/split";

// Fixtures: real Tesseract output from phone photos of 5 papers, and the verbatim questions for each.
const dir = new URL("./fixtures/ocr/", import.meta.url);
type TruthQ = { label: string; marks: number; or: boolean; text: string };
type Truth = { pack: string; exam: string; questions: TruthQ[] };
type Expected = { q_no: number; part: string; is_or: boolean; marks: number; text: string };

const names = readdirSync(dir)
  .filter((f) => f.endsWith(".truth.json"))
  .map((f) => f.replace(".truth.json", ""))
  .sort();

function load(name: string): { truth: Truth; expected: Expected[]; ocr: string } {
  const truth = JSON.parse(readFileSync(new URL(`${name}.truth.json`, dir), "utf8")) as Truth;
  const ocr = readFileSync(new URL(`${name}.tesseract.txt`, dir), "utf8");
  // label: "Q1(a)", "MST-1 Q4 (OR)", "MST-2 Q1(c) (OR)". The `or` field is false throughout the packs; the label is the record.
  const expected = truth.questions.map((q) => {
    const m = /Q(\d)(?:\(([a-e])\))?/.exec(q.label);
    if (!m) throw new Error(`unreadable label ${q.label}`);
    return { q_no: +m[1], part: m[2] ?? "a", is_or: /\(OR\)/.test(q.label), marks: q.marks, text: q.text };
  });
  return { truth, expected, ocr };
}

/** A clean printed-format paper built from the truth: header, then "Q1 (a) text 14" / "(b) text 14" or MST "1. text 4". */
function buildClean(truth: Truth, expected: Expected[]): string {
  const mst = /^MST/.test(truth.exam);
  const year = /20\d{2}/.exec(truth.exam)?.[0] ?? "";
  const lines = [
    "SHRI G.S. INSTITUTE OF TECHNOLOGY AND SCIENCE",
    `${mst ? truth.exam.split(" ")[0] : "End Sem"} Examination ${year}`,
    `Subject Code: ${truth.pack}`,
    "Q. No. Question Marks CO BL PI",
  ];
  let lastQ = 0;
  for (const q of expected) {
    if (q.is_or) lines.push("OR");
    const firstOfQ = q.q_no !== lastQ;
    const hasParts = expected.some((x) => x.q_no === q.q_no && x.part !== "a");
    const part = hasParts ? `(${q.part}) ` : "";
    const num = mst ? `${q.q_no}. ` : `Q${q.q_no} `;
    lines.push(`${firstOfQ ? num : ""}${part}${q.text} ${q.marks}`);
    lastQ = q.q_no;
  }
  return lines.join("\n");
}

describe("splitPaper on clean printed text built from each truth file", () => {
  for (const name of names) {
    it(name, () => {
      const { truth, expected } = load(name);
      const draft = splitPaper(buildClean(truth, expected));
      expect(draft.questions.map((q) => [q.q_no, q.part, q.is_or, q.marks])).toEqual(
        expected.map((q) => [q.q_no, q.part, q.is_or, q.marks]),
      );
      draft.questions.forEach((q, i) => expect(q.text).toContain(expected[i].text.slice(0, 30)));
      expect(draft.header.code).toBe(truth.pack);
      expect(draft.header.year).toBe(+(/20\d{2}/.exec(truth.exam)?.[0] ?? 0));
    });
  }
});

const BELOW_BAR = new Set(["me46327-endsem-2022"]);

describe("splitPaper on real Tesseract output (found vs truth)", () => {
  const rows: string[] = [];
  for (const name of names) {
    const { expected, ocr } = load(name);
    const draft = splitPaper(ocr);
    const key = (q: { q_no: number; part: string }) => `${q.q_no}${q.part}`;
    const found = new Map(draft.questions.map((q) => [key(q), q]));
    // a truth question counts only if a question with its q_no+part exists AND carries its words (>= 30% of the
    // truth's 4+ letter words), so a later question landing under the wrong number is not counted as found
    const words = (s: string) => new Set(s.toLowerCase().match(/[a-z]{4,}/g) ?? []);
    const hit = (t: Expected) => {
      const q = found.get(key(t));
      if (!q) return false;
      const tw = [...words(t.text)];
      const fw = words(q.text);
      return tw.filter((w) => fw.has(w)).length / Math.max(1, tw.length) >= 0.3;
    };
    const rightNo = expected.filter(hit).length;
    const rightMarks = expected.filter((t) => hit(t) && found.get(key(t))?.marks === t.marks).length;
    rows.push(`${name}: q_no+part ${rightNo}/${expected.length}, marks ${rightMarks}/${expected.length}, split into ${draft.questions.length}`);
    const title = `${name}: at least 60% of truth questions found with the right q_no (${rightNo}/${expected.length})`;
    const check = () => expect(rightNo / expected.length).toBeGreaterThanOrEqual(0.6);
    // Known below the bar, by design (4 Dec 2026, 2/10): OCR turned every question-number cell from Q2 on into junk
    // ("[En] == === =", "Cor ea Te EI VR", "[O55]") and lost Q4(a) entirely, so no rule can recover the numbering.
    // If the splitter ever clears 60% here this `it.fails` will fail: then make it a normal `it`.
    if (BELOW_BAR.has(name)) it.fails(title, check);
    else it(title, check);
  }
  it("prints the per-fixture numbers", () => {
    console.log(["[paper-split OCR]", ...rows].join("\n  "));
    expect(rows).toHaveLength(names.length);
  });
});

describe("split helpers", () => {
  it("drops table borders and texture, keeps prose", () => {
    expect(isJunkLine("| | | [|")).toBe(true);
    expect(isJunkLine("4 0 2")).toBe(true);
    expect(isJunkLine("1 -2 3 | a")).toBe(true);
    expect(isJunkLine("Discuss its geometric interpretation.")).toBe(false);
  });
  it("sees OR lines through OCR noise but not prose 'or'", () => {
    expect(isOrLine("OR")).toBe(true);
    expect(isOrLine("E===| oR = El —")).toBe(true);
    expect(isOrLine("probability or significance level of")).toBe(false);
  });
  it("reads marks in each printed form", () => {
    expect(readMarks("Explain it (7 marks)").marks).toBe(7);
    expect(readMarks("Explain it [7]").marks).toBe(7);
    expect(readMarks("diffusion| 4 CO3 | BL23|2:23").marks).toBe(4);
    expect(readMarks("time of | [14] | 2 |3 [112").marks).toBe(14);
    expect(readMarks("Explain it 7").marks).toBe(7);
    expect(readMarks("Explain it").marks).toBeNull();
  });
  it("reads the header", () => {
    expect(readHeader(["NOV-DEC 2025 EXAMINATION", "Subject Code: ME 46327"])).toEqual({
      code: "ME46327",
      exam: "NOV-DEC 2025 EXAMINATION",
      year: 2025,
    });
  });
  it("Q.1 / Q 1 / 2., forms and a) parts", () => {
    const d = splitPaper("Q.1 a) first part 5\nb) second part 5\nQ 2 whole question 10\n3., third one [7]");
    expect(d.questions.map((q) => [q.q_no, q.part, q.marks])).toEqual([
      [1, "a", 5],
      [1, "b", 5],
      [2, "a", 10],
      [3, "a", 7],
    ]);
  });
});
