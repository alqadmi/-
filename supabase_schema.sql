create table if not exists bot_state (
  key text primary key,
  value jsonb not null,
  updated_at timestamptz default now()
);

create table if not exists posts (
  id bigint generated always as identity primary key,
  created_at timestamptz default now(),
  stage text,
  slot text,
  content text not null,
  source text,
  status text default 'draft'
);
