"use server";

import { revalidatePath } from "next/cache";
import { createMockSource } from "@/lib/data/mock";
import { checkSubmission } from "@/lib/paper-edit";
import type { SubmitPaperResult } from "@/components/paper/AddPaperForm";

// Server actions for the mock-only routes (browser tests). They refuse to run unless GS27_MOCK is set, so in
// production they are dead endpoints that touch nothing.

export async function mockSubmitPaper(input: unknown): Promise<SubmitPaperResult> {
  if (!process.env.GS27_MOCK) return { error: "Not available." };
  const checked = checkSubmission(input);
  if ("error" in checked) return checked;
  const s = checked.ok;
  try {
    const { id } = await createMockSource("ok", 0).submitPaper({
      subjectId: s.subjectId, collegeId: 1, userId: "mock-student", exam: s.exam, year: s.year, files: s.files,
      source: s.source as "pdf-text" | "byok" | "ocr", needsCleanup: s.needsCleanup, questions: s.questions,
    });
    revalidatePath("/mock/mod");
    return { id };
  } catch (e) {
    return { error: e instanceof Error ? e.message : "Saving failed." };
  }
}

export async function mockReviewPaper(formData: FormData): Promise<void> {
  if (!process.env.GS27_MOCK) return;
  const paperId = Number(formData.get("paperId"));
  const decision = formData.get("decision");
  if (!Number.isInteger(paperId) || (decision !== "published" && decision !== "rejected")) return;
  await createMockSource("ok", 0).reviewPaper(paperId, decision, "mock-mod").catch(() => undefined);
  revalidatePath("/mock/mod");
}
