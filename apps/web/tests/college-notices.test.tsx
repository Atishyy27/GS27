import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { noticeUrl, pickNotices } from "@/lib/college-notices";
import { NoticeList } from "@/components/library/CollegeNotices";

const n = (id: number, title: string, type = "GENERAL", date = "2026-12-01", file_url: unknown = "/uploads/notices/a b.pdf", status = "PUBLISHED") =>
  ({ id, title, notice_type: type, publish_date: `${date}T00:00:00.000Z`, file_url, status });

describe("noticeUrl", () => {
  it("prefixes the college's own uploads and encodes spaces", () => {
    expect(noticeUrl("/uploads/notices/a b.pdf")).toBe("https://www.sgsits.ac.in/uploads/notices/a%20b.pdf");
  });
  it("allows https links and refuses javascript:, data:, http: and junk", () => {
    expect(noticeUrl("https://forms.gle/abc")).toBe("https://forms.gle/abc");
    for (const bad of ["javascript:alert(1)", "data:text/html,x", "http://example.com/x", "//evil.com/x", "", null, undefined, 5]) expect(noticeUrl(bad)).toBeNull();
  });
});

describe("pickNotices", () => {
  const raw = [
    n(1, "First Year B.Tech Practical Time Table", "EXAM", "2026-12-02"),
    n(2, "Scholarship circular for ST category", "GENERAL", "2026-12-05"),
    n(3, "Updated Final Time Table Nov-Dec2026 Exam", "GENERAL", "2026-11-14"),
    n(4, "Detention list II year", "GENERAL", "2026-11-02"),
    n(5, "Draft exam notice", "EXAM", "2026-12-06", "/uploads/x.pdf", "DRAFT"),
    n(6, "Mid term test schedule", "GENERAL", "2026-12-02", null),
    n(7, "Scrutiny Result: Stage-I to Stage-II Shortlisting - Electrical Engineering", "GENERAL", "2026-12-06"),
    n(8, "Revised Schedule of Stage-2 presentation for Electrical", "GENERAL", "2026-12-03"),
  ];
  it("keeps exam notices and academic titles, drops recruitment, the rest and unpublished ones, newest first", () => {
    const got = pickNotices(raw, 10);
    expect(got.map((x) => x.id)).toEqual([6, 1, 3, 4]);
  });
  it("respects the limit, and a missing file gives no link", () => {
    expect(pickNotices(raw, 2).map((x) => x.id)).toEqual([6, 1]);
    expect(pickNotices(raw, 10)[0].url).toBeNull();
  });
  it("returns nothing for a bad payload instead of throwing", () => {
    for (const bad of [null, undefined, {}, "x", [null, 3, { id: "7" }]]) expect(pickNotices(bad)).toEqual([]);
  });
});

describe("NoticeList", () => {
  it("renders nothing when empty, and escapes titles", () => {
    expect(renderToStaticMarkup(<NoticeList notices={[]} />)).toBe("");
    const html = renderToStaticMarkup(<NoticeList notices={[{ id: 1, title: "<img src=x onerror=1>", type: "EXAM", date: "2026-12-02", url: "https://www.sgsits.ac.in/uploads/a.pdf" }]} />);
    expect(html).not.toContain("<img");
    expect(html).toContain('rel="noopener noreferrer"');
    expect(html).toContain("From the college");
  });
});
