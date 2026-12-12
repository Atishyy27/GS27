// Course study sites, keyed by subject code (an offering's code). Since 3 Dec 2026 they are served by GS27 itself from
// public/study/<code>/ (copied in by scripts/import_study_sites.py), so the iframe is same-origin. Set frame: false
// to show only the link card.
export type StudySiteInfo = { code: string; title: string; url: string; frame: boolean };

export const STUDY_SITES: StudySiteInfo[] = [
  { code: "ME46018", title: "Automobile Engineering study site", url: "/study/me46018", frame: true },
  { code: "ME46020", title: "Finite Element Analysis study site", url: "/study/me46020", frame: true },
  { code: "ME46327", title: "Data Science and Machine Learning study site", url: "/study/me46327", frame: true },
  { code: "ME46220", title: "Computational Fluid Dynamics study site", url: "/study/me46220", frame: true },
  { code: "ME46051", title: "Vibration and Noise Control study site", url: "/study/me46051", frame: true },
];

/** The first code of the subject that has a study site. */
export function studySiteFor(codes: (string | null | undefined)[]): StudySiteInfo | null {
  for (const raw of codes) {
    const code = raw?.replace(/\s+/g, "").toUpperCase();
    const hit = STUDY_SITES.find((s) => s.code === code);
    if (hit) return hit;
  }
  return null;
}
