"use server";

import { revalidatePath } from "next/cache";
import { getDataSource } from "@/lib/data";
import { checkSubmission } from "@/lib/paper-edit";
import { getViewer } from "@/lib/viewer";
import type { SubmitPaperResult } from "@/components/paper/AddPaperForm";

/** Saves a checked paper as pending. The caller must be signed in and onboarded; RLS re-checks author, college and status. */
export async function submitPaperAction(input: unknown): Promise<SubmitPaperResult> {
  const v = await getViewer();
  const p = v?.profile;
  if (!v || !p?.branch || !p.batch || !p.college_id) return { error: "Sign in and finish your profile first." };
  const checked = checkSubmission(input);
  if ("error" in checked) return checked;
  const s = checked.ok;
  try {
    const { id } = await getDataSource().submitPaper({
      subjectId: s.subjectId, collegeId: p.college_id, userId: v.userId, exam: s.exam, year: s.year, files: s.files,
      source: s.source as "pdf-text" | "byok" | "ocr", needsCleanup: s.needsCleanup, questions: s.questions,
    });
    revalidatePath("/mod");
    return { id };
  } catch (e) {
    return { error: e instanceof Error ? e.message : "Saving failed." };
  }
}
