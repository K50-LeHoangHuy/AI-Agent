from datetime import datetime, timezone
from urllib.parse import urlparse

import streamlit as st
from supabase import create_client


def dang_xuat():
    db = st.session_state.pop("admin_db", None)

    if db is not None:
        try:
            db.auth.sign_out()
        except Exception:
            pass


def nhap_san_pham(khoa, sp=None):
    sp = sp or {}
    du_lieu = {}

    cac_truong = [
        ("name", "Tên laptop *"),
        ("brand", "Hãng sản xuất *"),
        ("cpu", "CPU"),
        ("gpu", "GPU"),
        ("source_url", "Đường dẫn nguồn *")
    ]

    for cot, nhan in cac_truong:
        du_lieu[cot] = st.text_input(
            nhan,
            value=sp.get(cot) or "",
            key=f"{khoa}_{cot}"
        ).strip()

    cot1, cot2 = st.columns(2)

    with cot1:
        du_lieu["ram_gb"] = st.number_input(
            "RAM (GB)",
            min_value=1,
            value=sp.get("ram_gb"),
            step=1,
            key=f"{khoa}_ram"
        )

    with cot2:
        du_lieu["ssd_gb"] = st.number_input(
            "SSD (GB)",
            min_value=1,
            value=sp.get("ssd_gb"),
            step=1,
            key=f"{khoa}_ssd"
        )

    du_lieu["price"] = st.number_input(
        "Giá bán (VNĐ) — để trống nếu chưa xác minh",
        min_value=0,
        value=sp.get("price"),
        step=100000,
        key=f"{khoa}_gia"
    )

    du_lieu["description"] = st.text_area(
        "Mô tả",
        value=sp.get("description") or "",
        key=f"{khoa}_mo_ta"
    ).strip()

    return du_lieu


def hop_le(du_lieu):
    if not du_lieu["name"] or not du_lieu["brand"]:
        st.error("Vui lòng nhập tên laptop và hãng sản xuất.")
        return False

    url = urlparse(du_lieu["source_url"])

    if url.scheme not in ("https", "http") or not url.netloc:
        st.error("Nhập đường dẫn nguồn hợp lệ, bắt đầu bằng https://.")
        return False

    return True


def luu_san_pham(db, du_lieu, sp=None):
    if not hop_le(du_lieu):
        return

    # Ghi thời điểm thu thập khi thêm mới hoặc đổi nguồn.
    if sp is None or du_lieu["source_url"] != sp.get("source_url"):
        du_lieu["collected_at"] = datetime.now(
            timezone.utc
        ).isoformat()

    try:
        if sp is None:
            ket_qua = (
                db.table("products")
                .insert(du_lieu)
                .execute()
            )
        else:
            ket_qua = (
                db.table("products")
                .update(du_lieu)
                .eq("id", sp["id"])
                .execute()
            )

        if not ket_qua.data:
            st.error("Chưa lưu được. Hãy kiểm tra quyền quản trị.")
            return

    except Exception:
        st.error(
            "Lưu thất bại. Kiểm tra kết nối, dữ liệu "
            "và chính sách quyền trên Supabase."
        )
        return

    st.session_state.admin_thong_bao = "Đã lưu sản phẩm."
    st.rerun()


