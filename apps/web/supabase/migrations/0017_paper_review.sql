-- Student-submitted papers (plans/paper-to-text.md, phase 2). A student uploads photos or a PDF, the browser turns them
-- into questions, the student checks them, and the paper is saved as 'pending'. Nothing is public until a mod of the
-- paper's college approves it. Questions, solutions and links follow their paper's visibility.

alter table public.papers
  add column status text not null default 'pending' check (status in ('pending', 'published', 'rejected')),
  add column files text[] not null default '{}',           -- storage paths of the uploaded originals (library bucket)
  add column extract_source text check (extract_source in ('pdf-text', 'byok', 'ocr')),
  add column needs_cleanup boolean not null default false, -- true when the text came from the free OCR rough draft
  add column reviewed_by uuid references public.profiles(id) on delete set null,
  add column reviewed_at timestamptz;

-- every paper that exists before this migration was seeded by hand from verified packs
update public.papers set status = 'published';

create index on public.papers (college_id, status);

-- 0012's unique (subject_id, exam) would let one pending or rejected upload block that exam for everyone, forever.
-- Only published papers must be unique; a duplicate is caught when a mod approves it. Seeds that upsert papers
-- from now on use: on conflict (subject_id, exam) where status = 'published'.
alter table public.papers drop constraint if exists papers_subject_id_exam_key;
create unique index papers_published_exam on public.papers (subject_id, exam) where status = 'published';

-- ---------- helpers (security definer, so they can read papers without recursing into its own policies) ----------
create or replace function public.paper_visible(p_id bigint) returns boolean language sql stable security definer
set search_path = public as $$
  select exists (select 1 from papers p where p.id = p_id
                 and (p.status = 'published' or p.created_by = auth.uid() or public.is_mod_of(p.college_id)))
$$;

create or replace function public.question_visible(q_id bigint) returns boolean language sql stable security definer
set search_path = public as $$
  select exists (select 1 from questions q where q.id = q_id and public.paper_visible(q.paper_id))
$$;

create or replace function public.is_my_pending_paper(p_id bigint) returns boolean language sql stable security definer
set search_path = public as $$
  select exists (select 1 from papers where id = p_id and created_by = auth.uid() and status = 'pending')
$$;

-- ---------- papers ----------
drop policy if exists "papers read" on public.papers;
create policy "papers read" on public.papers for select
  using (status = 'published' or created_by = auth.uid() or public.is_mod_of(college_id));

-- a student can only ever add a pending, unreviewed paper of their own college; publishing is a mod update
drop policy if exists "papers add" on public.papers;
create policy "papers add" on public.papers for insert
  with check (public.is_onboarded() and created_by = auth.uid() and college_id = public.my_college()
              and status = 'pending' and reviewed_by is null and reviewed_at is null);

-- lets the submit flow undo a half-saved paper (questions insert failed); only while it is still pending
create policy "papers own pending delete" on public.papers for delete
  using (created_by = auth.uid() and status = 'pending');

-- "papers mod" (update) and "papers mod delete" from 0012 stay as they are: is_mod_of(college_id).

-- ---------- questions ----------
drop policy if exists "questions read" on public.questions;
create policy "questions read" on public.questions for select using (public.paper_visible(paper_id));

drop policy if exists "questions add" on public.questions;
create policy "questions add" on public.questions for insert
  with check (public.is_onboarded() and created_by = auth.uid() and public.is_my_pending_paper(paper_id));

-- ---------- question_links ----------
drop policy if exists "links read" on public.question_links;
create policy "links read" on public.question_links for select
  using (public.question_visible(from_id) and public.question_visible(to_id));

-- ---------- solutions ----------
drop policy if exists "solutions read" on public.solutions;
create policy "solutions read" on public.solutions for select
  using (public.question_visible(question_id)
         and (status = 'published' or author_id = auth.uid() or public.is_admin_of(public.college_of_question(question_id))));

-- ---------- storage: originals go to library/papers/<uuid>/<n>.<ext> ----------
-- "library upload" (0001) only allows the caller's own uid folder, so paper originals get their own insert rule.
create policy "library paper upload" on storage.objects for insert to authenticated
  with check (bucket_id = 'library' and (storage.foldername(name))[1] = 'papers' and public.is_onboarded());
