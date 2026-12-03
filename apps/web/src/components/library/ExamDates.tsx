import type { ExamDate } from "@/lib/data/types";

const TZ = "Asia/Kolkata";

/** "2026-11-18" -> "Wed 18 Nov", read as a calendar day in India. */
export function examDay(isoDate: string): string {
  const d = new Date(`${isoDate}T12:00:00+05:30`);
  const part = (o: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat("en-GB", { timeZone: TZ, ...o }).format(d);
  return `${part({ weekday: "short" })} ${part({ day: "numeric" })} ${part({ month: "short" })}`;
}

/** "02:00 PM to 5:00 PM" -> "14:00-17:00". Anything else is shown as printed. */
export function examTime(session: string | null): string | null {
  if (!session) return null;
  const m = session.match(/^\s*(\d{1,2}):(\d{2})\s*(AM|PM)\s*(?:to|-)\s*(\d{1,2}):(\d{2})\s*(AM|PM)\s*$/i);
  if (!m) return session.trim();
  const h24 = (h: string, ap: string) => String((Number(h) % 12) + (ap.toUpperCase() === "PM" ? 12 : 0)).padStart(2, "0");
  return `${h24(m[1], m[3])}:${m[2]}-${h24(m[4], m[6])}:${m[5]}`;
}

/** Today's calendar date in India as YYYY-MM-DD. */
export function todayInIndia(now = new Date()): string {
  return new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(now);
}

export default function ExamDates({ dates, error, now }: { dates: ExamDate[]; error?: string | null; now?: Date }) {
  if (error) return <section className="mt-4"><p role="alert" className="text-sm text-accent">Could not load the exam date. Try again in a minute.</p></section>;
  if (dates.length === 0) return null;
  const today = todayInIndia(now);
  return (
    <section className="mt-4 flex flex-col gap-2" aria-label="Exam dates">
      {dates.map((d) => {
        const past = d.exam_date < today;
        const time = examTime(d.session);
        return (
          <article key={`${d.code}-${d.exam}`} data-past={past ? "true" : "false"}
            className={`rounded-2xl border p-4 ${past ? "border-white/10 bg-card opacity-60" : "border-accent/40 bg-accent/5"}`}>
            <p className="break-words font-semibold">
              {d.exam}: {examDay(d.exam_date)}{time && <>, {time}</>}
              {past && <span className="ml-2 rounded-full border border-white/15 px-2 py-0.5 text-[11px] font-normal text-dim">past</span>}
            </p>
            <p className="mt-1 text-xs text-dim">
              {d.code}
              {d.source_url && <>{" · "}<a href={d.source_url} target="_blank" rel="noopener noreferrer" className="text-accent hover:underline">Source: college timetable</a></>}
            </p>
          </article>
        );
      })}
    </section>
  );
}
