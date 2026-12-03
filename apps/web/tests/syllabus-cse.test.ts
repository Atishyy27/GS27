import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

type Unit = { no: number; text: string };
type Subject = {
  code: string;
  name: string;
  semester?: number;
  page: string;
  ltp: string;
  credits_total: number | null;
  prerequisites: string | null;
  units: Unit[];
  unit_note?: string;
};
const read = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8").replace(/\r\n/g, "\n");
const data = JSON.parse(read("../supabase/seed-data/syllabus-cse-2023-24.json")) as {
  meta: Record<string, string>;
  subjects: Subject[];
};
const sql = read("../supabase/migrations/0020_seed_syllabus_cse.sql");
const withSem = data.subjects.filter((s) => s.semester !== undefined);

describe("CSE syllabus data (scheme 2023-24)", () => {
  it("is the official CSE PDF from sgsits.ac.in", () => {
    expect(data.meta.college_slug).toBe("sgsits");
    expect(data.meta.branch).toBe("CSE");
    expect(data.meta.scheme_year).toBe("2023-24");
    expect(data.meta.source_url).toMatch(/^https:\/\/www\.sgsits\.ac\.in\/uploads\/downloads\/Syllabus_B_Tech_2023-24_\d+\.pdf$/);
  });

  it("has unique codes in the SGSITS pattern (two letters, five digits)", () => {
    const codes = data.subjects.map((s) => s.code);
    expect(new Set(codes).size).toBe(codes.length);
    for (const c of codes) expect(c).toMatch(/^[A-Z]{2}\d{5}$/);
  });

  it("puts every stated semester in 1-8", () => {
    for (const s of withSem) {
      expect(Number.isInteger(s.semester), s.code).toBe(true);
      expect(s.semester, s.code).toBeGreaterThanOrEqual(1);
      expect(s.semester, s.code).toBeLessThanOrEqual(8);
    }
  });

  it("numbers units 1..n with non-empty text, and explains every subject without units", () => {
    for (const s of data.subjects) {
      expect(s.units.map((u) => u.no), s.code).toEqual(s.units.map((_, i) => i + 1));
      for (const u of s.units) expect(u.text.trim().length, `${s.code} unit ${u.no}`).toBeGreaterThan(20);
      if (s.units.length === 0) expect(s.unit_note, s.code).toBeTruthy();
    }
  });

  it("writes L-T-P as three numbers", () => {
    for (const s of data.subjects) expect(s.ltp, s.code).toMatch(/^\d-\d-\d$/);
  });
});

describe("0020_seed_syllabus_cse.sql (generated)", () => {
  it("has one value row per subject and carries every code", () => {
    expect((sql.match(/\$u\$\[/g) ?? []).length).toBe(data.subjects.length);
    for (const s of data.subjects) expect(sql).toContain(`'CSE', '${s.code}', `);
  });

  it("has one offering row per subject with a semester, and none for the others", () => {
    const rows = [...sql.matchAll(/^ {4}\('([A-Z]{2}\d{5})', '(?:[^']|'')+', (\d)\)/gm)];
    expect(rows.map((m) => m[1])).toEqual(withSem.map((s) => s.code));
    for (const m of rows) expect(Number(m[2])).toBe(withSem.find((s) => s.code === m[1])?.semester);
  });

  it("carries every unit and re-runs safely", () => {
    const units = data.subjects.reduce((n, s) => n + s.units.length, 0);
    expect((sql.match(/"no":\d/g) ?? []).length).toBe(units);
    expect(sql).toContain("on conflict (college_id, branch, code, scheme_year) do nothing;");
  });
});
