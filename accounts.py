"""Đăng nhập khách/quản trị bằng Supabase Auth; vai trò admin dựa trên UID cấu hình."""
import re

import streamlit as st
from supabase import create_client


GUEST = {"role": "guest", "name": "Khách", "label": "Chưa đăng nhập", "uid": None}


def _client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


def _admin_uid():
    return str(st.secrets["ADMIN_USER_ID"]).strip()


def _sign_out(db):
    if db is not None:
        try:
            db.auth.sign_out({"scope": "local"})
        except Exception:
            pass


def dang_xuat():
    seen = set()
    for key in ("admin_db", "customer_db", "guest_db"):
        db = st.session_state.get(key)
        if db is not None and id(db) not in seen:
            seen.add(id(db))
            _sign_out(db)
    st.session_state.clear()
    st.session_state.trang = "Chat"
    st.session_state.auth_notice = "Đã đăng xuất."


def lay_tai_khoan():
    db = st.session_state.get("admin_db")
    if db is None:
        db = st.session_state.get("customer_db")
    if db is None:
        return dict(GUEST)
    try:
        user = db.auth.get_user().user
        if user is None or getattr(user, "is_anonymous", False):
            raise ValueError("Phiên không hợp lệ")
        role = "admin" if str(user.id) == _admin_uid() else "customer"
        # Không tin cờ role do người dùng tự điền trong user_metadata.
        if (role == "admin") != ("admin_db" in st.session_state):
            raise ValueError("Phiên không đúng vai trò")
        if st.session_state.get("auth_actor_uid") != str(user.id):
            # Tiếp nhận phiên đăng nhập từ bản ứng dụng cũ hoặc tài khoản mới.
            _bat_dau_phien(db, user, role)
        else:
            st.session_state.guest_db = db
        metadata = user.user_metadata or {}
        name = metadata.get("full_name") or metadata.get("display_name") or metadata.get("name")
        if not name and role == "admin":
            name = st.secrets.get("ADMIN_DISPLAY_NAME", "Lê Hoàng Huy")
        if not name:
            name = (user.email or "Khách hàng").split("@")[0]
        return {
            "role": role,
            "name": str(name),
            "label": "Quản trị viên" if role == "admin" else "Khách hàng",
            "uid": str(user.id)
        }
    except Exception:
        # Không tiếp tục hiện hội thoại của tài khoản khi không xác minh được phiên.
        st.session_state.clear()
        st.session_state.trang = "Chat"
        st.session_state.auth_notice = "Chưa xác minh được phiên. Vui lòng đăng nhập lại."
        return dict(GUEST)


def _tai_lich_su(db, uid):
    rows = (
        db.table("chat_logs")
        .select("conversation_id,question,answer,source_refs,created_at")
        .eq("owner_id", uid)
        .order("created_at", desc=True)
        .limit(200)
        .execute()
        .data
    )
    chats = {}
    for row in reversed(rows):
        key = str(row["conversation_id"])
        question = row["question"]
        if key not in chats:
            chats[key] = {
                "ten": question[:32] + ("…" if len(question) > 32 else ""),
                "tin_nhan": [],
                "last_active": row["created_at"]
            }
        chats[key]["tin_nhan"].extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": row["answer"],
             "nguon": row.get("source_refs") or [], "da_luu": True}
        ])
        chats[key]["last_active"] = row["created_at"]
    return dict(sorted(chats.items(), key=lambda item: item[1]["last_active"]))


def _bat_dau_phien(db, user, role):
    try:
        chats = _tai_lich_su(db, str(user.id))
        notice = "Đăng nhập thành công."
    except Exception:
        chats = {}
        notice = "Đăng nhập thành công; chưa tải được lịch sử cũ."
    # Xóa chat, phiếu đang soạn, bản xem trước và token của phiên trước.
    st.session_state.clear()
    st.session_state["admin_db" if role == "admin" else "customer_db"] = db
    st.session_state.auth_actor_uid = str(user.id)
    # Tương thích chat_history.py và support.py hiện dùng tên guest_db.
    # Đây là client đã đăng nhập: không tạo tài khoản ẩn danh mới.
    st.session_state.guest_db = db
    st.session_state.cac_chat = chats
    if chats:
        st.session_state.chat_hien_tai = next(reversed(chats))
    st.session_state.trang = "Chat"
    st.session_state.auth_notice = notice


