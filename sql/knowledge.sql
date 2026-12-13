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

grant select on public.knowledge
to anon, authenticated;

create policy "Public can view knowledge"
on public.knowledge
for select
to anon, authenticated
using (true);

insert into public.knowledge (
    title,
    category,
    content,
    source_type,
    source_url
)
values (
    'Quy trình tiếp nhận bảo hành — mô phỏng',
    'Bảo hành',
    'Đây là quy trình mô phỏng phục vụ đồ án.
    Khách hàng cung cấp tên sản phẩm, mô tả lỗi
    và thông tin mua hàng để nhân viên kiểm tra.
    Thời hạn và điều kiện bảo hành phải được xác nhận
    theo từng sản phẩm và chứng từ mua hàng.
    Không tự cam kết thời gian sửa chữa hoặc đổi máy.
    Không yêu cầu khách gửi mật khẩu đăng nhập thiết bị.',
    'mo_phong',
    null
);