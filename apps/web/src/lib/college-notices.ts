// Latest exam and academic notices from the college's own public API (sgsits.ac.in/api/v1/notices, no login).
// Read-only, cached for an hour, and every failure becomes "no notices" so the library never breaks on the college site.
export type CollegeNotice = { id: number; title: string; type: string; date: string; url: string | null };

type Raw = { id?: unknown; title?: unknown; notice_type?: unknown; publish_date?: unknown; file_url?: unknown; status?: unknown; pinned?: unknown };

const ORIGIN = "https://www.sgsits.ac.in";
const ENDPOINT = `${ORIGIN}/api/v1/notices?pageSize=60`;
const ACADEMIC = /time\s?table|exam|result|detention|syllabus|scheme|atkt|calendar|schedule|registration|mid\s?term|viva|practical/i;
// staff recruitment and research-admission notices also say "result" or "schedule"; they are not for students
const NOT_FOR_STUDENTS = /scrutiny|shortlist|recruitment|vacanc|walk.?in|advertisement|fellowship|ph\.?d|project associate|stage[- ]?(i|ii|iii)|presentation/i;

/** A link a visitor may follow: the college's own uploads, or any https link. Never javascript: or data:. */
export function noticeUrl(fileUrl: unknown): string | null {
  if (typeof fileUrl !== "string" || !fileUrl.trim()) return null;
  const v = fileUrl.trim();
  if (v.startsWith("/uploads/")) return ORIGIN + v.split("?")[0].replace(/ /g, "%20");
  try {
    const u = new URL(v);
    return u.protocol === "https:" ? u.toString() : null;
  } catch {
    return null;
  }
}

/** Exam notices and anything academic by title, newest first, at most `max`. Pure, so it can be tested. */
export function pickNotices(raw: unknown, max = 6): CollegeNotice[] {
  if (!Array.isArray(raw)) return [];
  const out: CollegeNotice[] = [];
  for (const r of raw as Raw[]) {
    if (!r || typeof r.title !== "string" || typeof r.id !== "number") continue;
    if (typeof r.status === "string" && r.status !== "PUBLISHED") continue;
    const type = typeof r.notice_type === "string" ? r.notice_type : "GENERAL";
    if (NOT_FOR_STUDENTS.test(r.title)) continue;
    if (type !== "EXAM" && !ACADEMIC.test(r.title)) continue;
    const date = typeof r.publish_date === "string" ? r.publish_date.slice(0, 10) : "";
    out.push({ id: r.id, title: r.title.replace(/\s+/g, " ").trim().slice(0, 140), type, date, url: noticeUrl(r.file_url) });
  }
  return out.sort((a, b) => b.date.localeCompare(a.date) || b.id - a.id).slice(0, max);
}

export async function fetchCollegeNotices(max = 6): Promise<CollegeNotice[]> {
  try {
    const res = await fetch(ENDPOINT, { next: { revalidate: 3600 }, signal: AbortSignal.timeout(6000) });
    if (!res.ok) return [];
    const body = (await res.json()) as { data?: { notices?: unknown } };
    return pickNotices(body.data?.notices, max);
  } catch {
    return [];
  }
}
