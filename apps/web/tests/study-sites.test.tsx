import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { STUDY_SITES, studySiteFor } from "@/data/study-sites";
import StudySite from "@/components/library/StudySite";

const PUBLIC = join(__dirname, "..", "public");

describe("study site map", () => {
  it("maps the five subject codes to their GS27 paths", () => {
    expect(studySiteFor(["ME46018"])?.url).toBe("/study/me46018");
    expect(studySiteFor(["ME46020"])?.url).toBe("/study/me46020");
    expect(studySiteFor(["ME46327"])?.url).toBe("/study/me46327");
    expect(studySiteFor(["ME46220"])?.url).toBe("/study/me46220");
    expect(studySiteFor(["ME46051"])?.url).toBe("/study/me46051");
  });

  it("ignores case, spaces and empty codes, and returns null for other subjects", () => {
    expect(studySiteFor([null, " me 46018 "])?.code).toBe("ME46018");
    expect(studySiteFor(["ME26011", undefined])).toBeNull();
    expect(studySiteFor([])).toBeNull();
  });

  it("only lists same-origin /study paths named after the code", () => {
    for (const s of STUDY_SITES) expect(s.url).toBe(`/study/${s.code.toLowerCase()}`);
  });
});

describe("imported study site files", () => {
  for (const s of STUDY_SITES) {
    const dir = join(PUBLIC, s.url);

    it(`${s.code}: index.html, the engine and the data it loads are all in public${s.url}`, () => {
      const index = readFileSync(join(dir, "index.html"), "utf8");
      expect(existsSync(join(dir, "assets", "app.js"))).toBe(true);
      // index.html loads these by relative path; a missing one leaves the site stuck on its loading screen
      const listed = /window\.ME_DATA = (\[[^\]]*\])/.exec(index);
      expect(listed).not.toBeNull();
      for (const f of JSON.parse(listed![1]) as string[]) expect(existsSync(join(dir, f.split("?")[0])), f).toBe(true); // ?v= is a cache tag
    });

    it(`${s.code}: the old per-site progress sync is off`, () => {
      const app = readFileSync(join(dir, "assets", "app.js"), "utf8");
      expect(app).toContain("const SYNC_ON = false;");
      expect(app).not.toMatch(/const SYNC_ON = \/\^https/);
    });

    it(`${s.code}: no deploy-only files were copied`, () => {
      for (const f of [".vercel", "vercel.json", "api", "package.json"]) expect(existsSync(join(dir, f)), f).toBe(false);
    });
  }
});

describe("StudySite card", () => {
  const site = STUDY_SITES[0];

  it("always shows the link card, opening in a new tab without referrer", () => {
    const html = renderToStaticMarkup(<StudySite site={site} />);
    expect(html).toContain(`href="${site.url}"`);
    expect(html).toContain('target="_blank"');
    expect(html).toContain('rel="noopener noreferrer"');
    expect(html).toContain("Open in new tab");
  });

  it("does not load the iframe until the details is opened", () => {
    const html = renderToStaticMarkup(<StudySite site={site} />);
    expect(html).toContain("<details");
    expect(html).not.toContain("<iframe");
  });

  it("shows only the link card when frame is false", () => {
    const html = renderToStaticMarkup(<StudySite site={{ ...site, frame: false }} />);
    expect(html).toContain("Open in new tab");
    expect(html).not.toContain("<details");
    expect(html).not.toContain("<iframe");
  });
});
