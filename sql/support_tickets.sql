create table public.support_tickets (
    id uuid primary key default gen_random_uuid(),

    owner_id uuid not null default auth.uid()
        references auth.users(id) on delete cascade,

    conversation_id uuid,

    customer_name text not null
        check (length(trim(customer_name)) between 1 and 100),

    contact text not null
        check (length(trim(contact)) between 1 and 200),

    subject text not null
        check (length(trim(subject)) between 1 and 200),

    description text not null
        check (length(trim(description)) between 1 and 4000),

    status text not null default 'Mới'
        check (
            status in (
                'Mới',
                'Đang xử lý',
                'Đã giải quyết'
            )
        ),

    staff_note text not null default ''
        check (length(staff_note) <= 4000),

    created_at timestamptz not null default now()
);

create index support_tickets_owner_idx
on public.support_tickets(owner_id);

alter table public.support_tickets
enable row level security;

grant select, insert, update
on public.support_tickets
to authenticated;

create policy "Customers create own tickets"
on public.support_tickets
for insert
to authenticated
with check (
    owner_id = auth.uid()
    and status = 'Mới'
    and staff_note = ''
);

create policy "Customers view own tickets and admin views all"
on public.support_tickets
for select
to authenticated
using (
    owner_id = auth.uid()
    or auth.uid() = '9364f9d3-1373-48d5-b879-df11935b6345'::uuid
);

create policy "Admin updates tickets"
on public.support_tickets
for update
to authenticated
using (
    auth.uid() = '9364f9d3-1373-48d5-b879-df11935b6345'::uuid
)
with check (
    auth.uid() = '9364f9d3-1373-48d5-b879-df11935b6345'::uuid
);