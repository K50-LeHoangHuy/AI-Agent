import uuid
from datetime import datetime, timedelta, timezone

import streamlit as st

from chat_history import lay_phien_khach


CAC_TRANG_THAI = [
    "Mới",
    "Đang xử lý",
    "Đã giải quyết"
]

MUI_GIO_VN = timezone(timedelta(hours=7))


def dinh_dang_thoi_gian(gia_tri):
    try:
        thoi_gian = datetime.fromisoformat(
            gia_tri.replace("Z", "+00:00")
        )

        return thoi_gian.astimezone(
            MUI_GIO_VN
        ).strftime("%d/%m/%Y %H:%M")

    except (ValueError, TypeError, AttributeError):
        return "Chưa xác định"


def hien_thi_chi_tiet(phieu):
    st.caption(f"Mã phiếu: {phieu['id']}")

    st.write("**Trạng thái:**", phieu["status"])

    st.write(
        "**Thời điểm gửi:**",
        dinh_dang_thoi_gian(phieu["created_at"])
    )

    st.write("**Khách hàng:**", phieu["customer_name"])
    st.write("**Liên hệ:**", phieu["contact"])

    st.write("**Nội dung yêu cầu:**")
    st.write(phieu["description"])

    if phieu.get("staff_note"):
        st.write("**Phản hồi của cửa hàng:**")
        st.write(phieu["staff_note"])


def form_gui_phieu():
    st.subheader("Gửi yêu cầu hỗ trợ")

    st.caption(
        "Yêu cầu được lưu trên website để quản trị viên xử lý. "
        "Hệ thống chưa gửi email hoặc SMS tự động."
    )

    if st.session_state.get("ticket_da_gui"):
        ma = st.session_state.ticket_da_gui

        st.success(f"Đã tiếp nhận yêu cầu. Mã phiếu: {ma}")

        if st.button("Gửi yêu cầu khác"):
            st.session_state.pop("ticket_da_gui", None)
            st.session_state.pop("ticket_draft_id", None)
            st.rerun()

        return

    if "ticket_draft_id" not in st.session_state:
        st.session_state.ticket_draft_id = str(uuid.uuid4())

    ma_phieu = st.session_state.ticket_draft_id

    with st.form(f"gui_phieu_{ma_phieu}"):
        ten = st.text_input(
            "Tên người gửi",
            max_chars=100
        )

        lien_he = st.text_input(
            "Email hoặc số điện thoại liên hệ",
            max_chars=200
        )

        tieu_de = st.text_input(
            "Tiêu đề yêu cầu",
            placeholder="Ví dụ: Cần hỗ trợ kiểm tra bảo hành",
            max_chars=200
        )

        noi_dung = st.text_area(
            "Mô tả yêu cầu",
            placeholder=(
                "Tên sản phẩm, vấn đề cần hỗ trợ "
                "và thông tin liên quan..."
            ),
            max_chars=4000,
            height=160
        )

        st.caption(
            "Không nhập mật khẩu thiết bị, mật khẩu tài khoản "
            "hoặc thông tin thẻ thanh toán."
        )

        gui = st.form_submit_button("Gửi yêu cầu")

    if not gui:
        return

    ten = ten.strip()
    lien_he = lien_he.strip()
    tieu_de = tieu_de.strip()
    noi_dung = noi_dung.strip()

    if not all([ten, lien_he, tieu_de, noi_dung]):
        st.error("Vui lòng điền đầy đủ các trường.")
        return

    ma_chat = st.session_state.get("chat_hien_tai")

    du_lieu = {
        "id": ma_phieu,
        "conversation_id": (
            str(uuid.UUID(ma_chat)) if ma_chat else None
        ),
        "customer_name": ten,
        "contact": lien_he,
        "subject": tieu_de,
        "description": noi_dung
    }

    try:
        db = lay_phien_khach()

        # Nếu lần trước đã lưu nhưng mất phản hồi mạng,
        # dùng lại ID để tránh tạo phiếu trùng khi thử lại.
        da_co = (
            db.table("support_tickets")
            .select("id")
            .eq("id", ma_phieu)
            .limit(1)
            .execute()
            .data
        )

        if not da_co:
            ket_qua = (
                db.table("support_tickets")
                .insert(du_lieu)
                .execute()
            )

            if not ket_qua.data:
                st.error("Database chưa xác nhận tạo phiếu.")
                return

    except Exception:
        st.error(
            "Chưa xác nhận được việc gửi phiếu. "
            "Kiểm tra kết nối, Anonymous Sign-Ins "
            "và quyền INSERT của support_tickets, rồi thử lại."
        )
        return

    st.session_state.ticket_da_gui = ma_phieu
    st.rerun()


