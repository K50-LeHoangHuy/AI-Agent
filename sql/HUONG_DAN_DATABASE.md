# Chuẩn bị database cho bộ nộp Laptop AI

## Kết quả kiểm tra 7 file bạn đã gửi

- Chưa có lệnh tạo bảng `products`. `seed_products.sql` chỉ thêm 2 bản ghi Apple; `product_sources.sql` chỉ bổ sung cột vào bảng đã tồn tại.
- `knowledge.sql` tạo bảng và chèn một tài liệu mô phỏng trong cùng file.
- `chat_logs.sql`, `support_tickets.sql` có cấu trúc bảng và chính sách theo chủ sở hữu/quản trị.
- `admin_permissions.sql` cấp quyền ghi sản phẩm cho UID quản trị.
- `upgrade_rag(1).sql` tạo bảng lưu văn bản và vector; chính sách quản trị đã được điền UID.
- UID quản trị trong các script đã gửi khớp nhau. UID không phải mật khẩu/API token, nhưng người cài ở dự án mới phải thay bằng UID của họ.
- Một số file sẽ báo lỗi khi chạy lại vì tạo bảng/cột/chính sách đã có. Hai phần seed có thể thêm trùng dữ liệu khi chạy lại.

Các file này cho thấy thiết kế của script, không đủ để xác nhận toàn bộ schema hoặc policy đang tồn tại trên Supabase thực tế. Bộ dựng mới được tổng hợp từ những script đã gửi và các trường sản phẩm ứng dụng đang sử dụng.

## Bộ bổ sung gồm những gì?

| File | Mục đích |
|---|---|
| `00_setup_database.sql` | Tạo đủ 5 bảng, cột nguồn, khóa chống trùng URL, chỉ mục và RLS trên dự án Supabase mới |
| `01_seed_products_optional.sql` | Tùy chọn thêm 2 sản phẩm Apple tham khảo khi chưa nhập CSV |
| `02_seed_knowledge_optional.sql` | Tùy chọn thêm 1 quy trình bảo hành mô phỏng khi chưa nhập CSV |
| `HUONG_DAN_DATABASE.md` | Thứ tự cài đặt và khôi phục dataset |

Script dựng mới không chứa UID cá nhân cố định. Người cài thay mọi chuỗi `YOUR_ADMIN_USER_ID` bằng UID quản trị của mình.

## Bạn cần làm gì bây giờ?

1. Giải nén bộ file và chép chúng vào `D:\AI_Agent\sql` để nộp kèm source.
2. Giữ 7 file cũ trong bản backup. Nếu vẫn giữ trong thư mục sql của repo, ghi rõ chúng là script từng bước cũ, không phải các bước chạy bổ sung sau bộ dựng mới.
3. Đưa các file bổ sung lên thư mục sql của GitHub.
4. Không chạy bộ dựng mới trên database đang hoạt động; bạn đã có đủ bảng và dữ liệu ở đó.

`00_setup_database.sql` là phương án dựng mới thay thế việc chạy lần lượt các file cũ, không phải bước chạy trước/sau cả 7 file đó. Script có chốt kiểm tra: nếu phát hiện bất kỳ bảng nghiệp vụ nào đã tồn tại, giao dịch bị từ chối để tránh thay đổi database đang dùng.

## Người chấm cài trên Supabase mới như thế nào?

### 1. Chuẩn bị Auth

- Tạo một dự án Supabase mới.
- Tạo tài khoản quản trị trong Authentication/Users. Tài khoản này là một người dùng Auth bình thường; ứng dụng xác định quyền quản trị bằng UID.
- Lấy UID của tài khoản đó. Đặt cùng UID vào `ADMIN_USER_ID` trong Secrets của ứng dụng.

### 2. Tạo schema

- Mở `00_setup_database.sql`.
- Dùng Replace All để thay `YOUR_ADMIN_USER_ID` bằng UID vừa lấy. Giữ nguyên dấu nháy đơn và `::uuid`.
- Chạy toàn bộ file trong Supabase SQL Editor trên dự án mới.
- Nếu báo dự án đã có bảng ứng dụng, không xóa bảng để ép chạy; dùng một dự án mới hoặc kiểm tra lại đang chọn đúng dự án.

Sau khi thành công có các bảng:

- `products`
- `knowledge`
- `chat_logs`
- `support_tickets`
- `rag_documents`

