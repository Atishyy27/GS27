import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

// 0017 is never applied here, so its row-level-security rules are checked as text (same approach as policies.test.ts).
const read = (f: string) => readFileSync(new URL(`../supabase/migrations/${f}`, import.meta.url), "utf8").replace(/\r\n/g, "\n");
const sql0012 = read("0012_pyq.sql");
const sql = read("0017_paper_review.sql");
const flat = (s: string) => s.replace(/\s+/g, " ").trim();

type Policy = { name: string; table: string; op: string; body: string };
function policies(text: string): Policy[] {
  const out: Policy[] = [];
  const re = /create policy "([^"]+)" on (?:public|storage)\.(\w+) for (select|insert|update|delete)(?: to \w+)?([\s\S]*?);\n/g;
  for (const m of text.matchAll(re)) out.push({ name: m[1], table: m[2], op: m[3], body: flat(m[4]) });
  return out;
}

/** The policies in force after 0012 then 0017: a drop removes by name, a create (re)adds. */
function effective(): Map<string, Policy> {
  const live = new Map<string, Policy>();
  for (const p of policies(sql0012)) live.set(`${p.table}:${p.name}`, p);
  for (const m of sql.matchAll(/drop policy if exists "([^"]+)" on public\.(\w+);/g)) live.delete(`${m[2]}:${m[1]}`);
  for (const p of policies(sql)) live.set(`${p.table}:${p.name}`, p);
  return live;
}

describe("0017_paper_review.sql", () => {
  const live = effective();
  const get = (table: string, name: string) => live.get(`${table}:${name}`);

  it("adds the review columns with the agreed checks and defaults", () => {
    const s = flat(sql);
    expect(s).toContain("add column status text not null default 'pending' check (status in ('pending', 'published', 'rejected'))");
    expect(s).toContain("add column files text[] not null default '{}'");
    expect(s).toContain("add column extract_source text check (extract_source in ('pdf-text', 'byok', 'ocr'))");
    expect(s).toContain("add column needs_cleanup boolean not null default false");
    expect(s).toContain("add column reviewed_by uuid references public.profiles(id) on delete set null");
    expect(s).toContain("add column reviewed_at timestamptz");
  });

  it("publishes every paper that existed before (the hand-seeded ones), after adding the column", () => {
    const add = sql.indexOf("add column status");
    const upd = sql.indexOf("update public.papers set status = 'published';");
    expect(upd).toBeGreaterThan(add);
  });

  it("removes the old read-all policies on papers, questions and links", () => {
    for (const t of ["papers", "questions", "question_links"]) {
      const reads = [...live.values()].filter((p) => p.table === t && p.op === "select");
      expect(reads.length, t).toBe(1);
      expect(reads[0].body, t).not.toMatch(/using \(true\)/);
    }
  });

  it("papers are readable when published, by their uploader, or by a mod of their college", () => {
    expect(get("papers", "papers read")!.body).toBe(
      "using (status = 'published' or created_by = auth.uid() or public.is_mod_of(college_id))");
  });

  it("questions, links and solutions follow their paper", () => {
    expect(get("questions", "questions read")!.body).toBe("using (public.paper_visible(paper_id))");
    expect(get("question_links", "links read")!.body).toContain("public.question_visible(from_id) and public.question_visible(to_id)");
    const sol = get("solutions", "solutions read")!.body;
    expect(sol).toContain("public.question_visible(question_id)");
    expect(sol).toContain("status = 'published' or author_id = auth.uid()"); // the 0012 rule is kept inside
  });

  it("the visibility helpers are security definer with a fixed search_path", () => {
    for (const fn of ["paper_visible", "question_visible", "is_my_pending_paper"]) {
      const m = new RegExp(`create or replace function public\\.${fn}\\([^)]*\\) returns boolean language sql stable security definer\\s+set search_path = public`).exec(sql);
      expect(m, fn).not.toBeNull();
    }
  });

  it("students insert papers only as pending, unreviewed, their own, their college", () => {
    const b = get("papers", "papers add")!.body;
    for (const part of ["public.is_onboarded()", "created_by = auth.uid()", "college_id = public.my_college()", "status = 'pending'", "reviewed_by is null"]) {
      expect(b).toContain(part);
    }
  });

  it("students insert questions only into their own pending paper", () => {
    const b = get("questions", "questions add")!.body;
    expect(b).toContain("created_by = auth.uid()");
    expect(b).toContain("public.is_my_pending_paper(paper_id)");
    expect(sql).toMatch(/is_my_pending_paper[\s\S]*?created_by = auth\.uid\(\) and status = 'pending'/);
  });

  it("only mods can change a paper's status; the uploader can only delete while it is pending", () => {
    const updates = [...live.values()].filter((p) => p.table === "papers" && p.op === "update");
    expect(updates.map((p) => p.name)).toEqual(["papers mod"]);
    expect(updates[0].body).toContain("public.is_mod_of(college_id)");
    expect(get("papers", "papers own pending delete")!.body).toBe("using (created_by = auth.uid() and status = 'pending')");
  });

  it("keeps the 0012 write policies it does not replace", () => {
    for (const [t, n] of [["papers", "papers mod delete"], ["questions", "questions mod"], ["questions", "questions mod delete"],
      ["question_links", "links add"], ["solutions", "solutions add"], ["solutions", "solutions admin"]]) {
      expect(get(t, n), `${t}: ${n}`).toBeDefined();
    }
  });

  it("only drops policies it recreates", () => {
    const dropped = [...sql.matchAll(/drop policy if exists "([^"]+)" on public\.(\w+);/g)].map((m) => `${m[2]}:${m[1]}`);
    const created = new Set(policies(sql).map((p) => `${p.table}:${p.name}`));
    for (const d of dropped) expect(created.has(d), d).toBe(true);
  });

  it("keeps exam names unique only among published papers, so a pending or rejected upload never blocks one", () => {
    expect(sql).toMatch(/drop constraint if exists papers_subject_id_exam_key/);
    expect(sql).toMatch(/create unique index papers_published_exam on public\.papers \(subject_id, exam\) where status = 'published'/);
  });

  it("lets onboarded users upload paper originals only under library/papers/", () => {
    const p = get("objects", "library paper upload")!;
    expect(p.op).toBe("insert");
    expect(p.body).toContain("bucket_id = 'library'");
    expect(p.body).toContain("(storage.foldername(name))[1] = 'papers'");
    expect(p.body).toContain("public.is_onboarded()");
  });
});
