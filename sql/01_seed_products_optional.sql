-- TÙY CHỌN: chỉ chạy một lần trên bảng products trống. Bỏ qua nếu nhập products.csv.
BEGIN;
insert into public.products (
    name,
    brand,
    cpu,
    ram_gb,
    ssd_gb,
    gpu,
    price,
    description,
    source_url,
    collected_at
)
values
(
    'MacBook Air M1 2020 - 8GB/256GB',
    'Apple',
    'Apple M1, CPU 8 lõi',
    8,
    256,
    'GPU tích hợp 7 lõi',
    null,
    'Màn hình Retina 13,3 inch, độ phân giải 2560x1600. Bộ nhớ thống nhất 8GB. Bản ghi thông số tham khảo, chưa xác minh giá bán và tồn kho.',
    'https://support.apple.com/vi-vn/111883',
    now()
),
(
    'MacBook Air M2 2022 - 8GB/256GB',
    'Apple',
    'Apple M2, CPU 8 lõi',
    8,
    256,
    'GPU tích hợp 8 lõi',
    null,
    'Màn hình Liquid Retina 13,6 inch, độ phân giải 2560x1664. Bộ nhớ thống nhất 8GB. Bản ghi thông số tham khảo, chưa xác minh giá bán và tồn kho.',
    'https://support.apple.com/en-us/111867',
    now()
);
COMMIT;