Cơ sở dữ liệu dùng Supabase PostgreSQL, không chạy các script này bằng SQL Server/SSMS. Schema `auth`, hàm `auth.uid()` và các role `anon`, `authenticated` do Supabase cung cấp.

### 3. Nhập dataset đã xuất — cách ưu tiên

- Nhập `data/products.csv` vào bảng `products` đang trống.
- Nhập `data/knowledge.csv` vào bảng `knowledge` đang trống.
- Chọn đúng các cột theo tên và kiểm tra dòng đầu là tiêu đề. Không đổi ô thiếu thành chữ `None` hoặc `null`; giữ chúng là giá trị thiếu khi import.
- Hai bảng đều có `id`: có thể giữ UUID từ CSV khi khôi phục vào bảng trống. Không dùng thao tác import lặp để cập nhật dữ liệu nếu chưa kiểm tra cơ chế chống trùng của công cụ import.
- Nếu quá trình import bị gián đoạn, kiểm tra các dòng đã được ghi trước khi thử lại để tránh lỗi UUID trùng.
- **Bỏ qua cả hai file seed optional nếu đã nhập đầy đủ CSV tương ứng.**

CSV là ảnh chụp dataset tại thời điểm xuất. Nếu người nhập làm mới dữ liệu, phải lập lại chỉ mục cho các bản ghi thay đổi.

### 4. Nếu không có dataset CSV

- Chạy `01_seed_products_optional.sql` một lần trên `products` trống.
- Chạy `02_seed_knowledge_optional.sql` một lần trên `knowledge` trống.
- Hoặc tự thêm dữ liệu qua giao diện quản trị/thu thập nguồn được phép truy cập.

Đây chỉ là dữ liệu tối thiểu để khởi động. Hai sản phẩm mẫu chưa có giá xác minh, không đại diện cho toàn bộ danh mục đã thu thập.

### 5. Chạy ứng dụng và dựng lại chỉ mục

- Cấu hình Secrets với Supabase URL/khóa công khai của dự án mới, UID quản trị và thông tin Workers AI.
- Cấu hình đăng ký/đăng nhập bằng email; bật Anonymous Sign-Ins nếu sử dụng lưu hội thoại cho khách chưa đăng nhập.
- Chạy ứng dụng và đăng nhập quản trị.
- Vào Quản trị → Tài liệu AI → Đồng bộ embeddings sản phẩm và kiến thức.
- Tải lại các file nguồn như `data/huong_dan_ve_sinh.txt`, đặt tên và chọn đúng nhãn mô phỏng/thực tế, xác nhận để lập chỉ mục.

Không cần nộp embeddings hoặc dữ liệu tài khoản khách để dựng lại phần hỏi đáp từ dataset. Bản khôi phục không bao gồm hội thoại và phiếu thật của người dùng cũ.

## Kiểm tra sau cài đặt

- Khách đọc được sản phẩm và kiến thức công khai; tài liệu RAG chỉ chứa nội dung được phép công khai.
- Khách đăng nhập không có quyền thêm/sửa/xóa sản phẩm.
- Khách chỉ đọc được hội thoại và phiếu của mình.
- UID quản trị xem được các lượt hỏi đáp, phiếu và xử lý phiếu.
- Hỏi đáp lấy được nguồn đúng sau khi tạo embeddings.

Bộ SQL đã được kiểm tra cú pháp bằng bộ phân tích PostgreSQL. Chưa chạy thử trên một dự án Supabase mới bằng tài khoản thật, nên người cài cần kiểm tra Auth, grants/RLS và luồng ứng dụng như trên. Script là bộ tạo mới, không phải bản dump đầy đủ của database đang hoạt động.

## Ghi chú về bảng sản phẩm bổ sung

Bảng được dựng có các trường ứng dụng sử dụng: `id`, `name`, `brand`, `cpu`, `ram_gb`, `ssd_gb`, `gpu`, `price`, `description`, `source_url`, `collected_at`, `created_at`, `source_name`, `data_origin`, `source_key`, `is_store_inventory`.

`source_key` là duy nhất nhưng cho phép NULL. Do đó chỉ bản ghi có khóa nguồn mới được chống trùng theo khóa; dữ liệu nhập tay thiếu khóa hoặc cùng mẫu ở URL khác có thể vẫn trùng về mặt sản phẩm.

Nếu dataset xuất thực tế có thêm cột khác, cần bổ sung schema phù hợp trước khi import; không tự bỏ cột mà chưa kiểm tra ý nghĩa.
