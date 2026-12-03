import { expect, test, type Page } from "@playwright/test";
import { mkdirSync } from "node:fs";
import { join } from "node:path";

// The add-paper flow on the in-memory mock source (production build, GS27_MOCK=1). The fixture PDF has a real text layer,
// so extraction takes the pdf.js path: no OCR and no Gemini call happens here. Regenerate it with e2e/fixtures/make-paper-pdf.mjs.
const PDF = join(__dirname, "fixtures", "paper-2q.pdf");
const SHOTS = "e2e-shots";
mkdirSync(SHOTS, { recursive: true });

const noSideScroll = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth);

test.beforeEach(async ({ page }) => {
  // belt and braces: a browser test must never reach a real AI provider or a real Supabase
  await page.route(/generativelanguage\.googleapis\.com|supabase\.co/, (route) => route.abort());
});

test("upload a PDF, edit marks, submit, approve as mod, see it on the subject page", async ({ page }) => {
  const exam = `MST-I August 2024 run ${Date.now()}`; // unique, so a retry does not hit the one-paper-per-exam rule

  await page.goto("/mock/add-paper/ME46018");
  await expect(page.getByRole("link", { name: "How to add your own AI key" })).toHaveAttribute("href", "/me");
  await page.getByLabel("Photos or PDF of the paper, in page order").setInputFiles(PDF);
  await expect(page.getByRole("list", { name: "Chosen files" })).toContainText("paper-2q.pdf");
  await page.getByRole("button", { name: "Read the paper" }).click();

  await expect(page.getByText("Read from the PDF text")).toBeVisible({ timeout: 30_000 });
  await expect(page.getByLabel("Subject code")).toHaveValue("ME46018");
  await expect(page.getByLabel("Year")).toHaveValue("2024");
  await expect(page.getByLabel("Text of question 1")).toHaveValue(/ladder frame/);
  await expect(page.getByLabel("Text of question 2")).toHaveValue(/Ackerman principle/);
  await expect(page.getByLabel("Text of question 3")).toHaveCount(0);
  await expect(page.getByLabel("Marks for question 1")).toHaveValue("7");

  await page.getByLabel("Marks for question 1").fill("9");
  await page.getByLabel("Exam").fill(exam);
  await page.screenshot({ path: `${SHOTS}/add-paper-confirm.jpg`, type: "jpeg", quality: 55, fullPage: true });
  await page.getByRole("button", { name: "Send for review" }).click();
  await expect(page.getByRole("heading", { name: "Sent for review" })).toBeVisible();

  // not public yet
  await page.goto("/mock/subject/ME46018");
  await expect(page.getByText("Explain the role of a ladder frame")).toHaveCount(0);

  await page.goto("/mock/mod");
  const card = page.getByRole("listitem").filter({ hasText: exam });
  await expect(card).toBeVisible();
  await expect(card).toContainText("read by PDF text");
  await expect(card).toContainText("9 marks");
  await expect(card).toContainText("8 marks");
  await expect(card.getByRole("link", { name: "original page 1" })).toBeVisible();
  await expect(card).not.toContainText("needs cleanup");
  await card.getByRole("button", { name: "Approve" }).click();
  await expect(page.getByRole("listitem").filter({ hasText: exam })).toHaveCount(0);

  await page.goto("/mock/subject/ME46018");
  const q1 = page.getByRole("article").filter({ hasText: "Explain the role of a ladder frame" });
  await expect(q1).toBeVisible();
  await expect(q1).toContainText("9 marks");
  await expect(page.getByText("Describe the Ackerman principle of steering")).toBeVisible();
});

test("the confirm screen can add, remove and reorder questions", async ({ page }) => {
  await page.goto("/mock/add-paper/ME46018");
  await page.getByLabel("Photos or PDF of the paper, in page order").setInputFiles(PDF);
  await page.getByRole("button", { name: "Read the paper" }).click();
  await expect(page.getByText("Read from the PDF text")).toBeVisible({ timeout: 30_000 });

  await page.getByRole("button", { name: "Move question 2 up" }).click();
  await expect(page.getByLabel("Text of question 1")).toHaveValue(/Ackerman/);
  await page.getByRole("button", { name: "+ Add a question below" }).first().click();
  await expect(page.getByLabel("Text of question 3")).toHaveCount(1);
  await page.getByRole("button", { name: "Remove question 2" }).click();
  await expect(page.getByLabel("Text of question 3")).toHaveCount(0);
  await expect(page.getByLabel("Text of question 2")).toHaveValue(/ladder frame/);

  await page.getByLabel("Exam").fill("");
  await page.getByRole("button", { name: "Send for review" }).click();
  await expect(page.getByText("Give the exam name")).toBeVisible();
});

test.describe("at 360 px", () => {
  test.use({ viewport: { width: 360, height: 740 } });

  test("no sideways scroll on the pick and confirm screens", async ({ page }) => {
    await page.goto("/mock/add-paper/ME46018");
    expect(await noSideScroll(page)).toBe(true);
    await page.getByLabel("Photos or PDF of the paper, in page order").setInputFiles(PDF);
    await page.getByRole("button", { name: "Read the paper" }).click();
    await expect(page.getByText("Read from the PDF text")).toBeVisible({ timeout: 30_000 });
    expect(await noSideScroll(page)).toBe(true);
    await page.screenshot({ path: `${SHOTS}/add-paper-360.jpg`, type: "jpeg", quality: 55, fullPage: true });
  });
});