def _thong_bao_loi(exc, signup=False):
    code = str(getattr(exc, "code", ""))
    if code == "email_not_confirmed":
        return "Email chưa được xác nhận. Hãy kiểm tra hộp thư rồi đăng nhập lại."
    if code in ("over_email_send_rate_limit", "over_request_rate_limit"):
        return "Dịch vụ đang giới hạn số yêu cầu. Vui lòng thử lại sau."
    if code == "signup_disabled":
        return "Dự án Supabase chưa bật đăng ký tài khoản mới."
    if signup:
        return "Chưa đăng ký được. Kiểm tra email, yêu cầu mật khẩu và kết nối mạng."
    return "Đăng nhập thất bại. Kiểm tra email, mật khẩu và kết nối mạng."


def hien_thi_dang_nhap(role="customer"):
    admin = role == "admin"
    st.caption("Dùng tài khoản quản trị đã tạo trên Supabase." if admin else "Đăng nhập để theo dõi hội thoại và phiếu hỗ trợ của bạn.")
    with st.form(f"login_{role}", clear_on_submit=True):
        email = st.text_input("Email", max_chars=200)
        password = st.text_input("Mật khẩu", type="password")
        submit = st.form_submit_button("Đăng nhập", type="primary")
    if not submit:
        return
    if not email.strip() or not password:
        st.error("Vui lòng nhập email và mật khẩu.")
        return
    db = None
    try:
        db = _client()
        response = db.auth.sign_in_with_password({"email": email.strip(), "password": password})
        user = response.user
        if user is None or getattr(user, "is_anonymous", False):
            _sign_out(db)
            st.error("Chưa xác minh được tài khoản đăng nhập.")
            return
        is_admin = str(user.id) == _admin_uid()
        if admin != is_admin:
            _sign_out(db)
            st.error("Tài khoản không có quyền quản trị." if admin else "Hãy dùng mục Đăng nhập quản trị viên cho tài khoản này.")
            return
    except Exception as exc:
        _sign_out(db)
        st.error(_thong_bao_loi(exc))
        return
    _bat_dau_phien(db, user, role)
    st.rerun()


def hien_thi_dang_ky():
    st.caption("Tạo tài khoản khách hàng. Tài khoản mới không có quyền quản trị.")
    with st.form("register_customer", clear_on_submit=True):
        name = st.text_input("Họ và tên", max_chars=100)
        email = st.text_input("Email", max_chars=200)
        password = st.text_input("Mật khẩu", type="password", help="Ít nhất 8 ký tự; cần đáp ứng thêm chính sách mật khẩu của dự án nếu có.")
        confirm = st.text_input("Nhập lại mật khẩu", type="password")
        submit = st.form_submit_button("Đăng ký", type="primary")
    if not submit:
        return
    if not name.strip() or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
        st.error("Nhập họ tên và email hợp lệ.")
        return
    if len(password) < 8:
        st.error("Mật khẩu cần có ít nhất 8 ký tự.")
        return
    if password != confirm:
        st.error("Hai mật khẩu chưa khớp.")
        return
    db = None
    try:
        db = _client()
        response = db.auth.sign_up({
            "email": email.strip(), "password": password,
            "options": {"data": {"full_name": name.strip()}}
        })
        if response.user is None:
            st.info("Hãy kiểm tra hộp thư hoặc thử đăng nhập nếu bạn đã có tài khoản.")
            return
        if response.session is not None:
            if str(response.user.id) == _admin_uid():
                _sign_out(db)
                st.error("Hãy sử dụng mục đăng nhập quản trị.")
                return
            _bat_dau_phien(db, response.user, "customer")
            st.rerun()
        st.success("Yêu cầu đăng ký đã được tiếp nhận. Kiểm tra email xác nhận, sau đó chọn Đăng nhập khách hàng.")
    except Exception as exc:
        _sign_out(db)
        st.error(_thong_bao_loi(exc, signup=True))