def trang_quan_tri():
    if "admin_db" not in st.session_state:
        st.write("Đăng nhập để quản lý danh mục laptop.")

        with st.form("form_dang_nhap", clear_on_submit=True):
            email = st.text_input("Email")
            mat_khau = st.text_input("Mật khẩu", type="password")
            gui = st.form_submit_button("Đăng nhập")

        if gui:
            if not email.strip() or not mat_khau:
                st.error("Vui lòng nhập email và mật khẩu.")
                return

            try:
                db = create_client(
                    st.secrets["SUPABASE_URL"],
                    st.secrets["SUPABASE_KEY"]
                )

                ket_qua = db.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": mat_khau
                })

                uid_admin = str(
                    st.secrets["ADMIN_USER_ID"]
                ).strip()

                if (
                    ket_qua.user is None
                    or str(ket_qua.user.id) != uid_admin
                ):
                    db.auth.sign_out()
                    st.error("Tài khoản không có quyền quản trị.")
                    return

                # Client đăng nhập chỉ lưu trong phiên của người dùng.
                st.session_state.admin_db = db

            except Exception:
                st.error(
                    "Đăng nhập thất bại. Kiểm tra email, mật khẩu, "
                    "ADMIN_USER_ID và kết nối mạng."
                )
                return

            st.rerun()

        return

    db = st.session_state.admin_db

    try:
        nguoi_dung = db.auth.get_user().user

        if (
            nguoi_dung is None
            or str(nguoi_dung.id)
            != str(st.secrets["ADMIN_USER_ID"]).strip()
        ):
            raise ValueError("Không có quyền quản trị")

    except Exception:
        dang_xuat()
        st.warning("Không xác minh được phiên đăng nhập. Hãy thử lại.")
        return

    st.caption(f"Đang đăng nhập: {nguoi_dung.email}")

    if st.button("Đăng xuất", key="admin_dang_xuat"):
        dang_xuat()
        st.rerun()

    if "admin_thong_bao" in st.session_state:
        st.success(st.session_state.pop("admin_thong_bao"))

    try:
        san_pham = (
            db.table("products")
            .select("*")
            .order("name")
            .execute()
            .data
        )

    except Exception:
        st.error("Không tải được danh sách laptop.")
        return

    tab_them, tab_sua, tab_xoa = st.tabs([
        "Thêm laptop",
        "Sửa laptop",
        "Xóa laptop"
    ])

    with tab_them:
        with st.form("form_them_laptop", clear_on_submit=True):
            du_lieu = nhap_san_pham("them")
            gui = st.form_submit_button("Thêm sản phẩm")

        if gui:
            luu_san_pham(db, du_lieu)

    if not san_pham:
        with tab_sua:
            st.info("Chưa có sản phẩm để sửa.")

        with tab_xoa:
            st.info("Chưa có sản phẩm để xóa.")

        return

    theo_id = {sp["id"]: sp for sp in san_pham}
    cac_id = list(theo_id)

    def nhan_san_pham(ma):
        return f"{theo_id[ma]['name']} · {ma[:8]}"

    with tab_sua:
        ma_sua = st.selectbox(
            "Chọn laptop cần sửa",
            cac_id,
            format_func=nhan_san_pham,
            key="chon_laptop_sua"
        )

        sp = theo_id[ma_sua]

        with st.form(f"form_sua_{ma_sua}"):
            du_lieu = nhap_san_pham(f"sua_{ma_sua}", sp)
            gui = st.form_submit_button("Lưu thay đổi")

        if gui:
            luu_san_pham(db, du_lieu, sp)

    with tab_xoa:
        ma_xoa = st.selectbox(
            "Chọn laptop cần xóa",
            cac_id,
            format_func=nhan_san_pham,
            key="chon_laptop_xoa"
        )

        with st.form(f"form_xoa_{ma_xoa}"):
            st.warning(
                f"Sản phẩm sẽ bị xóa: {theo_id[ma_xoa]['name']}"
            )

            xac_nhan = st.checkbox(
                "Tôi xác nhận xóa sản phẩm này",
                key=f"xac_nhan_{ma_xoa}"
            )

            gui = st.form_submit_button("Xóa sản phẩm")

        if gui:
            if not xac_nhan:
                st.error("Bạn cần đánh dấu xác nhận trước khi xóa.")

            else:
                try:
                    ket_qua = (
                        db.table("products")
                        .delete()
                        .eq("id", ma_xoa)
                        .execute()
                    )

                    if ket_qua.data:
                        st.session_state.admin_thong_bao = (
                            "Đã xóa sản phẩm."
                        )
                        st.rerun()

                    else:
                        st.error("Không xóa được. Kiểm tra quyền quản trị.")

                except Exception:
                    st.error("Xóa thất bại. Hãy kiểm tra kết nối và quyền.")