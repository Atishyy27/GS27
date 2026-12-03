import { readFileSync } from "node:fs";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { BRANCH_OPTIONS } from "@/lib/catalog";
import ExamDates, { examDay, examTime, todayInIndia } from "@/components/library/ExamDates";
import { createMockSource } from "@/lib/data/mock";

type Row = {
  page: number; program: string; branch_printed: string; branch: string; year: string; semester: number | null;
  code: string; name: string | null; exam_date: string; session: string; cell: string; uncertain: boolean; note?: string;
};
const read = (p: string) => readFileSync(new URL(p, import.meta.url), "utf8").replace(/\r\n/g, "\n");
const data = JSON.parse(read("../supabase/seed-data/endsem-2026-11.json")) as { meta: Record<string, unknown>; rows: Row[] };
const sql = read("../supabase/migrations/0019_exam_dates.sql");
const sure = data.rows.filter((r) => !r.uncertain);
const norm = (c: string) => c.replace(/\s+/g, "").toUpperCase();

describe("endsem-2026-11.json (read by eye from the scanned timetable)", () => {
  it("names the college, the exam and the official source", () => {
    expect(data.meta.college_slug).toBe("sgsits");
    expect(data.meta.exam).toBe("End-sem Nov-Dec 2026");
    expect(data.meta.source_url).toMatch(/^https:\/\/www\.sgsits\.ac\.in\/uploads\/notices\/Updated_Time_Table_End_Sem_Nov-Dec_2026_\d+\.pdf$/);
    expect(data.meta.read_on).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  });

  it("keeps B.Tech rows only, on pages 1 to 6, with every field present", () => {
    expect(data.rows.length).toBeGreaterThan(500);
    for (const r of data.rows) {
      expect(r.program).toBe("B.Tech");
      expect(r.page).toBeGreaterThanOrEqual(1);
      expect(r.page).toBeLessThanOrEqual(6);
      expect(typeof r.uncertain).toBe("boolean");
      expect(r.cell).toContain(r.code);
      expect(r.branch_printed.length).toBeGreaterThan(2);
    }
  });

  it("uses GS27 branch codes and the odd semester of each year", () => {
    const valid = new Set<string>(BRANCH_OPTIONS.map((b) => b.code).filter((c) => c !== "Other"));
    const sem: Record<string, number> = { II: 3, III: 5, IV: 7 };
    for (const r of data.rows) {
      expect(valid.has(r.branch), `${r.code} ${r.branch}`).toBe(true);
      expect(r.semester, r.code).toBe(sem[r.year]);
    }
  });

  it("has valid dates inside the exam window and one session", () => {
    for (const r of data.rows) {
      expect(r.exam_date).toMatch(/^2026-(11|12)-\d{2}$/);
      expect(Number.isNaN(new Date(`${r.exam_date}T00:00:00Z`).getTime())).toBe(false);
      expect(r.exam_date >= "2026-11-17" && r.exam_date <= "2026-12-21", r.code).toBe(true);
      expect(r.session).toBe("02:00 PM to 5:00 PM");
    }
  });

  it("gives every certain row a well-formed code, unique per branch, and one date per code", () => {
    const seen = new Set<string>();
    const dateOf = new Map<string, string>();
    for (const r of sure) {
      expect(norm(r.code), r.code).toMatch(/^[A-Z]{2,4}\d{5}$/);
      const k = `${r.branch}|${norm(r.code)}`;
      expect(seen.has(k), k).toBe(false);
      seen.add(k);
      const d = dateOf.get(norm(r.code));
      if (d) expect(r.exam_date, r.code).toBe(d);
      dateOf.set(norm(r.code), r.exam_date);
    }
  });

  it("explains every uncertain row", () => {
    for (const r of data.rows.filter((x) => x.uncertain)) expect(r.note, r.code).toBeTruthy();
  });

  it("never guesses a name: the B.Tech pages print codes only", () => {
    for (const r of data.rows) expect(r.name).toBeNull();
  });
});

