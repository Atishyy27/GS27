import { notFound } from "next/navigation";
import { createMockSource } from "@/lib/data/mock";
import { load } from "@/lib/data";
import PendingPapersView from "@/components/paper/PendingPapersView";
import { mockReviewPaper } from "../actions";

// The pending-papers part of /mod on the in-memory mock source, for the browser tests. Exists only when GS27_MOCK is set.
export const dynamic = "force-dynamic";

export default async function MockMod() {
  if (!process.env.GS27_MOCK) notFound();
  const { data, error } = await load(() => createMockSource("ok", 0).pendingPapers(1));
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-4 pb-16 pt-20">
      <p className="text-xs font-bold tracking-[0.2em] text-accent">MODERATION · MOCK</p>
      <h1 className="mt-2 text-3xl font-extrabold">Review queue</h1>
      <PendingPapersView papers={data ?? []} error={error} reviewAction={mockReviewPaper} />
    </main>
  );
}
