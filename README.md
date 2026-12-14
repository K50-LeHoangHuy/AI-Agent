# 💻 Laptop AI — Trợ lý tư vấn và hỗ trợ khách hàng

Đồ án cuối kỳ môn Python: xây dựng ứng dụng web hỗ trợ tư vấn laptop, trả lời câu hỏi từ dữ liệu tham khảo và tiếp nhận yêu cầu cần nhân viên xử lý.

Ứng dụng sử dụng Streamlit cho giao diện, Supabase cho cơ sở dữ liệu và xác thực, Cloudflare Workers AI cho sinh câu trả lời và embeddings, FAISS cho tìm kiếm ngữ nghĩa.

## 1. Giới thiệu

Laptop AI hỗ trợ khách tìm hiểu sản phẩm theo ngân sách, tra cứu cấu hình và hỏi về các nội dung đã được cung cấp trong tài liệu. Khi thông tin chưa đủ, ứng dụng đề nghị chuyển yêu cầu sang nhân viên thông qua phiếu hỗ trợ nội bộ.

Hệ thống áp dụng **RAG — Retrieval-Augmented Generation**: truy xuất thông tin liên quan trước, sau đó cung cấp thông tin này cho mô hình để tạo câu trả lời có dẫn nguồn.

Đây là ứng dụng phục vụ học tập. Chính sách mô phỏng được phân biệt với thông tin thực tế; giá thu thập từ website là giá tham khảo tại thời điểm ghi nhận.

## 2. Chức năng

### Trò chuyện và tư vấn

- Giao diện trò chuyện với tin nhắn khách ở bên phải, câu trả lời AI ở bên trái.
- Tạo cuộc trò chuyện mới, chuyển giữa các cuộc trò chuyện gần đây.
- Tra cứu cấu hình laptop và gợi ý một số lựa chọn theo ngân sách.
- Lọc giá trên toàn danh mục trước khi chọn sản phẩm để tư vấn.
- Liệt kê danh sách theo giá, hỗ trợ xem tiếp khi có nhiều kết quả.
- Hiển thị nguồn tham khảo, thông tin nguồn và thời điểm thu thập nếu có.
- Tìm kiếm nội dung trong tài liệu PDF, DOCX và TXT đã được quản trị viên tải lên.

### Tài khoản và phân quyền

| Vai trò | Chức năng trên giao diện |
|---|---|
| Chưa đăng nhập | Trò chuyện, đăng ký khách hàng, đăng nhập khách hàng, đăng nhập quản trị viên |
| Khách hàng | Trò chuyện, xem danh sách laptop, gửi/xem phiếu hỗ trợ, đăng xuất |
| Quản trị viên | Trò chuyện, xem danh sách laptop, xử lý phiếu, xem thống kê, quản trị sản phẩm, thu thập dữ liệu, quản lý tài liệu AI, đăng xuất |

Quản trị viên được xác định bằng UID đã cấu hình. Quyền truy cập dữ liệu được kiểm soát thêm bằng các chính sách **Row Level Security (RLS)** trong Supabase.

### Phiếu hỗ trợ

- Khách hàng gửi phiếu với tên, thông tin liên hệ và mô tả yêu cầu.
- Khi chuyển từ chat, ứng dụng điền sẵn một phần nội dung để khách kiểm tra và sửa.
- Chỉ tạo phiếu sau khi khách xác nhận gửi.
- Quản trị viên cập nhật trạng thái và ghi chú xử lý.
- Sử dụng hệ thống phiếu nội bộ; chưa tích hợp CRM bên ngoài.

### Quản trị và thống kê

- Thêm, xem, sửa và xóa sản phẩm.
- Tìm kiếm, lọc danh sách laptop.
- Thu thập dữ liệu sản phẩm từ nguồn website được hỗ trợ, xem trước và lưu dữ liệu.
- Tải tài liệu công khai, tạo embeddings, xem văn bản đã trích xuất và xóa tài liệu tải lên.
- Đồng bộ chỉ mục khi sản phẩm hoặc kiến thức thay đổi.
- Thống kê các lượt hỏi đáp đã lưu, số cuộc trò chuyện, thời gian phản hồi và nhóm câu hỏi.
- Trực quan hóa hoạt động hỏi đáp bằng các biểu đồ trong trang Thống kê.

