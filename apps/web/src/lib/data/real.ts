import { createClient } from "@/lib/supabase/server";
import type { DataSource, ExamDate, PastQuestion, PendingPaper, Syllabus } from "./types";

type Row = Omit<PastQuestion, "repeats">;

export const realSource: DataSource = {
  async pastQuestions(subjectId) {
    const supabase = await createClient();
    const { data, error } = await supabase.from("questions")
      .select("id, q_no, part, is_or, marks, unit, text, papers!inner(exam, year, subject_id), solutions(body_md, version, status)")
      .eq("papers.subject_id", subjectId);
    if (error) throw new Error(error.message);
    const qs = ((data ?? []) as unknown as Row[]).slice().sort((a, b) =>
      (a.unit ?? 0) - (b.unit ?? 0) || (b.papers?.year ?? 0) - (a.papers?.year ?? 0) || a.q_no - b.q_no || a.part.localeCompare(b.part));

    const ids = qs.map((q) => q.id);
    const linked = new Map<number, Set<number>>();
    if (ids.length) {
      const { data: links, error: linkError } = await supabase.from("question_links").select("from_id, to_id")
        .or(`from_id.in.(${ids.join(",")}),to_id.in.(${ids.join(",")})`);
      if (linkError) throw new Error(linkError.message);
      for (const l of links ?? []) {
        for (const [a, b] of [[l.from_id, l.to_id], [l.to_id, l.from_id]]) {
          if (!linked.has(a)) linked.set(a, new Set());
          linked.get(a)!.add(b);
        }
      }
    }
    return qs.map((q) => ({ ...q, repeats: linked.get(q.id)?.size ?? 0 }));
  },

  async syllabi(codes, collegeId) {
    if (!codes.length) return [];
    const supabase = await createClient();
    const { data, error } = await supabase.from("subject_syllabus")
      .select("id, branch, code, name, scheme_year, ltp, credits_total, prerequisites, units, source_url, source_page, source_note")
      .eq("college_id", collegeId).in("code", codes).order("scheme_year", { ascending: false });
    if (error) throw new Error(error.message);
    return (data ?? []) as unknown as Syllabus[];
  },

  async examDates(codes, collegeId) {
    const wanted = [...new Set(codes.map((c) => c.replace(/\s+/g, "").toUpperCase()))].filter(Boolean);
    if (!wanted.length) return [];
    const supabase = await createClient();
    const { data, error } = await supabase.from("exam_dates")
      .select("code, exam, exam_date, session, source_url")
      .eq("college_id", collegeId).in("code", wanted).order("exam_date", { ascending: true });
    if (error) throw new Error(error.message);
    return (data ?? []) as ExamDate[];
  },
  async submitPaper(input) {
    const supabase = await createClient();
    const { data: paper, error } = await supabase.from("papers").insert({
      subject_id: input.subjectId, college_id: input.collegeId, exam: input.exam, year: input.year, created_by: input.userId,
      status: "pending", files: input.files, extract_source: input.source, needs_cleanup: input.needsCleanup,
    }).select("id").single();
    if (error) throw new Error(error.message); // duplicates are only checked among published papers (0017), so a pending one never blocks this
    const id = paper.id as number;
    const rows = input.questions.map((q, i) => ({
      paper_id: id, ext_id: `u${id}-${q.q_no}${q.part}${q.is_or ? "-or" : ""}-${i + 1}`, q_no: q.q_no, part: q.part,
      is_or: q.is_or, marks: q.marks, text: q.text, created_by: input.userId,
    }));
    const { error: qError } = await supabase.from("questions").insert(rows);
    if (qError) {
      await supabase.from("papers").delete().eq("id", id); // "papers own pending delete" allows this
      throw new Error(qError.message);
    }
    return { id };
  },

  async pendingPapers(collegeId) {
    const supabase = await createClient();
    const { data, error } = await supabase.from("papers")
      .select("id, subject_id, exam, year, status, files, extract_source, needs_cleanup, created_at, created_by, subjects(name), questions(q_no, part, is_or, marks, text)")
      .eq("college_id", collegeId).eq("status", "pending").order("created_at", { ascending: true }).limit(100);
    if (error) throw new Error(error.message);
    type Row = {
      id: number; subject_id: number; exam: string; year: number; status: PendingPaper["status"]; files: string[]; extract_source: PendingPaper["source"];
      needs_cleanup: boolean; created_at: string; created_by: string | null; subjects: { name: string } | null; questions: PendingPaper["questions"];
    };
    const rows = (data ?? []) as unknown as Row[];
    const uploaderIds = [...new Set(rows.map((r) => r.created_by).filter((x): x is string => Boolean(x)))];
    const { data: profs } = uploaderIds.length ? await supabase.from("profiles").select("id, handle").in("id", uploaderIds) : { data: [] };
    const handle = new Map(((profs as { id: string; handle: string }[] | null) ?? []).map((p) => [p.id, p.handle]));
    return rows.map((r) => ({
      id: r.id, subjectId: r.subject_id, subjectName: r.subjects?.name ?? `subject #${r.subject_id}`, exam: r.exam, year: r.year,
      status: r.status, uploader: r.created_by ? handle.get(r.created_by) ?? null : null, source: r.extract_source,
      needsCleanup: r.needs_cleanup, createdAt: r.created_at,
      files: (r.files ?? []).map((path) => ({ path, url: supabase.storage.from("library").getPublicUrl(path).data.publicUrl })),
      questions: (r.questions ?? []).slice().sort((a, b) => a.q_no - b.q_no || a.part.localeCompare(b.part) || Number(a.is_or) - Number(b.is_or)),
    }));
  },

  async reviewPaper(paperId, status, reviewerId) {
    const supabase = await createClient();
    const { data, error } = await supabase.from("papers")
      .update({ status, reviewed_by: reviewerId, reviewed_at: new Date().toISOString() })
      .eq("id", paperId).eq("status", "pending").select("id");
    if (error) throw new Error(error.code === "23505" ? "A published paper for this exam already exists for this subject. Reject this one, or ask the uploader to fix the exam name." : error.message);
    if (!data?.length) throw new Error("Paper not found, already reviewed, or not your college.");
  },
};