describe("0019_exam_dates.sql (generated)", () => {
  const codes = new Set(sure.map((r) => norm(r.code)));
  const dateRows = [...sql.matchAll(/^ {2}\('([A-Z]{2,4}\d{5})', '(\d{4}-\d{2}-\d{2})', '([^']*)'\)/gm)];
  const offeringRows = [...sql.matchAll(/^ {4}\('(\w+)', (\d), '([A-Z]{2,4}\d{5})', (null|'[^']*')\)/gm)];

  it("inserts one exam date per distinct certain code, with the JSON's date", () => {
    expect(dateRows).toHaveLength(codes.size);
    const byCode = new Map(sure.map((r) => [norm(r.code), r.exam_date]));
    for (const m of dateRows) expect(m[2], m[1]).toBe(byCode.get(m[1]));
  });

  it("leaves every uncertain code out", () => {
    for (const r of data.rows.filter((x) => x.uncertain)) {
      if (codes.has(norm(r.code))) continue; // same code also printed with certainty elsewhere
      expect(sql).not.toContain(`'${r.code}'`);
    }
  });

  it("lists one subject-page row per certain row with a semester", () => {
    expect(offeringRows).toHaveLength(sure.filter((r) => r.semester != null).length);
  });

  it("matches an existing offering by code before anything else, and names a subject by its code when the timetable has no name", () => {
    const loop = sql.slice(sql.indexOf("do $seed$"));
    expect(loop.indexOf("o.branch = r.branch and o.code = r.code")).toBeLessThan(loop.indexOf("insert into public.subjects"));
    expect(loop.indexOf("where code = r.code")).toBeLessThan(loop.indexOf("insert into public.subjects"));
    expect(loop).toContain("values (r.branch, r.semester, coalesce(r.name, r.code), r.code)");
    expect(loop.match(/on conflict do nothing/g)).toHaveLength(2);
  });

  it("is readable by everyone and writable by no one (seeds only)", () => {
    const policies = [...sql.matchAll(/create policy "([^"]+)" on public\.(\w+) for (select|insert|update|delete|all)/g)];
    expect(policies.map((p) => [p[2], p[3]])).toEqual([["exam_dates", "select"]]);
    expect(sql).toMatch(/create policy "exam dates read" on public\.exam_dates for select using \(true\);/);
    expect(sql).toContain("alter table public.exam_dates enable row level security;");
    expect(sql).toContain("unique (college_id, code, exam)");
  });
});

describe("exam date card", () => {
  it("formats the day and time in India", () => {
    expect(examDay("2026-12-08")).toBe("Tue 8 Dec");
    expect(examDay("2026-11-18")).toBe("Wed 18 Nov");
    expect(examTime("02:00 PM to 5:00 PM")).toBe("14:00-17:00");
    expect(examTime("10:00 AM to 1:00 PM")).toBe("10:00-13:00");
    expect(examTime("Morning")).toBe("Morning");
    expect(todayInIndia(new Date("2026-12-03T19:00:00Z"))).toBe("2026-12-04");
  });

  it("marks a date before today as past and links the source", () => {
    const d = { code: "ME46018", exam: "End-sem Nov-Dec 2026", exam_date: "2026-12-08", session: "10:00 AM to 1:00 PM", source_url: "https://example.org/t.pdf" };
    const before = renderToStaticMarkup(createElement(ExamDates, { dates: [d], now: new Date("2026-12-01T06:00:00Z") }));
    expect(before).toContain("End-sem Nov-Dec 2026: Tue 8 Dec, 10:00-13:00");
    expect(before).toContain('data-past="false"');
    expect(before).toContain('href="https://example.org/t.pdf"');
    expect(before).toContain("Source: college timetable");
    const after = renderToStaticMarkup(createElement(ExamDates, { dates: [d], now: new Date("2026-12-09T06:00:00Z") }));
    expect(after).toContain('data-past="true"');
    expect(renderToStaticMarkup(createElement(ExamDates, { dates: [] }))).toBe("");
  });

  it("mock source returns one fixture date for ME46018 only", async () => {
    const s = createMockSource("ok");
    expect((await s.examDates(["ME46018"], 1)).map((x) => x.exam_date)).toEqual(["2026-11-18"]);
    expect(await s.examDates(["ME46020"], 1)).toEqual([]);
    expect(await createMockSource("empty").examDates(["ME46018"], 1)).toEqual([]);
  });
});
