import { expect, test, type Page } from "@playwright/test";

// Runs against the production build with GS27_MOCK=1 (no Supabase). The mock source has one exam date, for ME46018.
const noSideScroll = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth);

test.beforeEach(async ({ page }) => {
  await page.route(/\/study\/me46\d{3}(\/.*)?$/, (route) => route.fulfill({ contentType: "text/html", body: "<body>stub</body>" }));
});

for (const size of [{ name: "desktop", width: 1280, height: 900 }, { name: "360", width: 360, height: 740 }]) {
  test.describe(`exam date card at ${size.name}`, () => {
    test.use({ viewport: { width: size.width, height: size.height } });

    test("ME46018 shows its end-sem date, time and source", async ({ page }) => {
      await page.goto("/mock/subject/ME46018");
      const card = page.getByLabel("Exam dates");
      await expect(card.getByText("End-sem Nov-Dec 2026: Wed 18 Nov, 14:00-17:00")).toBeVisible();
      await expect(card.getByRole("link", { name: "Source: college timetable" })).toHaveAttribute("href", /^https:\/\//);
      expect(await noSideScroll(page)).toBe(true);
    });

    test("a subject with no date shows no card", async ({ page }) => {
      await page.goto("/mock/subject/ME46020");
      await expect(page.getByLabel("Exam dates")).toHaveCount(0);
      expect(await noSideScroll(page)).toBe(true);
    });
  });
}

test("mocked 500: the card says so instead of hiding", async ({ page }) => {
  await page.goto("/mock/subject/ME46018?mode=error");
  await expect(page.getByText("Could not load the exam date")).toBeVisible();
});
