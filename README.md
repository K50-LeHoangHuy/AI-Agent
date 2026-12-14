# 💻 Laptop AI — Trợ lý tư vấn và hỗ trợ khách hàng

Đồ án cuối kỳ môn Python: xây dựng ứng dụng web hỗ trợ tư vấn laptop, trả lời câu hỏi từ dữ liệu tham khảo và tiếp nhận yêu cầu cần nhân viên xử lý.

Ứng dụng sử dụng Streamlit cho giao diện, Supabase cho cơ sở dữ liệu và xác thực, Cloudflare Workers AI cho sinh câu trả lời và embeddings, FAISS cho tìm kiếm ngữ nghĩa.

**Ứng dụng online:** https://ai-agent-laptopstore.streamlit.app

## 1. Giới thiệu

Laptop AI hỗ trợ khách tìm hiểu sản phẩm theo ngân sách, tra cứu cấu hình và hỏi về các nội dung đã được cung cấp trong tài liệu. Khi thông tin chưa đủ, ứng dụng đề nghị chuyển yêu cầu sang nhân viên thông qua phiếu hỗ trợ nội bộ.

Hệ thống kết hợp **quy tắc Python** và **RAG — Retrieval-Augmented Generation**. Python lọc các điều kiện số học và sàng lọc danh sách gaming ban đầu; RAG truy xuất tài liệu liên quan để mô hình diễn đạt câu trả lời có nguồn. Không phải mọi câu trả lời đều do mô hình sinh ra.

Đây là ứng dụng phục vụ học tập. Chính sách mô phỏng được phân biệt với thông tin thực tế; giá thu thập từ website là giá tham khảo tại thời điểm ghi nhận.

## 2. Chức năng

### Trò chuyện và tư vấn

- Giao diện nền tối; tin nhắn khách ở bên phải trong bong bóng xanh, chữ trắng; câu trả lời AI ở bên trái.
- Lịch sử chiếm phần còn lại của thanh bên, tài khoản nằm phía dưới; vùng lịch sử có thể cuộn.
- Tạo cuộc trò chuyện mới, chuyển giữa các cuộc trò chuyện gần đây.
- Tra cứu cấu hình laptop và gợi ý một số lựa chọn theo ngân sách.
- Lọc giá trên toàn danh mục trước khi chọn sản phẩm để tư vấn.
- Liệt kê danh sách theo giá, hỗ trợ xem tiếp khi có nhiều kết quả.
- Hiển thị nguồn tham khảo, thông tin nguồn và thời điểm thu thập nếu có.
- Tìm kiếm nội dung trong tài liệu PDF, DOCX và TXT đã được quản trị viên tải lên.

### Tư vấn gaming và tài liệu game

- Giữ ngân sách đã nêu trong phần lịch sử gần đây khi khách bổ sung nhu cầu gaming.
- Sàng lọc ban đầu bằng giá hợp lệ và bằng chứng GPU rời RTX/GTX hoặc Radeon RX dạng số trong trường GPU/tên sản phẩm; nhãn “Gaming” một mình chưa đủ. Loại máy có RAM đã biết dưới 8GB; không tự điền RAM thiếu.
- Danh sách gaming ban đầu do Python tạo trực tiếp từ các mẫu đã qua quy tắc, tối đa 4 mẫu; chưa phải xếp hạng hiệu năng theo từng game. GPU tích hợp vẫn có thể phù hợp một số game, cần đối chiếu riêng.
- Nhận câu trả lời tên game sau khi AI hỏi, như “Free Fire”, và các lượt đổi game trong cùng ngữ cảnh, như “Vậy còn PUBG”, “Còn Valorant thì sao?”. Không bảo đảm nhận đúng mọi câu dài hoặc cách viết tắt.
- Tra tài liệu game theo tên vừa nhận diện, lọc kết quả chứa tên game trong tiêu đề/nội dung; giữ các nguồn liên quan để mô hình tham khảo. Phép lọc tên chưa chứng minh tài liệu đủ hoặc đúng cho mọi câu hỏi.
- Thiếu tài liệu thì nói rõ chưa có thông tin cấu hình đã kiểm chứng và hiện mục **Nhờ nhân viên hỗ trợ**, thay vì lặp lại danh sách gaming chung và hỏi lại tên game.
- Có tài liệu thì giải thích cấu hình, nền tảng và giới hạn có nguồn. Không xem thông số laptop là bằng chứng về yêu cầu của game; không tự tạo FPS hoặc cấu hình yêu cầu.

