import { expect, test } from "@playwright/test";

// The real course study sites served from public/study/<code>: does each one boot fully on GS27, on its own and
// inside the subject page frame? "Booted" = the loading screen is gone, no data file failed, no same-origin 404.
const CODES = ["ME46018", "ME46020", "ME46327"];

for (const code of CODES) {
  const path = `/study/${code.toLowerCase()}`;

  test(`${code}: ${path} redirects to index.html and the engine boots with every file`, async ({ page }) => {
    test.setTimeout(60_000);
    const failed: string[] = [];
    const errors: string[] = [];
    page.on("response", (r) => {
      if (r.status() >= 400 && r.url().startsWith("http://127.0.0.1")) failed.push(`${r.status()} ${r.url()}`);
    });
    page.on("pageerror", (e) => errors.push(e.message));

    await page.goto(path);
    await expect(page).toHaveURL(new RegExp(`${path}/index\\.html$`));
    await expect(page.locator("#main .boot")).toHaveCount(0, { timeout: 30_000 });
    await expect(page.locator("#main")).not.toBeEmpty();
    expect(await page.evaluate(() => (window as unknown as { ME_MISSING: string[] }).ME_MISSING)).toEqual([]);
    await page.waitForLoadState("networkidle");
    expect(failed).toEqual([]);
    expect(errors).toEqual([]);
  });

  test(`${code}: renders inside the subject page frame`, async ({ page }) => {
    test.setTimeout(60_000);
    await page.goto(`/mock/subject/${code}`);
    await page.getByText("Study here").click();
    const frame = page.frameLocator("iframe");
    await expect(frame.locator("#main")).toBeVisible({ timeout: 30_000 });
    await expect(frame.locator("#main .boot")).toHaveCount(0, { timeout: 30_000 });
  });
}
