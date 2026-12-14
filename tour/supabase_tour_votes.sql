-- 早稲田キャンパス音声ツアー「お気に入りの場所」投票（waseda-voice に追加）
-- 既存の表（zukan_votes など）には触れません。
create table if not exists public.tour_votes (
  id text primary key,
  votes integer not null default 0
);
insert into public.tour_votes (id) values
  ('ono'),('okumahall'),('aizu'),('history'),('okumazo'),('sugihara'),('enpaku'),('library')
on conflict (id) do nothing;

alter table public.tour_votes enable row level security;
drop policy if exists "tour_votes read" on public.tour_votes;
create policy "tour_votes read" on public.tour_votes for select to anon, authenticated using (true);
-- 書き込みのポリシーは作らない（サイトから直接は書き換えられない）

create or replace function public.tour_vote(cid text)
returns setof public.tour_votes
language plpgsql
security definer
set search_path = public
as $$
begin
  update public.tour_votes set votes = votes + 1 where id = cid;
  return query select * from public.tour_votes;
end;
$$;
revoke all on function public.tour_vote(text) from public;
grant execute on function public.tour_vote(text) to anon, authenticated;
