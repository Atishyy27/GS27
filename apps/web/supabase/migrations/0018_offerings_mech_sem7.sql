-- Subject pages for three Mech semester-7 subjects that had a syllabus (0016) or a study pack but no subject row,
-- so they never showed in the library. Semester 7 is not in the 2023-24 PDF (it has no semester table); it comes from
-- the 2026 papers and timetable of the current Mech sem-7 batch: ME46327 end-sem 3 Dec 2026, ME46051 end-sem
-- 12 Dec 2026, ME46220 MST-1 2 Sep 2026 and MST-2 15 Oct 2026. Names follow the official PDF where it has the subject.
-- The other 0016 pilot codes stay without a semester until a source gives one.
do $seed$
declare c bigint := (select id from public.colleges where slug = 'sgsits'); s bigint;
  r record;
begin
  for r in select * from (values
    ('ME46327', 'Data Sciences'),
    ('ME46051', 'Vibration & Noise Control'),
    ('ME46220', 'Computational Fluid Dynamics')
  ) as t(code, name) loop
    insert into public.subjects (branch, semester, name, code) values ('Mech', 7, r.name, r.code) on conflict do nothing;
    select id into s from public.subjects where lower(name) = lower(r.name);
    insert into public.subject_offerings (college_id, subject_id, branch, semester, code)
      values (c, s, 'Mech', 7, r.code) on conflict do nothing;
  end loop;
end $seed$;
