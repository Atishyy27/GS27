import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

type Unit = { no: number; text: string };
type Subject = {
  code: string;
  name: string;
  semester: number;
  page: string;
  ltp: string;
  credits_total: number | null;
  prerequisites: string | null;
  units: Unit[];
  source_url: string;
  unit_note?: string;
};
type Seed = { meta: Record<string, string>; subjects: Subject[] };
const read = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8").replace(/\r\n/g, "\n");

const branches = [
  { branch: "IT", json: "../supabase/seed-data/syllabus-it-2026.json", sql: "../supabase/migrations/0021_seed_syllabus_it.sql", slug: "information-technology", count: 43 },
  { branch: "EI", json: "../supabase/seed-data/syllabus-ei-2026.json", sql: "../supabase/migrations/0022_seed_syllabus_ei.sql", slug: "electronics-instrumentation-engineering", count: 14 },
] as const;

for (const b of branches) {
  const data = JSON.parse(read(b.json)) as Seed;
  const sql = read(b.sql);

  describe(`syllabus seed data, ${b.branch} 2026-27`, () => {
    it("names the branch, the scheme year and the downloads API it came from", () => {
      expect(data.meta.branch).toBe(b.branch);
      expect(data.meta.scheme_year).toBe("2026-27");
      expect(data.meta.source_url).toBe(`https://www.sgsits.ac.in/api/v1/downloads?department_slug=${b.slug}&pageSize=200`);
    });

    it(`has ${b.count} subjects with unique SGSITS-style codes`, () => {
      expect(data.subjects).toHaveLength(b.count);
      expect(new Set(data.subjects.map((s) => s.code)).size).toBe(b.count);
      for (const s of data.subjects) expect(s.code).toMatch(/^[A-Z]{2}\d{5}$/);
    });

    it("puts every subject in a semester 1-8 and points it at an official PDF and page", () => {
      for (const s of data.subjects) {
        expect(Number.isInteger(s.semester), s.code).toBe(true);
        expect(s.semester, s.code).toBeGreaterThanOrEqual(1);
        expect(s.semester, s.code).toBeLessThanOrEqual(8);
        expect(s.source_url, s.code).toMatch(/^https:\/\/www\.sgsits\.ac\.in\/uploads\/downloads\/.+\.pdf$/);
        expect(s.page, s.code).toMatch(/^\d+$/);
        expect(s.ltp, s.code).toMatch(/^\d-\d-\d$/);
      }
    });

    it("numbers units 1..n with non-empty text, and explains any subject without units", () => {
      for (const s of data.subjects) {
        expect(s.units.map((u) => u.no), s.code).toEqual(s.units.map((_, i) => i + 1));
        for (const u of s.units) expect(u.text.trim().length, `${s.code} unit ${u.no}`).toBeGreaterThan(20);
        if (s.units.length === 0) expect(s.unit_note, s.code).toBeTruthy();
      }
    });
  });

  describe(`${b.sql.split("/").pop()} (generated)`, () => {
    it("has one syllabus value row per subject and carries every code", () => {
      expect((sql.match(/\$u\$\[/g) ?? []).length).toBe(b.count);
      for (const s of data.subjects) expect(sql).toContain(`'${s.code}'`);
      expect((sql.match(/"no":\d/g) ?? []).length).toBe(data.subjects.reduce((n, s) => n + s.units.length, 0));
    });

    it("has one offering row per subject, with its semester", () => {
      const rows = [...sql.matchAll(/^ {4}\('([A-Z]{2}\d{5})', '(?:[^']|'')+', (\d)\)/gm)].map((m) => [m[1], Number(m[2])]);
      expect(rows).toEqual(data.subjects.map((s) => [s.code, s.semester]));
      expect(sql).toContain(`values (c, s, '${b.branch}', r.semester, r.code) on conflict do nothing;`);
    });

    it("is re-runnable", () => {
      expect(sql).toContain("on conflict (college_id, branch, code, scheme_year) do nothing;");
    });
  });
}