## 3. Luồng xử lý

```mermaid
flowchart TD
    A["Sản phẩm web, kiến thức và tài liệu"] --> B["Thu thập, làm sạch và chia đoạn"]
    B --> C["Supabase: văn bản, metadata và embeddings"]
    C --> D["Dựng chỉ mục FAISS"]
    Q["Câu hỏi khách hàng"] --> E["Lọc giá khi cần và truy xuất thông tin"]
    D --> E
    E --> F{"Có thông tin phù hợp?"}
    F -->|Có| G["Mô hình tạo câu trả lời kèm nguồn"]
    F -->|Chưa đủ| H["Đề nghị nhân viên hỗ trợ"]
    G -->|Mô hình đánh dấu chưa đủ chứng cứ| H
    H --> I["Khách kiểm tra và xác nhận gửi phiếu"]
    I --> J["Quản trị viên tiếp nhận và xử lý"]
```

Các truy vấn thuần liệt kê theo giá được xử lý trực tiếp bằng Python để giữ đúng điều kiện và số lượng kết quả. Tìm kiếm ngữ nghĩa được dùng cho các câu hỏi cần tra cứu thông tin liên quan.

## 4. Công nghệ

| Thành phần | Công nghệ sử dụng |
|---|---|
| Ngôn ngữ | Python |
| Giao diện web | Streamlit |
| Cơ sở dữ liệu | Supabase PostgreSQL |
| Xác thực | Supabase Auth |
| Sinh câu trả lời | Cloudflare Workers AI — Llama 3.3 70B |
| Embeddings | Cloudflare Workers AI — BGE-M3 |
| Tìm kiếm vector | FAISS, NumPy |
| Xử lý dữ liệu | Pandas, biểu thức chính quy |
| Thu thập web | Requests, Beautiful Soup |
| Đọc PDF | pypdf |
| Đọc DOCX | python-docx |
| Triển khai | Streamlit Community Cloud, GitHub |

Không cần chạy mô hình ngôn ngữ trên laptop cá nhân. Các lời gọi AI cần Internet và chịu hạn mức của nhà cung cấp.

## 5. Nguồn và xử lý dữ liệu

### Nguồn dữ liệu

