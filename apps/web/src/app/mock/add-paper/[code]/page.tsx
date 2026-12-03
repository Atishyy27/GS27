import { notFound } from "next/navigation";
import AddPaperForm from "@/components/paper/AddPaperForm";
import { mockSubmitPaper } from "../../actions";

// The add-paper flow wired to the in-memory mock source, for the browser tests. Exists only when GS27_MOCK is set.
export const dynamic = "force-dynamic";

export default async function MockAddPaper({ params }: { params: Promise<{ code: string }> }) {
  if (!process.env.GS27_MOCK) notFound();
  const upper = (await params).code.toUpperCase();
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-4 pb-16 pt-24">
      <h1 className="text-3xl font-extrabold">Add a past paper</h1>
      <p className="mt-2 text-sm text-dim">Sample subject · {upper}. Upload photos or a PDF, check the questions, send it for review.</p>
      <AddPaperForm subjectId={1} subjectCode={upper} mock submitAction={mockSubmitPaper} doneHref="/mock/mod" doneLabel="Open the mock mod queue" />
    </main>
  );
}