Bộ tài liệu tham khảo đã chuẩn bị gồm **Free Fire qua BlueStacks 5, PUBG: BATTLEGROUNDS PC, VALORANT, Liên Minh Huyền Thoại, Counter-Strike 2, Dota 2, Genshin Impact và Honkai: Star Rail**. Phạm vi và ngày đối chiếu nằm trong từng file. Đọc rõ phiên bản/nền tảng: PUBG PC khác PUBG Mobile; yêu cầu giả lập không phải benchmark Free Fire.

Tài liệu cấu hình game bổ sung kiến thức tham khảo, **chưa tự tạo cơ chế so khớp hoặc kiểm thử hiệu năng từng laptop**. Các nhãn FPS do nhà phát hành công bố không phải cam kết FPS cho một SKU laptop của cửa hàng.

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
    S["Sản phẩm, kiến thức, file công khai"] --> V["Supabase: nội dung và embeddings"]
    V --> I["FAISS từ vector đã lưu"]
    Q["Câu hỏi và lịch sử gần đây"] --> R{"Chọn luồng xử lý"}
    R -->|Giá hoặc gaming ban đầu| P["Python lọc danh mục theo quy tắc"]
    P --> A["Câu trả lời và nguồn"]
    R -->|Tên game hoặc đổi game| T["Truy xuất tài liệu game"]
    R -->|Cấu hình hoặc nội dung khác| U["Truy xuất sản phẩm, tài liệu phù hợp"]
    I --> T
    I --> U
    T --> E{"Đủ thông tin?"}
    U --> E
    E -->|Có| L["Mô hình diễn đạt từ chứng cứ"]
    L --> A
    E -->|Chưa đủ| H["Giải thích giới hạn và đề nghị hỗ trợ"]
    L -->|Chưa đủ chứng cứ| H
    H --> F["Khách kiểm tra và xác nhận phiếu"]
    F --> M["Quản trị viên tiếp nhận, xử lý"]