def phieu_cua_khach():
    st.subheader("Yêu cầu của bạn")

    db = st.session_state.get("guest_db")

    if db is None:
        st.info("Chưa có phiên khách để tải yêu cầu.")
        return

    try:
        danh_sach = (
            db.table("support_tickets")
            .select("*")
            .order("created_at", desc=True)
            .limit(20)
            .execute()
            .data
        )

    except Exception:
        st.error("Chưa tải được các yêu cầu của bạn.")
        return

    if not danh_sach:
        st.info("Bạn chưa có yêu cầu hỗ trợ trong phiên này.")
        return

    st.caption("Hiển thị tối đa 20 yêu cầu gần nhất của phiên khách.")

    for phieu in danh_sach:
        nhan = (
            f"{phieu['subject']} · {phieu['status']}"
        )

        with st.expander(nhan):
            hien_thi_chi_tiet(phieu)


def quan_tri_phieu():
    db = st.session_state.get("admin_db")

    if db is None:
        st.info("Đăng nhập tại mục Quản trị để xử lý phiếu.")
        return

    try:
        nguoi_dung = db.auth.get_user().user

        hop_le = (
            nguoi_dung is not None
            and str(nguoi_dung.id)
            == str(st.secrets["ADMIN_USER_ID"]).strip()
        )

    except Exception:
        st.warning(
            "Chưa xác minh được phiên quản trị. "
            "Hãy kiểm tra mạng hoặc đăng nhập lại."
        )
        return

    if not hop_le:
        st.error("Tài khoản không có quyền xử lý phiếu.")
        return

    loc = st.selectbox(
        "Lọc trạng thái",
        ["Tất cả"] + CAC_TRANG_THAI
    )

    st.button("Làm mới danh sách", key="lam_moi_phieu")

    try:
        truy_van = (
            db.table("support_tickets")
            .select("*")
        )

        if loc != "Tất cả":
            truy_van = truy_van.eq("status", loc)

        danh_sach = (
            truy_van
            .order("created_at", desc=True)
            .limit(100)
            .execute()
            .data
        )

    except Exception:
        st.error(
            "Không tải được phiếu. Kiểm tra quyền SELECT "
            "và UID quản trị trong chính sách."
        )
        return

    if "ticket_thong_bao" in st.session_state:
        st.success(
            st.session_state.pop("ticket_thong_bao")
        )

    if not danh_sach:
        st.info("Không có phiếu phù hợp.")
        return

    st.caption("Hiển thị tối đa 100 phiếu mới nhất theo bộ lọc.")

    theo_id = {
        phieu["id"]: phieu
        for phieu in danh_sach
    }

    ma = st.selectbox(
        "Chọn phiếu cần xử lý",
        list(theo_id),
        format_func=lambda x: (
            f"{theo_id[x]['subject']} · {x[:8]}"
        )
    )

    phieu = theo_id[ma]
    hien_thi_chi_tiet(phieu)

    with st.form(f"xu_ly_phieu_{ma}"):
        trang_thai = st.selectbox(
            "Cập nhật trạng thái",
            CAC_TRANG_THAI,
            index=CAC_TRANG_THAI.index(phieu["status"]),
            key=f"trang_thai_{ma}"
        )

        ghi_chu = st.text_area(
            "Phản hồi cho khách",
            value=phieu.get("staff_note") or "",
            max_chars=4000,
            key=f"ghi_chu_{ma}"
        )

        luu = st.form_submit_button("Lưu cập nhật")

    if luu:
        try:
            ket_qua = (
                db.table("support_tickets")
                .update({
                    "status": trang_thai,
                    "staff_note": ghi_chu.strip()
                })
                .eq("id", ma)
                .execute()
            )

            if not ket_qua.data:
                st.error("Không cập nhật được. Kiểm tra quyền UPDATE.")
                return

        except Exception:
            st.error("Lưu cập nhật thất bại. Hãy thử lại.")
            return

        st.session_state.ticket_thong_bao = (
            "Đã cập nhật phiếu hỗ trợ."
        )

        st.rerun()


def hien_thi_ho_tro():
    tab_khach, tab_quan_tri = st.tabs([
        "Gửi và theo dõi yêu cầu",
        "Xử lý phiếu"
    ])

    with tab_khach:
        form_gui_phieu()
        st.divider()
        phieu_cua_khach()

    with tab_quan_tri:
        quan_tri_phieu()