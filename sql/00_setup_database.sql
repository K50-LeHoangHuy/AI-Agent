-- LAPTOP AI: TẠO MỚI DATABASE NGHIỆP VỤ TRÊN SUPABASE
-- Chỉ chạy trên dự án mới, chưa có các bảng của ứng dụng.
-- Không chạy để nâng cấp database đang dùng.
-- Thay YOUR_ADMIN_USER_ID ở mọi vị trí bằng UID Auth của quản trị viên mới.
-- Không điền token hoặc mật khẩu vào SQL.
BEGIN;

DO $guard$
BEGIN
    IF to_regclass('public.products') IS NOT NULL
       OR to_regclass('public.knowledge') IS NOT NULL
       OR to_regclass('public.chat_logs') IS NOT NULL
       OR to_regclass('public.support_tickets') IS NOT NULL
       OR to_regclass('public.rag_documents') IS NOT NULL THEN
        RAISE EXCEPTION 'Chỉ dùng script này cho dự án mới. Database đã có bảng ứng dụng; không thay đổi dữ liệu hiện có.';
    END IF;
END;
$guard$;
-- 1. Danh mục sản phẩm và quyền đọc công khai
CREATE TABLE public.products (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL CHECK (length(trim(name)) > 0),
    brand text NOT NULL CHECK (length(trim(brand)) > 0),
    cpu text,
    ram_gb integer CHECK (ram_gb IS NULL OR ram_gb > 0),
    ssd_gb integer CHECK (ssd_gb IS NULL OR ssd_gb > 0),
    gpu text,
    price bigint CHECK (price IS NULL OR price >= 0),
    description text,
    source_url text,
    collected_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE public.products ENABLE ROW LEVEL SECURITY;
GRANT USAGE ON SCHEMA public TO anon, authenticated;
REVOKE ALL ON public.products FROM anon, authenticated;
GRANT SELECT ON public.products TO anon, authenticated;
CREATE POLICY "Public can view products" ON public.products
    FOR SELECT TO anon, authenticated USING (true);

-- 2. Metadata nguồn và khóa chống trùng URL
alter table public.products
add column source_name text;

alter table public.products
add column data_origin text not null default 'manual'
    check (data_origin in ('manual', 'website', 'dataset'));

alter table public.products
add column source_key text unique;

alter table public.products
add column is_store_inventory boolean not null default false;

-- 3. Quyền quản trị sản phẩm
grant insert, update, delete
on public.products
to authenticated;

create policy "Admin can manage products"
on public.products
for all
to authenticated
using (
    auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid
)
with check (
    auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid
);

-- 4. Kho kiến thức công khai
create table public.knowledge (
    id uuid primary key default gen_random_uuid(),

    title text not null
        check (length(trim(title)) > 0),

    category text not null
        check (length(trim(category)) > 0),

    content text not null
        check (length(trim(content)) > 0),

    source_type text not null
        check (source_type in ('thuc_te', 'mo_phong')),

    source_url text,

    created_at timestamptz not null default now(),

    constraint knowledge_real_source_required
        check (
            source_type = 'mo_phong'
            or (
                source_url is not null
                and length(trim(source_url)) > 0
            )
        )
);

alter table public.knowledge
enable row level security;

grant usage on schema public to anon, authenticated;

REVOKE ALL ON public.knowledge FROM anon, authenticated;

grant select on public.knowledge
to anon, authenticated;

create policy "Public can view knowledge"
on public.knowledge
for select
to anon, authenticated
using (true);

-- 5. Hội thoại và phân quyền theo chủ sở hữu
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

REVOKE ALL ON public.chat_logs FROM anon, authenticated;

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
    or auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid
);

-- 6. Phiếu hỗ trợ và quyền xử lý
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

REVOKE ALL ON public.support_tickets FROM anon, authenticated;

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
    or auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid
);

create policy "Admin updates tickets"
on public.support_tickets
for update
to authenticated
using (
    auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid
)
with check (
    auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid
);

-- 7. Văn bản, embeddings và quyền quản trị RAG
CREATE TABLE public.rag_documents (
    id text PRIMARY KEY,
    kind text NOT NULL CHECK (kind IN ('product', 'knowledge', 'upload')),
    title text NOT NULL CHECK (length(trim(title)) > 0),
    fingerprint text NOT NULL,
    source_url text,
    simulated boolean NOT NULL DEFAULT false,
    model text NOT NULL,
    chunks jsonb NOT NULL CHECK (jsonb_typeof(chunks) = 'array' AND jsonb_array_length(chunks) > 0),
    updated_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE public.rag_documents ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.rag_documents FROM anon, authenticated;
GRANT SELECT ON public.rag_documents TO anon, authenticated;
GRANT INSERT, UPDATE, DELETE ON public.rag_documents TO authenticated;
CREATE POLICY rag_public_read ON public.rag_documents
    FOR SELECT TO anon, authenticated USING (true);
CREATE POLICY rag_admin_write ON public.rag_documents
    FOR ALL TO authenticated
    USING (auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid)
    WITH CHECK (auth.uid() = 'YOUR_ADMIN_USER_ID'::uuid);

COMMIT;
