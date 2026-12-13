import uuid
import html
import pandas as pd
import streamlit as st
import time

from chat_history import (
    luu_luot_chat,
    phan_loai,
    LoiLuuChat
)

from accounts import (
    lay_tai_khoan,
    hien_thi_dang_nhap,
    hien_thi_dang_ky,
    dang_xuat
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

    /* Sidebar: thao tác mới, lịch sử cuộn, tài khoản sát đáy. */
    [data-testid="stSidebar"] {
        border-right: 1px solid #292929;
    }

    [data-testid="stSidebar"] {
        height: 100dvh !important;
        overflow: hidden !important;
    }

    [data-testid="stSidebarContent"] {
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        overflow: hidden !important;
    }

    [data-testid="stSidebarHeader"] {
        flex: 0 0 auto !important;
    }

    [data-testid="stSidebarUserContent"] {
        flex: 1 1 0 !important;
        min-height: 0 !important;
        padding: 0 0.8rem 0.5rem !important;
        display: flex !important;
        flex-direction: column !important;
        overflow: hidden !important;
    }

    [data-testid="stSidebarUserContent"] > div {
        flex: 1 1 0 !important;
        min-height: 0 !important;
        height: 100% !important;
    }

    [data-testid="stSidebarUserContent"] > div > .stVerticalBlock {
        flex: 1 1 0 !important;
        min-height: 0 !important;
        height: 100% !important;
    }

    [data-testid="stSidebar"] [data-testid="stLayoutWrapper"]:has(> .st-key-sidebar_shell) {
        flex: 1 1 0 !important;
        height: 100% !important;
        min-height: 0 !important;
        overflow: hidden !important;
    }

    .st-key-sidebar_shell {
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 0 !important;
        height: 100% !important;
        min-height: 0 !important;
        overflow: hidden !important;
        gap: 10px !important;
    }

    .st-key-sidebar_shell > .stElementContainer {
        flex: 0 0 auto !important;
    }

    .sidebar-brand {
        font-size: 21px;
        font-weight: 650;
        padding: 0 8px 12px;
        letter-spacing: -0.4px;
    }

    [data-testid="stSidebar"] .stButton button {
        border: 0;
        min-height: 38px;
        padding: 8px 10px;
        background: transparent;
        color: #e5e5e5;
        justify-content: flex-start;
        border-radius: 8px;
        box-shadow: none;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background: #292929;
        color: #ffffff;
    }

    .st-key-new_chat button {
        background: #242424 !important;
    }

    .st-key-sidebar_shell [data-testid="stLayoutWrapper"]:has(> .st-key-sidebar_recent) {
        flex: 1 1 0 !important;
        height: 0 !important;
        min-height: 0 !important;
        overflow: hidden !important;
    }

    .st-key-sidebar_recent {
        flex: 1 1 auto !important;
        height: 100% !important;
        min-height: 0 !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        overscroll-behavior: contain;
        padding: 5px 2px 12px 0;
        scrollbar-width: thin;
        scrollbar-color: #626262 transparent;
        scrollbar-gutter: stable;
        touch-action: pan-y;
    }

    .st-key-sidebar_recent > * {
        flex-shrink: 0 !important;
    }

    .st-key-sidebar_recent::-webkit-scrollbar {
        width: 6px;
    }

    .st-key-sidebar_recent::-webkit-scrollbar-thumb {
        background: #626262;
        border-radius: 10px;
    }

    .st-key-sidebar_recent [data-testid="stVerticalBlock"] {
        gap: 3px;
    }

    .st-key-sidebar_recent button[kind="primary"] {
        background: #2b2b2b;
        color: #ffffff;
    }

    .st-key-sidebar_recent button p {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        text-align: left;
    }

    .st-key-sidebar_shell [data-testid="stLayoutWrapper"]:has(> .st-key-sidebar_account) {
        flex: 0 0 auto !important;
        height: auto !important;
        min-height: 0 !important;
        margin-top: auto;
    }

    .st-key-sidebar_account {
        position: static !important;
        flex: 0 0 auto !important;
        height: auto !important;
        min-height: 0 !important;
        width: 100%;
        background: #171717;
        border-top: 1px solid #292929;
        padding: 10px 4px 2px;
    }

    .st-key-sidebar_account .stHorizontalBlock {
        flex-wrap: nowrap !important;
    }

    .profile-avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: #a74b3a;
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12px;
        font-weight: 600;
        margin-top: 2px;
    }

    .profile-avatar.guest {
        background: #474747;
    }

    .st-key-sidebar_account [data-testid="stPopover"] button {
        justify-content: space-between;
        border: 0;
        background: transparent;
        border-radius: 8px;
        min-height: 36px;
        padding: 4px 6px;
        box-shadow: none;
    }

    .st-key-sidebar_account [data-testid="stPopover"] button:hover {
        background: #292929;
    }

    .st-key-sidebar_account [data-testid="stCaptionContainer"] {
        margin-top: -5px;
        padding-left: 6px;
        font-size: 11px;
    }


    /* Bong bóng người dùng: bên phải, nền xanh nhạt. */
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        width: fit-content !important;
        max-width: 80% !important;
        min-width: 0 !important;
        margin-left: auto !important;
        margin-right: 0 !important;
        align-self: flex-end !important;
        background: #1e467c !important;
        color: #ffffff !important;
        border: 1px solid #2d5c93;
        border-radius: 22px 22px 6px 22px !important;
        padding: 13px 18px !important;
        margin-top: 8px;
        margin-bottom: 24px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) > [data-testid="stChatMessageAvatarUser"] {
        display: none !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
        min-width: 0 !important;
        color: #ffffff !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] {
        color: #ffffff !important;
        overflow-wrap: anywhere;
        line-height: 1.65;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] :is(p, li, h1, h2, h3, h4, blockquote, strong, em) {
        color: inherit !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] p:last-child {
        margin-bottom: 0;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) a {
        color: #b8dcff !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) pre {
        background: #18385f !important;
        color: #ffffff !important;
        border-radius: 10px;
        max-width: 100%;
        overflow-x: auto;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) code {
        color: #ffffff !important;
    }

    /* AI giữ bên trái, đủ chiều rộng cho bảng và nguồn tham khảo. */
    [data-testid="stChatMessage"]:not(:has([data-testid="stChatMessageAvatarUser"])) {
        width: 100% !important;
        max-width: 100% !important;
        margin-left: 0 !important;
        margin-right: auto !important;
        background: transparent !important;
        border: 0;
        box-shadow: none;
        padding: 10px 0 !important;
        margin-bottom: 24px !important;
    }

    @media (max-width: 640px) {
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
            max-width: 92% !important;
            padding: 11px 14px !important;
            border-radius: 18px 18px 5px 18px !important;
        }
    }

    .st-key-admin_products_panel .st-key-admin_dang_xuat {
        display: none !important;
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


tai_khoan = lay_tai_khoan()
ten_tai_khoan = tai_khoan["name"]
vai_tro = tai_khoan["label"]
loai_tai_khoan = tai_khoan["role"]
da_dang_nhap = loai_tai_khoan != "guest"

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


# Thanh bên: Trò chuyện mới, Gần đây và tài khoản.
if "auth_notice" in st.session_state:
    st.toast(st.session_state.pop("auth_notice"))

with st.sidebar:
    with st.container(key="sidebar_shell", height="stretch", border=False):
        st.markdown(
            '<div class="sidebar-brand">Laptop AI</div>',
            unsafe_allow_html=True
        )

        st.button(
            "Trò chuyện mới",
            icon=":material/edit_square:",
            key="new_chat",
            on_click=chat_moi,
            use_container_width=True
        )

        with st.container(key="sidebar_recent", height="stretch", border=False):
            st.caption("Gần đây")

            cac_chat_gan_day = [
                (ma, cuoc_chat)
                for ma, cuoc_chat in reversed(
                    list(st.session_state.cac_chat.items())
                )
                if cuoc_chat["tin_nhan"]
            ]

            if not cac_chat_gan_day:
                st.caption("Chưa có cuộc trò chuyện nào.")

            for ma, cuoc_chat in cac_chat_gan_day:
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
                    help=cuoc_chat["ten"],
                    use_container_width=True
                )

        with st.container(key="sidebar_account"):
            cot_avatar, cot_tai_khoan = st.columns(
                [0.16, 0.84], gap="small"
            )

            with cot_avatar:
                cac_tu = ten_tai_khoan.split()
                chu_cai = "".join(
                    tu[0] for tu in cac_tu[-2:]
                ).upper() or "K"

                lop = "profile-avatar" if da_dang_nhap else "profile-avatar guest"

                st.markdown(
                    f'<div class="{lop}">{html.escape(chu_cai)}</div>',
                    unsafe_allow_html=True
                )

            with cot_tai_khoan:
                with st.popover(
                    ten_tai_khoan,
                    use_container_width=True
                ):
                    st.text(ten_tai_khoan)
                    st.caption(vai_tro)
                    st.divider()

                    if loai_tai_khoan == "guest":
                        cac_chuc_nang = [
                            "Đăng nhập khách hàng",
                            "Đăng ký khách hàng",
                            "Đăng nhập quản trị viên"
                        ]
                    elif loai_tai_khoan == "customer":
                        cac_chuc_nang = [
                            "Danh sách laptop",
                            "Phiếu hỗ trợ"
                        ]
                    else:
                        cac_chuc_nang = [
                            "Danh sách laptop",
                            "Phiếu hỗ trợ",
                            "Thống kê",
                            "Quản trị"
                        ]

                    for ten in cac_chuc_nang:
                        st.button(
                            ten,
                            key=f"account_page_{ten}",
                            on_click=chuyen_trang,
                            args=(ten,),
                            use_container_width=True
                        )

                    if da_dang_nhap:
                        st.divider()
                        st.button(
                            "Đăng xuất",
                            key="account_logout",
                            on_click=dang_xuat,
                            use_container_width=True
                        )

                st.caption(vai_tro)


