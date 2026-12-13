import uuid
import pandas as pd
import streamlit as st
import time

from chat_history import (
    luu_luot_chat,
    phan_loai,
    LoiLuuChat
)

st.set_page_config(
    page_title="Laptop AI",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    .stApp {
        background: #212121;
    }

    [data-testid="stSidebar"] {
        background: #171717;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .stMainBlockContainer {
        max-width: 860px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] .stButton button {
        text-align: left;
        justify-content: flex-start;
        border-radius: 10px;
    }

    .stButton button {
        border: 1px solid #414141;
        background: transparent;
        transition: background 0.15s;
    }

    .stButton button:hover {
        background: #333333;
        border-color: #666666;
        color: #ffffff;
    }

    [data-testid="stChatMessage"] {
        background: transparent;
        border-radius: 16px;
        padding: 1rem;
        margin-bottom: 0.7rem;
    }

    [data-testid="stChatInput"] {
        border-radius: 24px;
        border: 1px solid #484848;
        background: #2f2f2f;
    }

    .welcome {
        text-align: center;
        padding: clamp(45px, 12vh, 140px) 0 24px;
    }

    .welcome-icon {
        font-size: 44px;
        margin-bottom: 16px;
    }

    .welcome h1 {
        font-size: clamp(26px, 4vw, 38px);
        font-weight: 600;
        letter-spacing: -1px;
        margin-bottom: 10px;
    }

    .welcome p {
        color: #aaaaaa;
        font-size: 16px;
        line-height: 1.7;
    }

    .brand {
        font-size: 21px;
        font-weight: 600;
        padding: 4px 0 18px;
    }

    .topbar {
        font-size: 19px;
        font-weight: 600;
        color: #dddddd;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)


def tao_chat():
    ma = uuid.uuid4().hex

    st.session_state.cac_chat[ma] = {
        "ten": "Cuộc trò chuyện mới",
        "tin_nhan": []
    }

    st.session_state.chat_hien_tai = ma


def mo_chat(ma):
    st.session_state.chat_hien_tai = ma
    st.session_state.trang = "Chat"


def chat_moi():
    tao_chat()
    st.session_state.trang = "Chat"


def chuyen_trang(ten):
    st.session_state.trang = ten


if "cac_chat" not in st.session_state:
    st.session_state.cac_chat = {}

if not st.session_state.cac_chat:
    tao_chat()

if (
    st.session_state.get("chat_hien_tai")
    not in st.session_state.cac_chat
):
    st.session_state.chat_hien_tai = next(
        iter(st.session_state.cac_chat)
    )

if "trang" not in st.session_state:
    st.session_state.trang = "Chat"


# Thanh bên: chỉ chứa menu và lịch sử chat.
with st.sidebar:
    st.markdown(
        '<div class="brand">💻 Laptop AI</div>',
        unsafe_allow_html=True
    )

    st.button(
        "＋ Cuộc trò chuyện mới",
        on_click=chat_moi,
        use_container_width=True
    )

    st.caption("CUỘC TRÒ CHUYỆN")

    for ma, cuoc_chat in reversed(
        list(st.session_state.cac_chat.items())
    ):
        dang_chon = (
            ma == st.session_state.chat_hien_tai
            and st.session_state.trang == "Chat"
        )

        st.button(
            cuoc_chat["ten"],
            key=f"chat_{ma}",
            on_click=mo_chat,
            args=(ma,),
            type="primary" if dang_chon else "secondary",
            use_container_width=True
        )

    st.divider()

    with st.expander("Không gian cửa hàng"):
        for ten in [
            "Danh sách laptop",
            "Kho kiến thức",
            "Phiếu hỗ trợ",
            "Thống kê",
            "Quản trị"
        ]:
            st.button(
                ten,
                key=f"trang_{ten}",
                on_click=chuyen_trang,
                args=(ten,),
                use_container_width=True
            )

    st.caption("Trợ lý tư vấn và hỗ trợ khách hàng")


# Nội dung trang nằm ngoài sidebar.
if st.session_state.trang != "Chat":
    st.title(st.session_state.trang)

    if st.session_state.trang == "Quản trị":
        from admin import trang_quan_tri

        trang_quan_tri()

    elif st.session_state.trang == "Phiếu hỗ trợ":
        from support import hien_thi_ho_tro

        hien_thi_ho_tro()

    elif st.session_state.trang == "Thống kê":
        from stats import hien_thi_thong_ke

        hien_thi_thong_ke()

    elif st.session_state.trang == "Kho kiến thức":
        from knowledge import hien_thi_kho

        hien_thi_kho()

    elif st.session_state.trang == "Danh sách laptop":
        try:
            from db import lay_laptop

            du_lieu = lay_laptop()

        except Exception:
            st.error(
                "Không đọc được dữ liệu từ Supabase. "
                "Hãy kiểm tra kết nối mạng, cấu hình "
                "secrets.toml và bảng products."
            )

        else:
            st.success(
                "Đã kết nối và đọc dữ liệu từ Supabase."
            )

            if not du_lieu:
                st.info(
                    "Bảng laptop đang trống. "
                    "Bước tiếp theo sẽ nhập dữ liệu thực tế."
                )

            else:
                df = pd.DataFrame(du_lieu)

                cot1, cot2 = st.columns(2)

                with cot1:
                    tu_khoa = st.text_input(
                        "Tìm laptop",
                        placeholder="Nhập tên laptop..."
                    )

                with cot2:
                    cac_hang = sorted(
                        df["brand"].dropna().unique().tolist()
                    )

                    hang = st.selectbox(
                        "Hãng sản xuất",
                        ["Tất cả"] + cac_hang
                    )

                if tu_khoa.strip():
                    df = df[
                        df["name"].str.contains(
                            tu_khoa.strip(),
                            case=False,
                            regex=False,
                            na=False
                        )
                    ]

                if hang != "Tất cả":
                    df = df[df["brand"] == hang]

                st.caption(
                    f"Tìm thấy {len(df)} sản phẩm"
                )

                st.dataframe(
                    df.drop(columns=["id"], errors="ignore"),
                    hide_index=True,
                    use_container_width=True,
                    column_config={
                        "name": "Tên laptop",
                        "brand": "Hãng",
                        "cpu": "CPU",
                        "ram_gb": "RAM (GB)",
                        "ssd_gb": "SSD (GB)",
                        "gpu": "GPU",
                        "price": st.column_config.NumberColumn(
                            "Giá (VNĐ)",
                            format="%d"
                        ),
                        "source_url": st.column_config.LinkColumn(
                            "Nguồn",
                            display_text="Xem nguồn"
                        )
                    }
                )

    else:
        st.info(
            "Chức năng này sẽ được xây dựng ở bước tiếp theo."
        )

    st.button(
        "← Quay lại trò chuyện",
        on_click=chuyen_trang,
        args=("Chat",)
    )

    # Chỉ dừng trước giao diện chat khi đang mở trang khác.
    st.stop()


# Giao diện trò chuyện.
st.markdown(
    '<div class="topbar">Laptop AI</div>',
    unsafe_allow_html=True
)

chat = st.session_state.cac_chat[
    st.session_state.chat_hien_tai
]

tin_nhan = chat["tin_nhan"]
goi_y = None

if not tin_nhan:
    st.markdown("""
    <div class="welcome">
        <div class="welcome-icon">💻</div>
        <h1>Hôm nay bạn cần tìm laptop nào?</h1>
        <p>
            Tìm chiếc máy phù hợp với ngân sách,<br>
            công việc và những điều bạn yêu thích.
        </p>
    </div>
    """, unsafe_allow_html=True)

    cac_goi_y = [
        (
            "🎓 Học tập",
            "Tư vấn laptop cho sinh viên dưới 15 triệu"
        ),
        (
            "💻 Lập trình",
            "Tôi cần laptop học lập trình, RAM 16 GB"
        ),
        (
            "🎮 Giải trí",
            "Tôi muốn tìm laptop vừa học vừa chơi game"
        ),
        (
            "🛡️ Bảo hành",
            "Cho tôi biết chính sách bảo hành"
        )
    ]

    for hang in range(2):
        cot = st.columns(2)

        for i in range(2):
            vi_tri = hang * 2 + i
            nhan, noi_dung = cac_goi_y[vi_tri]

            with cot[i]:
                if st.button(
                    nhan,
                    key=f"goi_y_{vi_tri}",
                    help=noi_dung,
                    use_container_width=True
                ):
                    goi_y = noi_dung

    st.caption(
        "Thông tin tư vấn dựa trên dữ liệu được cung cấp. "
        "Giá và tình trạng hàng cần được xác nhận."
    )

for tin in tin_nhan:
    avatar = "👤" if tin["role"] == "user" else "💻"

    with st.chat_message(tin["role"], avatar=avatar):
        st.markdown(tin["content"])
        
        if tin.get("log_payload") and not tin.get("da_luu"):
            st.warning(
                "Câu trả lời này chưa được lưu vào database."
            )

            if st.button(
                "Thử lưu hội thoại",
                key=f"luu_lai_{tin['log_payload']['id']}"
            ):
                try:
                    luu_luot_chat(tin["log_payload"])

                except LoiLuuChat as e:
                    st.error(str(e))

                else:
                    tin["da_luu"] = True
                    st.rerun()

        if tin.get("nguon"):
            with st.expander("Dữ liệu tham khảo"):
                for nguon in tin["nguon"]:
                    nhan = (
                        f"[{nguon['so']}] {nguon['ten']}"
                    )

                    if nguon.get("mo_phong"):
                        nhan += " · Mô phỏng"

                    if nguon.get("url"):
                        st.link_button(nhan, nguon["url"])
                    else:
                        st.caption(nhan)

cau_hoi = st.chat_input(
    "Nhắn cho Laptop AI...",
    max_chars=4000
)

cau_hoi = cau_hoi or goi_y

if chat.get("cau_hoi_loi"):
    st.caption(
        "Tin nhắn chưa gửi thành công: "
        + chat["cau_hoi_loi"]
    )

    if st.button("Thử gửi lại", key="thu_gui_lai"):
        cau_hoi = chat["cau_hoi_loi"]

if cau_hoi and cau_hoi.strip():
    cau_hoi = cau_hoi.strip()

    try:
        from ai import tra_loi, LoiAI

        bat_dau = time.perf_counter()

        with st.spinner("Đang tra cứu và trả lời..."):
            cau_tra_loi, nguon = tra_loi(
                cau_hoi,
                tin_nhan
            )

        thoi_gian_ms = max(
            0,
            int((time.perf_counter() - bat_dau) * 1000)
        )

    except ImportError:
        chat["cau_hoi_loi"] = cau_hoi

        st.error(
            "Chưa tải được mô-đun AI. "
            "Kiểm tra ai.py và các thư viện."
        )

    except LoiAI as e:
        chat["cau_hoi_loi"] = cau_hoi
        st.error(str(e))

    except Exception:
        chat["cau_hoi_loi"] = cau_hoi

        st.error(
            "Có lỗi khi xử lý câu hỏi. "
            "Hãy kiểm tra cấu hình và thử lại."
        )

    else:
        chat.pop("cau_hoi_loi", None)

        if not tin_nhan:
            chat["ten"] = (
                cau_hoi[:32] + "…"
                if len(cau_hoi) > 32
                else cau_hoi
            )

        ban_ghi = {
            "id": str(uuid.uuid4()),
            "conversation_id": str(
                uuid.UUID(st.session_state.chat_hien_tai)
            ),
            "question": cau_hoi,
            "answer": cau_tra_loi,
            "category": phan_loai(cau_hoi),
            "response_ms": thoi_gian_ms,
            "source_refs": nguon
        }

        # Hiển thị câu trả lời dù bước lưu database gặp lỗi.
        tin_ai = {
            "role": "assistant",
            "content": cau_tra_loi,
            "nguon": nguon,
            "log_payload": ban_ghi,
            "da_luu": False
        }

        try:
            luu_luot_chat(ban_ghi)

        except LoiLuuChat:
            # Giao diện sẽ hiện nút thử lưu lại.
            pass

        else:
            tin_ai["da_luu"] = True

        tin_nhan.append({
            "role": "user",
            "content": cau_hoi
        })

        tin_nhan.append(tin_ai)

        st.rerun()