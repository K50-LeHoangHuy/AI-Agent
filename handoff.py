"""Chuẩn bị và gửi phiếu nội bộ sau khi khách xác nhận."""
import uuid
import streamlit as st
from accounts import lay_tai_khoan


def hien_thi_chuyen_nhan_vien(message, history, key):
    with st.expander("Nhờ nhân viên hỗ trợ"):
        actor = lay_tai_khoan()
        if actor["role"] == "guest":
            st.info("Bạn cần đăng nhập khách hàng để gửi phiếu hỗ trợ.")
            st.caption("Sau khi đăng nhập, hãy gửi lại yêu cầu để tạo phiếu trong tài khoản của bạn.")
            if st.button("Đăng nhập khách hàng", key=f"handoff_login_{key}"):
                st.session_state.trang = "Đăng nhập khách hàng"
                st.rerun()
            return
        if actor["role"] != "customer":
            st.caption("Tài khoản quản trị viên tiếp nhận phiếu tại mục Phiếu hỗ trợ.")
            return
        state_key = f"handoff_{key}"
        if state_key not in st.session_state:
            st.session_state[state_key] = {"id": str(uuid.uuid4()), "sent": False}
        draft = st.session_state[state_key]
        if draft["sent"]:
            st.success(f"Đã gửi phiếu {draft['id']}. Bạn có thể xem tiến độ tại Phiếu hỗ trợ.")
            return
        # Truyền lát cắt kết thúc ở đúng câu trả lời, không lẫn các lượt sau.
        questions = [m["content"] for m in history if m.get("role") == "user"][-3:]
        description = "Yêu cầu từ cuộc trò chuyện:\n" + "\n\n".join(questions)
        description = description[:3900]
        with st.form(f"handoff_form_{key}"):
            name = st.text_input("Họ tên", value=actor["name"], max_chars=100)
            contact = st.text_input("Email hoặc số điện thoại liên hệ", max_chars=200)
            subject = st.text_input("Tiêu đề", value=(questions[-1] if questions else "Cần tư vấn thêm")[:200], max_chars=200)
            detail = st.text_area("Nội dung gửi nhân viên", value=description, max_chars=4000)
            approved = st.checkbox("Tôi đồng ý gửi thông tin trên cho nhân viên hỗ trợ")
            submitted = st.form_submit_button("Xác nhận gửi phiếu")
        if not submitted:
            return
        if not all(x.strip() for x in (name, contact, subject, detail)) or not approved:
            st.warning("Điền đủ thông tin và xác nhận trước khi gửi.")
            return
        try:
            db = st.session_state["customer_db"]
            user = db.auth.get_user().user
            if not user or str(user.id) != str(actor["uid"]):
                raise ValueError("Phiên đã thay đổi")
            existing = db.table("support_tickets").select("id").eq("id", draft["id"]).execute().data
            if not existing:
                payload = {"id": draft["id"], "owner_id": str(user.id),
                           "conversation_id": str(uuid.UUID(st.session_state.chat_hien_tai)),
                           "customer_name": name.strip(), "contact": contact.strip(),
                           "subject": subject.strip(), "description": detail.strip(),
                           "status": "Mới", "staff_note": ""}
                inserted = db.table("support_tickets").insert(payload).execute()
                if not inserted.data:
                    raise ValueError("Chưa lưu được")
            draft["sent"] = True
            st.rerun()
        except Exception:
            st.error("Chưa xác nhận được việc gửi phiếu. Hãy thử lại; ứng dụng giữ nguyên mã phiếu để tránh gửi trùng.")
