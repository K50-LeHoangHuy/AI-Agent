create table public.chat_logs (
    id uuid primary key default gen_random_uuid(),

    conversation_id uuid not null,

    owner_id uuid not null default auth.uid()
        references auth.users(id) on delete cascade,

    question text not null
        check (length(question) between 1 and 4000),

    answer text not null
        check (length(answer) between 1 and 16000),

    category text not null default 'Khác',

    response_ms integer not null
        check (response_ms >= 0),

    source_refs jsonb not null default '[]'::jsonb
        check (jsonb_typeof(source_refs) = 'array'),

    created_at timestamptz not null default now()
);

create index chat_logs_owner_conversation_idx
on public.chat_logs(owner_id, conversation_id);

create index chat_logs_created_at_idx
on public.chat_logs(created_at);

alter table public.chat_logs
enable row level security;

grant select, insert
on public.chat_logs
to authenticated;

create policy "Users can insert own chat logs"
on public.chat_logs
for insert
to authenticated
with check (
    owner_id = auth.uid()
);

create policy "Users view own logs and admin views all"
on public.chat_logs
for select
to authenticated
using (
    owner_id = auth.uid()
    or auth.uid() = '9364f9d3-1373-48d5-b879-df11935b6345'::uuid
);