# Kiểm tra quyền truy cập trang, không chỉ ẩn nút trên giao diện.
cac_trang_duoc_phep = {
    "guest": {
        "Chat", "Đăng nhập khách hàng", "Đăng ký khách hàng",
        "Đăng nhập quản trị viên"
    },
    "customer": {"Chat", "Danh sách laptop", "Phiếu hỗ trợ"},
    "admin": {"Chat", "Danh sách laptop", "Phiếu hỗ trợ", "Thống kê", "Quản trị"}
}

if st.session_state.trang not in cac_trang_duoc_phep[loai_tai_khoan]:
    st.session_state.trang = "Chat"
    st.info("Tài khoản hiện tại không có quyền truy cập trang này.")


if st.session_state.trang != "Chat":
    st.title(st.session_state.trang)

    if st.session_state.trang == "Đăng nhập khách hàng":
        hien_thi_dang_nhap("customer")

    elif st.session_state.trang == "Đăng ký khách hàng":
        hien_thi_dang_ky()

    elif st.session_state.trang == "Đăng nhập quản trị viên":
        hien_thi_dang_nhap("admin")

    elif st.session_state.trang == "Quản trị":
        from admin import trang_quan_tri
        from collector import hien_thi_thu_thap

        tab_san_pham, tab_thu_thap, tab_rag = st.tabs([
            "Quản lý sản phẩm", "Thu thập dữ liệu", "Tài liệu AI"
        ])

        with tab_san_pham:
            with st.container(key="admin_products_panel"):
                trang_quan_tri()

        with tab_thu_thap:
            hien_thi_thu_thap()

        with tab_rag:
            from rag_engine import hien_thi_quan_tri_rag
            hien_thi_quan_tri_rag()

    elif st.session_state.trang == "Phiếu hỗ trợ":
        if loai_tai_khoan == "admin":
            from support import quan_tri_phieu

            st.subheader("Xử lý phiếu")
            quan_tri_phieu()

        else:
            from support import form_gui_phieu, phieu_cua_khach

            form_gui_phieu()
            st.divider()
            phieu_cua_khach()

    elif st.session_state.trang == "Thống kê":
        from stats import hien_thi_thong_ke

        hien_thi_thong_ke()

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

                if "collected_at" in df.columns:
                    df["collected_at"] = pd.to_datetime(
                        df["collected_at"],
                        utc=True,
                        errors="coerce"
                    ).dt.strftime("%d/%m/%Y %H:%M UTC")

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

                st.caption(
                    "Giá bên ngoài là giá tham khảo tại thời điểm "
                    "thu thập, không xác nhận tồn kho cửa hàng demo."
                )

                st.dataframe(
                    df.reindex(columns=[
                        "name", "brand", "cpu", "ram_gb", "ssd_gb",
                        "gpu", "price", "source_name", "collected_at",
                        "source_url"
                    ]),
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
                            "Giá tham khảo (VNĐ)",
                            format="%d"
                        ),
                        "source_name": "Nguồn dữ liệu",
                        "collected_at": "Thời điểm thu thập",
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

for thu_tu_tin, tin in enumerate(tin_nhan):
    avatar = None if tin["role"] == "user" else "💻"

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

        if tin["role"] == "assistant" and tin.get("can_nhan_vien"):
            from handoff import hien_thi_chuyen_nhan_vien
            hien_thi_chuyen_nhan_vien(
                tin, tin_nhan[:thu_tu_tin + 1],
                f"{st.session_state.chat_hien_tai}_{thu_tu_tin}"
            )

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
            "can_nhan_vien": bool(st.session_state.get("rag_can_nhan_vien")),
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
