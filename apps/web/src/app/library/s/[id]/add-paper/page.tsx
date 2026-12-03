import Link from "next/link";
import { notFound } from "next/navigation";
import { createClient, hasSupabase } from "@/lib/supabase/server";
import { getViewer } from "@/lib/viewer";
import { getCollege } from "@/lib/college";
import NotConfigured from "@/components/library/NotConfigured";
import AddPaperForm from "@/components/paper/AddPaperForm";
import { submitPaperAction } from "./actions";

export const metadata = { title: "Add a past paper · GS27" };

export default async function AddPaper({ params }: { params: Promise<{ id: string }> }) {
  const id = Number((await params).id);
  if (!Number.isInteger(id) || id < 1) notFound();
  if (!hasSupabase) {
    return <main className="mx-auto w-full max-w-3xl flex-1 px-4 pt-24"><h1 className="text-3xl font-extrabold">Add a past paper</h1><NotConfigured /></main>;
  }

  const supabase = await createClient();
  const { data: subject } = await supabase.from("subjects").select("id, name").eq("id", id).maybeSingle();
  if (!subject) notFound();
  const [v, college, { data: offs }] = await Promise.all([
    getViewer(), getCollege(), supabase.from("subject_offerings").select("college_id, code").eq("subject_id", id),
  ]);
  const code = (offs ?? []).find((o) => o.college_id === college.id)?.code as string | null | undefined;
  const onboarded = Boolean(v?.profile?.branch && v?.profile?.batch && v?.profile?.college_id);
  const here = `/library/s/${id}/add-paper`;

  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-4 pb-16 pt-24">
      <nav className="text-xs text-dim"><Link href={`/library/s/${id}`} className="hover:text-fg">← {subject.name}</Link></nav>
      <h1 className="mt-2 text-3xl font-extrabold">Add a past paper</h1>
      <p className="mt-2 text-sm text-dim">{subject.name}{code ? ` · ${code}` : ""}. Upload photos or a PDF, check the questions, send it for review.</p>
      {onboarded ? (
        <AddPaperForm subjectId={id} subjectCode={code ?? null} submitAction={submitPaperAction} doneHref={`/library/s/${id}`} doneLabel="Back to the subject" />
      ) : (
        <p className="mt-6 text-sm text-dim">
          <Link href={v ? `/onboarding?next=${here}` : `/login?next=${here}`} className="text-accent hover:underline">
            {v ? "Finish your profile" : "Sign in"}
          </Link>{" "}to add a past paper.
        </p>
      )}
    </main>
  );
}
