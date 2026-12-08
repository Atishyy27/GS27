import { fetchCollegeNotices, type CollegeNotice } from "@/lib/college-notices";

const fmt = (iso: string) =>
  iso ? new Date(iso + "T00:00:00Z").toLocaleDateString("en-IN", { day: "numeric", month: "short", timeZone: "UTC" }) : "";

export function NoticeList({ notices }: { notices: CollegeNotice[] }) {
  if (!notices.length) return null;
  return (
    <section className="mt-6 rounded-2xl border border-white/10 bg-card p-4" aria-label="From the college">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="font-bold">From the college</h2>
        <p className="text-xs text-dim">Latest exam notices, straight from sgsits.ac.in, refreshed hourly</p>
      </div>
      <ul className="mt-3 flex flex-col gap-2">
        {notices.map((n) => (
          <li key={n.id} className="flex items-baseline gap-3 text-sm">
            <span className="w-14 shrink-0 text-xs text-faint">{fmt(n.date)}</span>
            {n.url ? (
              <a href={n.url} target="_blank" rel="noopener noreferrer" className="min-w-0 break-words hover:text-accent">
                {n.title} <span className="text-dim">↗</span>
              </a>
            ) : (
              <span className="min-w-0 break-words">{n.title}</span>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Server component: fetches on the server, so a slow or down college site never blocks the page (render it inside Suspense). */
export default async function CollegeNotices() {
  return <NoticeList notices={await fetchCollegeNotices()} />;
}
