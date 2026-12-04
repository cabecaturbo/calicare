-- Website list: parents who leave an email on calicare.vercel.app to hear once
-- when Cali Care is ready to download (web/funnel.js, growth/funnel.md).
-- Anyone can add themselves. Nobody can read, change or delete rows through the
-- public API; the growth agent reads counts with the service role.

create table public.waitlist (
  id uuid primary key default gen_random_uuid(),
  email text not null check (char_length(email) between 3 and 254 and email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
  source text check (char_length(source) <= 40),
  page text check (char_length(page) <= 60),
  created_at timestamptz not null default now(),
  notified_at timestamptz,
  removed_at timestamptz
);

create unique index waitlist_email_key on public.waitlist (lower(email));

alter table public.waitlist enable row level security;

revoke all on public.waitlist from anon, authenticated;
grant insert (email, source, page) on public.waitlist to anon, authenticated;

create policy "Anyone can join the list"
  on public.waitlist for insert
  to anon, authenticated
  with check (notified_at is null and removed_at is null);