```

Với giá, Python chọn đúng tập sản phẩm trước: yêu cầu liệt kê đầy đủ có phân trang; yêu cầu vài gợi ý có thể nhờ mô hình diễn đạt. Danh sách gaming ban đầu được tạo bằng Python. Khi khách đã nêu tên game, luồng tiếp nối tra tài liệu game, không tự dùng lại danh sách laptop trước đó để kết luận chơi được game.

Đây là sơ đồ nghiệp vụ; lỗi kết nối, quyền truy cập hoặc chỉ mục thật vẫn được báo riêng. Thiếu tài liệu game không đồng nghĩa chỉ mục sản phẩm đã hỏng.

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
- **Cấu hình game:** bản tóm tắt tiếng Việt từ Riot Games, trang Steam do Valve phát hành, HoYoverse, PUBG Support và BlueStacks Support; URL gốc và ngày đối chiếu được ghi trong TXT. Tài liệu BlueStacks là nguồn của nhà cung cấp giả lập, không phải công bố cấu hình PC của Garena.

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

### Tài liệu game trong bộ bàn giao

Lưu các TXT vào `data/game_requirements/` trong repository để người cài mới có thể nạp lại. Chỉ đưa file vào GitHub **chưa** tự tạo embeddings hoặc đưa nội dung vào Supabase. Thư mục này được bổ sung cùng bản README cập nhật; nếu thay README riêng, cần tải thêm các TXT vào đúng đường dẫn.

| File trong `data/game_requirements/` | Phạm vi / tên tài liệu nên dùng khi upload |
|---|---|
| `Free_Fire_BlueStacks5.txt` | Free Fire - BlueStacks 5 - yêu cầu và giới hạn |
| `PUBG_PC.txt` | PUBG PC - PUBG BATTLEGROUNDS - cấu hình tham khảo |
| `VALORANT_PC.txt` | VALORANT PC - cấu hình và điều kiện Windows |
| `LMHT_PC.txt` | Liên Minh Huyền Thoại - LMHT - LoL - League of Legends PC |
| `CS2_PC.txt` | CS2 - Counter-Strike 2 PC Windows |
| `Dota_2_PC.txt` | Dota 2 - Dota2 PC Windows |
| `Genshin_Impact_PC.txt` | Genshin Impact - Genshin - Nguyên Thần PC |
| `Honkai_Star_Rail_PC.txt` | Honkai Star Rail - Honkai: Star Rail - HSR PC |

Đặt tên có tên game để hỗ trợ truy xuất và lọc nguồn. Mỗi TXT có URL để dán vào form upload. Các file được đối chiếu ngày 14/12/2026; đây không phải ngày cập nhật của mọi trang nguồn. Tài liệu Honkai: Star Rail ghi rõ phạm vi thông báo phiên bản 4.7, không mặc định là phiên bản mới nhất về sau. Bảng nào chỉ có cấu hình tối thiểu thì không tự bổ sung cấu hình khuyến nghị.

Giữ nguyên các nguồn và ghi chú giới hạn khi chỉnh sửa. Các file game là bản tóm tắt từ thông tin công khai thực tế; khác tài liệu vệ sinh laptop mang nhãn mô phỏng. Không tải các file hướng dẫn nạp tài liệu vào kho RAG như kiến thức trả lời khách.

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
| `ai.py` | Điều phối câu hỏi, lọc giá/gaming, nhận lượt tên game/đổi game, chọn chứng cứ và gọi mô hình |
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
| `data/game_requirements/` | 8 TXT tham khảo cấu hình game, được upload riêng để lập chỉ mục |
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

### Bước 7: Nạp các tài liệu game

1. Trong **Quản trị → Tài liệu AI**, chọn từng TXT tại `data/game_requirements/`.
2. Nhập tên tài liệu theo bảng ở mục 5, có tên game đầy đủ hoặc viết tắt liên quan.
3. Dán URL nguồn trong TXT vào trường **URL nguồn**. Nếu file có nhiều URL, chọn nguồn chính đúng nội dung và giữ các URL còn lại trong file.
4. Bỏ chọn **Đây là tài liệu mô phỏng** với các bản tóm tắt nguồn game thực tế. Đọc nội dung, đối chiếu nguồn rồi đánh dấu **Tôi đã kiểm tra nội dung và cho phép dùng để trả lời khách hàng**.
5. Bấm **Đọc file và tạo embeddings**, chờ thông báo lập chỉ mục thành công rồi làm tiếp file khác.
6. Tạo cuộc trò chuyện mới và thử chuỗi kiểm tra game ở mục 10; mở **Dữ liệu tham khảo** để đối chiếu tên, nền tảng và nguồn.

File được lập chỉ mục ngay sau upload thành công. Không cần bấm thêm nút đồng bộ sản phẩm chỉ vì nạp các TXT game. Tải lại **cùng tên tài liệu** để thay thế bản đã có, không đổi tên mỗi lần và tạo nhiều bản trùng. Muốn chỉnh nội dung game, sửa TXT nguồn rồi upload lại, không chỉ sửa file trên GitHub.

## 9. Triển khai online

1. Đưa đầy đủ các module Python, `requirements.txt`, thư mục `sql` và `data` lên GitHub. Các file như `accounts.py`, `collector.py`, `support.py`, `rag_engine.py`, `handoff.py` phải có đúng tên và vị trí để ứng dụng import được. Không chỉ tải riêng `app.py` hoặc vài file vừa sửa.
2. Tạo ứng dụng trên Streamlit Community Cloud, chọn repository, nhánh và file chạy `app.py`.
3. Chọn môi trường Python phù hợp với dự án.
4. Cấu hình Secrets trong phần quản lý ứng dụng.
5. Sử dụng Supabase đã có đủ bảng, RLS và dữ liệu.
6. Chờ cài thư viện, mở ứng dụng và kiểm tra lại các luồng chính.

Nếu local và online dùng cùng Supabase và cùng model embeddings, bản online có thể sử dụng các vector đã lưu mà không cần tạo lại toàn bộ. Lưu sản phẩm hoặc tài liệu từ một bản sẽ cập nhật database chung; cần kiểm tra dữ liệu trước khi thao tác.

Website nguồn có thể từ chối thu thập bằng HTTP 403 hoặc giới hạn yêu cầu. Khi đó công cụ dừng, không vượt chặn. Có thể sử dụng dataset đã lưu để demo; thử từ local chỉ khi nguồn vẫn cho phép truy cập, không bảo đảm sẽ thành công.

### Cập nhật phiên bản đang chạy

- Khi chỉ chỉnh logic `ai.py` hoặc CSS `app.py`, cập nhật đúng file trên GitHub và chờ Streamlit nạp commit mới. Không phải đồng bộ embeddings chỉ vì sửa Python/CSS.
- Kiểm tra bằng **Trò chuyện mới**. Nếu hành vi cũ còn xuất hiện, kiểm tra file/nhánh/commit ứng dụng đang dùng và log triển khai; có thể reboot một lần khi cần nạp lại. Reboot không thay thế việc kiểm tra lỗi hoặc đồng bộ dữ liệu nguồn đã thay đổi.
- Khi thay sản phẩm/kiến thức, đồng bộ chỉ mục theo quy trình cũ. Khi thay model embeddings hoặc cách tạo nội dung nhúng, cần kiểm tra tính tương thích và tạo lại chỉ mục phù hợp.
- Các vector lưu trong Supabase không bị xóa chỉ vì đóng tab quản trị hoặc reboot app. Người dùng/tài khoản khác không cần đồng bộ riêng chỉ vì mở web ở máy khác.
- Local và online chỉ chia sẻ dữ liệu khi trỏ cùng dự án Supabase. Nạp tài liệu trên local không tự làm một database online khác có tài liệu đó.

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
| Ngân sách 20 triệu → nhu cầu gaming | Danh sách ban đầu giữ giá trong mức, có bằng chứng GPU rời; chưa cam kết chơi được từng game |
| AI hỏi game → “Free Fire” | Tra đúng tài liệu và phạm vi giả lập; thiếu tài liệu thì giải thích rõ và hiện hỗ trợ |
| “Vậy còn PUBG” → “Còn Valorant thì sao?” | Nhận đúng game mới trong ngữ cảnh, giữ ngân sách gần đây, không hỏi lại tên game đã cung cấp |
| Thử LMHT, CS2, Dota 2, Genshin Impact, Honkai Star Rail | Dẫn nguồn phù hợp, phân biệt tối thiểu/khuyến nghị và phiên bản/nền tảng |
| Tải TXT/PDF có nội dung riêng rồi hỏi | Truy xuất được nội dung và dẫn đúng tài liệu; PDF có số trang khi phù hợp |
| Hỏi điều không có đủ chứng cứ | Không tự đưa ra cam kết; đề nghị nhân viên khi cần |
| Nhắn “Tôi muốn gặp nhân viên” | Hiện mục hỗ trợ; khách phải xác nhận trước khi tạo phiếu |
| Khách gửi phiếu, quản trị cập nhật | Phiếu được lưu và khách xem được tiến độ |
| Đăng nhập bằng các vai trò khác nhau | Menu đúng vai trò và quyền dữ liệu phù hợp |

Một chuỗi demo ngắn: **“Tìm laptop gaming” → “Ngân sách 20 triệu” → “Free Fire” → “Vậy còn PUBG” → “Còn Valorant thì sao?” → “Tôi muốn gặp nhân viên”**. Chỉ gửi phiếu khi khách đã kiểm tra và xác nhận. Chuỗi này đã được thử thủ công trong quá trình phát triển; chưa phải bài đo tải hoặc đánh giá độ chính xác trên mọi câu hỏi.

## 11. Giới hạn hiện tại

- Giá là dữ liệu tham khảo tại thời điểm thu thập; chưa xác minh tồn kho trực tiếp.
- Có thể còn thiếu CPU, RAM, GPU hoặc các trường khác nếu nguồn chưa cung cấp hoặc chưa trích xuất được.
- Embeddings giúp tìm thông tin gần nghĩa, không chứng minh thông tin đúng. Ngưỡng cosine khởi đầu cần được kiểm tra trên dữ liệu thực tế, không phải điểm xác suất chính xác.
- Bộ lọc số học theo giá được xử lý trực tiếp; các yêu cầu phức tạp về cấu hình vẫn cần kiểm tra kết quả tư vấn.
- Sàng lọc gaming dựa trên bằng chứng GPU và ngân sách là bước chọn ban đầu, chưa có benchmark, TGP, bảng quy đổi CPU/GPU hoặc bộ so khớp từng laptop với từng game. Có GPU rời không đồng nghĩa mọi game đều phù hợp.
- Nhận diện tên game/đổi game dùng quy tắc theo ngữ cảnh gần đây, chưa bao phủ mọi cách nói; ngân sách không được giữ vô hạn trong lịch sử rất dài.
- Truy xuất tên game chưa chứng minh tài liệu đúng phiên bản hoặc đủ để kết luận hiệu năng; nguồn và yêu cầu có thể thay đổi.
- Lượt tên game tra tài liệu để giải thích yêu cầu; chưa tự chọn lại laptop hoặc xác minh FPS cho máy đã gợi ý.
- Có thông báo lỗi riêng khi chỉ mục hoặc dịch vụ thực sự không sẵn sàng. Thêm tài liệu game không sửa mọi lỗi RAG hoặc lưu hội thoại.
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

Nguồn tham khảo game: các URL trong `data/game_requirements/*.txt` (Riot Games, Valve/Steam, HoYoverse, PUBG Support, BlueStacks Support). Đọc ngày đối chiếu và phạm vi trong từng tài liệu trước khi áp dụng.