- **Sản phẩm:** thu thập từ các trang sản phẩm công khai của [HACOM](https://hacom.vn/) bằng công cụ thu thập trong ứng dụng.
- **Kiến thức:** nội dung tham khảo hoặc quy trình mô phỏng được chuẩn bị cho bài toán cửa hàng laptop.
- **Tài liệu bổ sung:** PDF, DOCX hoặc TXT được quản trị viên kiểm tra và cho phép dùng công khai.

Mỗi sản phẩm có thể lưu URL nguồn, tên nguồn và thời điểm thu thập. Các tài liệu mô phỏng có nhãn riêng để AI không trình bày chúng như cam kết thực tế của một doanh nghiệp.

**AI không tự tìm toàn bộ Internet khi khách gửi câu hỏi.** Công cụ thu thập được quản trị viên chủ động chạy; AI trả lời từ dữ liệu và tài liệu đã được đưa vào hệ thống.

### Dataset kèm theo

| File | Nội dung |
|---|---|
| [`data/products.csv`](data/products.csv) | Bản xuất danh mục laptop, thông số và metadata nguồn tại thời điểm chuẩn bị bài nộp |
| [`data/knowledge.csv`](data/knowledge.csv) | Bản xuất kho kiến thức, nội dung tham khảo và nhãn mô phỏng/thực tế |
| [`data/huong_dan_ve_sinh.txt`](data/huong_dan_ve_sinh.txt) | Tài liệu mô phỏng dùng để kiểm tra đọc file và truy xuất nội dung |

CSV được dùng để khôi phục dữ liệu vào database mới, không phải giá trực tuyến tại thời điểm đọc. Giữ nguyên các giá trị thiếu; không tự điền thông số hoặc giá chưa xác minh. Thông tin nguồn cụ thể cần đối chiếu ở từng bản ghi. Các sản phẩm mẫu Apple trong script seed sử dụng URL thông số của Apple, không phải dữ liệu giá HACOM.

Không kèm dữ liệu tài khoản, hội thoại hoặc phiếu hỗ trợ thật trong dataset công khai. Embeddings có thể tạo lại từ dữ liệu nguồn; không bắt buộc xuất bảng `rag_documents` để cài đặt bản mới.

### Xử lý dữ liệu

- Trích xuất tên, cấu hình, giá và metadata nguồn khi tìm thấy trên trang sản phẩm.
- Chuẩn hóa dữ liệu, chuyển đổi các trường số và xử lý bản ghi trùng theo khóa nguồn.
- Giữ giá trị thiếu khi chưa xác minh được thông tin; không đổi giá thiếu thành giá 0 đồng.
- Chuẩn hóa Unicode và khoảng trắng trong tài liệu.
- Chia văn bản thành các đoạn tối đa 1.200 ký tự, chồng lấp 180 ký tự.
- Tạo embeddings và lưu cùng văn bản, metadata trong Supabase.
- Chuẩn hóa L2 các vector và tìm kiếm bằng FAISS IndexFlatIP để so sánh cosine.

Cơ chế chống trùng sản phẩm dựa trên `source_key` tạo từ URL nguồn: bản ghi cùng khóa được cập nhật, khóa chưa có được thêm mới. Cùng model ở URL khác hoặc dữ liệu nhập tay thiếu khóa vẫn có thể trùng về mặt sản phẩm. Sau khi cập nhật dữ liệu, quản trị viên cần đồng bộ embeddings.

Vector được lưu bền vững trong Supabase. Chỉ mục FAISS nằm trong bộ nhớ ứng dụng và được dựng lại từ vector đã lưu khi cần.

## 6. Các module chính

| File/thư mục | Vai trò |
|---|---|
| `app.py` | Giao diện, điều hướng và tích hợp chức năng |
| `ai.py` | Xử lý câu hỏi, lọc ngân sách, chuẩn bị ngữ cảnh và gọi mô hình |
| `rag_engine.py` | Đọc tài liệu, chia đoạn, embeddings, FAISS và quản lý chỉ mục |
| `handoff.py` | Form chuyển yêu cầu từ chat sang phiếu hỗ trợ |
| `accounts.py` | Đăng ký, đăng nhập, đăng xuất và xác định vai trò |
| `db.py` | Đọc danh mục sản phẩm từ Supabase |
| `collector.py` | Thu thập và chuẩn hóa dữ liệu website |
| `knowledge.py` | Các hàm xử lý kho kiến thức của ứng dụng |
| `chat_history.py` | Lưu lượt hỏi đáp và phân loại câu hỏi |
| `support.py` | Gửi, xem và xử lý phiếu hỗ trợ |
| `admin.py` | Quản trị sản phẩm |
| `stats.py` | Tổng hợp và trực quan hóa dữ liệu hỏi đáp |
| `sql/` | Bộ dựng database mới, dữ liệu mẫu tùy chọn và hướng dẫn khôi phục |
| `data/` | Dataset CSV và tài liệu nguồn dùng để khôi phục, kiểm tra ứng dụng |
| `requirements.txt` | Thư viện cần cài đặt |

Luồng RAG nâng cấp sử dụng các hàm truy xuất trong `rag_engine.py`; kho kiến thức không có trang xem công khai trong menu khách hàng.

## 7. Cơ sở dữ liệu

| Bảng | Nội dung |
|---|---|
| `products` | Sản phẩm, thông số, giá tham khảo và nguồn dữ liệu |
| `knowledge` | Kiến thức, nội dung tham khảo và quy trình mô phỏng |
| `rag_documents` | Văn bản chia đoạn, metadata và vector embeddings |
| `chat_logs` | Các lượt hỏi đáp được lưu, nguồn và thời gian phản hồi |
| `support_tickets` | Yêu cầu hỗ trợ, trạng thái và ghi chú xử lý |

Tài khoản được quản lý bởi Supabase Auth. Các bảng nghiệp vụ sử dụng RLS để kiểm soát thao tác theo người dùng và UID quản trị viên.

### Bộ SQL dùng để cài mới

| File | Cách sử dụng |
|---|---|
| [`sql/00_setup_database.sql`](sql/00_setup_database.sql) | Tạo đủ 5 bảng nghiệp vụ, chỉ mục và RLS trên dự án Supabase mới |
| [`sql/01_seed_products_optional.sql`](sql/01_seed_products_optional.sql) | Chỉ dùng nếu không nhập `products.csv`; chạy một lần trên bảng sản phẩm trống |
| [`sql/02_seed_knowledge_optional.sql`](sql/02_seed_knowledge_optional.sql) | Chỉ dùng nếu không nhập `knowledge.csv`; chạy một lần trên bảng kiến thức trống |
| [`sql/HUONG_DAN_DATABASE.md`](sql/HUONG_DAN_DATABASE.md) | Hướng dẫn chi tiết tạo schema, nhập dữ liệu và kiểm tra |

Bộ này dùng để dựng lại ứng dụng, không phải bản dump đầy đủ của database đang hoạt động. `00_setup_database.sql` từ chối chạy nếu đã có bất kỳ bảng nghiệp vụ nào của ứng dụng.

Các script từng bước cũ như `admin_permissions.sql`, `chat_logs.sql`, `knowledge.sql`, `product_sources.sql`, `seed_products.sql`, `support_tickets.sql` và `upgrade_rag.sql` có thể còn trong repository để lưu quá trình phát triển. **Không chạy nối tiếp các script cũ với bộ dựng mới**, vì có thể trùng bảng/cột/chính sách hoặc dữ liệu seed.

## 8. Cài đặt và chạy trên máy

### Bước 1: Chuẩn bị

- Python 3.12 để khớp môi trường triển khai của dự án.
- Tài khoản Supabase để tạo dự án mới, hoặc dự án hiện có đã cấu hình đầy đủ.
- Cloudflare Account ID và API token có quyền Workers AI.
- Tải source code và mở thư mục dự án bằng VS Code.

### Bước 2: Tạo môi trường ảo và cài thư viện

Trong terminal tại thư mục dự án trên Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Nếu đã có môi trường ảo phù hợp, chỉ cần chạy lệnh cài thư viện.

### Bước 3: Thiết lập Supabase và nhập dataset

**Các bước dưới đây dành cho dự án Supabase mới. Nếu đang dùng database đã hoạt động, không chạy lại bộ tạo mới.**

1. Tạo dự án Supabase mới.
2. Chuẩn bị một tài khoản quản trị trong Supabase Authentication và lấy UID. Ứng dụng xác định quyền quản trị bằng UID; không tự cấp quyền dựa trên tên hiển thị.
3. Mở `sql/00_setup_database.sql`, thay tất cả `YOUR_ADMIN_USER_ID` bằng UID vừa lấy. Giữ dấu nháy đơn và `::uuid` trong SQL.
4. Chạy toàn bộ file đã sửa trong Supabase SQL Editor. File này tạo đủ bảng `products`, `knowledge`, `chat_logs`, `support_tickets`, `rag_documents`, các chỉ mục và RLS.
5. Nhập `data/products.csv` vào bảng `products` đang trống và `data/knowledge.csv` vào bảng `knowledge` đang trống. Ghép cột theo tên, giữ UUID và giá trị thiếu phù hợp; không nhập lặp cùng CSV để cập nhật dữ liệu.
6. Đặt cùng UID quản trị vào `ADMIN_USER_ID` trong Secrets ở bước 4.
7. Cấu hình Auth cho đăng ký/đăng nhập bằng email. Nếu bật xác nhận email, người dùng cần xác nhận trước khi đăng nhập.
8. Bật Anonymous Sign-Ins nếu sử dụng luồng lưu hội thoại của khách chưa đăng nhập.

**Khi đã nhập CSV, bỏ qua cả hai file seed optional.** Nếu không có CSV, có thể chạy `01_seed_products_optional.sql` và `02_seed_knowledge_optional.sql`, mỗi file một lần trên bảng tương ứng đang trống. Đây chỉ là dữ liệu mẫu tối thiểu, không phải toàn bộ dataset đã thu thập.

Không chạy thêm `upgrade_rag.sql` hoặc các script tạo bảng cũ sau `00_setup_database.sql`. Chi tiết xem [Hướng dẫn database](sql/HUONG_DAN_DATABASE.md).

### Bước 4: Cấu hình Secrets

Tạo thư mục `.streamlit` ở thư mục gốc dự án, sau đó tạo file `secrets.toml` bên trong:

```toml
SUPABASE_URL = "https://YOUR_PROJECT_ID.supabase.co"
SUPABASE_KEY = "YOUR_SUPABASE_PUBLIC_KEY"
ADMIN_USER_ID = "YOUR_ADMIN_USER_UID"
CF_ACCOUNT_ID = "YOUR_CLOUDFLARE_ACCOUNT_ID"
CF_API_TOKEN = "YOUR_WORKERS_AI_API_TOKEN"

# Tùy chọn
ADMIN_DISPLAY_NAME = "Lê Hoàng Huy"
RAG_MIN_SCORE = 0.42
```

Thay các giá trị minh họa bằng cấu hình thật. UID quản trị phải khớp với UID trong chính sách RLS. `SUPABASE_KEY` là khóa công khai phù hợp của dự án; không đưa khóa `service_role` vào cấu hình này.

Giữ các dòng cấu hình ở cấp cao nhất của TOML. Không đưa token, mật khẩu hoặc file secrets thật lên GitHub.

### Bước 5: Chạy ứng dụng

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Mở URL mà Streamlit hiển thị trong terminal, thường là `http://localhost:8501`.

### Bước 6: Lập chỉ mục lần đầu

1. Đăng nhập quản trị viên.
2. Mở **Quản trị → Tài liệu AI**.
3. Bấm **Đồng bộ embeddings sản phẩm và kiến thức**.
4. Chờ thông báo hoàn tất rồi thử hỏi AI.

Để khôi phục tài liệu mẫu từ dataset, tải `data/huong_dan_ve_sinh.txt` trong tab **Tài liệu AI**, đặt tên **Hướng dẫn vệ sinh laptop**, chọn **Đây là tài liệu mô phỏng**, kiểm tra nội dung và xác nhận tạo embeddings. Chỉ nhập hai CSV chưa tự lập chỉ mục cho file TXT này.

Sau mỗi lần thu thập hoặc sửa/xóa sản phẩm, kiến thức, cần đồng bộ lại. Các tài liệu không thay đổi có thể sử dụng lại embeddings đã lưu.

Đối với PDF, DOCX hoặc TXT mới: tải file trong tab Tài liệu AI, nhập tên, chọn đúng loại mô phỏng/thực tế, kiểm tra nội dung và xác nhận. File được tạo embeddings ngay sau thao tác tải lên thành công.

## 9. Triển khai online

1. Đưa đầy đủ các module Python, `requirements.txt`, thư mục `sql` và `data` lên GitHub. Các file như `accounts.py`, `collector.py`, `support.py`, `rag_engine.py`, `handoff.py` phải có đúng tên và vị trí để ứng dụng import được. Không chỉ tải riêng `app.py` hoặc vài file vừa sửa.
2. Tạo ứng dụng trên Streamlit Community Cloud, chọn repository, nhánh và file chạy `app.py`.
3. Chọn môi trường Python phù hợp với dự án.
4. Cấu hình Secrets trong phần quản lý ứng dụng.
5. Sử dụng Supabase đã có đủ bảng, RLS và dữ liệu.
6. Chờ cài thư viện, mở ứng dụng và kiểm tra lại các luồng chính.

Nếu local và online dùng cùng Supabase và cùng model embeddings, bản online có thể sử dụng các vector đã lưu mà không cần tạo lại toàn bộ. Lưu sản phẩm hoặc tài liệu từ một bản sẽ cập nhật database chung; cần kiểm tra dữ liệu trước khi thao tác.

Website nguồn có thể từ chối thu thập bằng HTTP 403 hoặc giới hạn yêu cầu. Khi đó công cụ dừng, không vượt chặn. Có thể sử dụng dataset đã lưu để demo; thử từ local chỉ khi nguồn vẫn cho phép truy cập, không bảo đảm sẽ thành công.

Nên thêm các mục sau vào `.gitignore`:

```gitignore
.venv/
.streamlit/secrets.toml
__pycache__/
*.pyc
.env
```

## 10. Kịch bản kiểm tra và demo

| Tình huống | Kết quả cần kiểm tra |
|---|---|
| Hỏi cấu hình một mẫu có trong danh mục | Đúng mẫu, đúng thông tin được cung cấp, có nguồn |
| Yêu cầu laptop từ 25 triệu trở xuống | Giá các sản phẩm được chọn không vượt mức |
| Yêu cầu liệt kê tất cả theo giá | Có số lượng phù hợp và xem tiếp nếu cần |
| Tải TXT/PDF có nội dung riêng rồi hỏi | Truy xuất được nội dung và dẫn đúng tài liệu; PDF có số trang khi phù hợp |
| Hỏi điều không có đủ chứng cứ | Không tự đưa ra cam kết; đề nghị nhân viên khi cần |
| Nhắn “Tôi muốn gặp nhân viên” | Hiện mục hỗ trợ; khách phải xác nhận trước khi tạo phiếu |
| Khách gửi phiếu, quản trị cập nhật | Phiếu được lưu và khách xem được tiến độ |
| Đăng nhập bằng các vai trò khác nhau | Menu đúng vai trò và quyền dữ liệu phù hợp |

## 11. Giới hạn hiện tại

- Giá là dữ liệu tham khảo tại thời điểm thu thập; chưa xác minh tồn kho trực tiếp.
- Có thể còn thiếu CPU, RAM, GPU hoặc các trường khác nếu nguồn chưa cung cấp hoặc chưa trích xuất được.
- Embeddings giúp tìm thông tin gần nghĩa, không chứng minh thông tin đúng. Ngưỡng cosine khởi đầu cần được kiểm tra trên dữ liệu thực tế, không phải điểm xác suất chính xác.
- Bộ lọc số học theo giá được xử lý trực tiếp; các yêu cầu phức tạp về cấu hình vẫn cần kiểm tra kết quả tư vấn.
- Mô hình vẫn có thể trả lời sai; cần đối chiếu nguồn và kiểm tra các tình huống demo.
- PDF ảnh quét cần OCR trước; DOC cũ phải chuyển sang DOCX. Việc đọc DOCX tập trung vào đoạn văn và bảng cơ bản.
- Giới hạn xử lý: 10 MB/file, tối đa 200 trang PDF và 150 đoạn/file.
- Lưu văn bản trích xuất, metadata và embeddings; không lưu bản gốc file tải lên. Cần giữ file nguồn riêng để nộp dataset.
- Chỉ dùng tài liệu công khai cho kho RAG vì nội dung trong bảng này được phép đọc công khai. Không tải hồ sơ khách hàng hoặc tài liệu nội bộ vào kho.
- Lịch sử tải lại từ database có giới hạn số bản ghi; không bảo đảm khôi phục toàn bộ lịch sử dài.
- Chưa đặt hàng, thanh toán, gửi email/SMS hoặc kết nối CRM ngoài.
- Đây là luồng hỗ trợ có truy xuất và chuyển phiếu; chưa triển khai LLM tự gọi công cụ để thực hiện nghiệp vụ bán hàng.
- Cần Internet và chịu giới hạn dịch vụ AI/hosting đang sử dụng.

## 12. Thực hiện và tài liệu tham khảo

Lê Hoàng Huy thực hiện các phần: chuẩn bị và thu thập dữ liệu, xử lý dữ liệu, giao diện, tích hợp AI, cơ sở dữ liệu, phiếu hỗ trợ, thống kê, kiểm thử và triển khai.

Mã nguồn có sử dụng công cụ AI hỗ trợ phát triển. Người thực hiện chịu trách nhiệm kiểm tra, hiểu và giải thích được các phần đã sử dụng, đồng thời tuân thủ quy định của môn học.

Tài liệu kỹ thuật:

- [Streamlit](https://docs.streamlit.io/)
- [Supabase](https://supabase.com/docs)
- [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/)
- [BGE-M3 trên Cloudflare](https://developers.cloudflare.com/workers-ai/models/bge-m3/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Pandas](https://pandas.pydata.org/docs/)
- [pypdf](https://pypdf.readthedocs.io/)
- [python-docx](https://python-docx.readthedocs.io/)
