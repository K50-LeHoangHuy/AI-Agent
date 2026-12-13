import re

import streamlit as st
from supabase import create_client

from knowledge import chuan_hoa


class LoiLuuChat(Exception):
    pass


def phan_loai(cau_hoi):
    chuoi = chuan_hoa(cau_hoi)
    chuoi = re.sub(r"[^a-z0-9]+", " ", chuoi)
    chuoi = f" {chuoi.strip()} "

    cac_nhom = [
        (
            "Bảo hành và hỗ trợ",
            ["bao hanh", "doi tra", "sua chua", "bi loi"]
        ),
        (
            "Giá và ngân sách",
            ["gia", "bao nhieu tien", "ngan sach", "trieu"]
        ),
        (
            "Cấu hình",
            ["cau hinh", "ram", "ssd", "cpu", "gpu"]
        ),
        (
            "Tư vấn sản phẩm",
            ["tu van", "lap trinh", "hoc tap", "choi game"]
        )
    ]

    for nhom, tu_khoa in cac_nhom:
        if any(f" {tu} " in chuoi for tu in tu_khoa):
            return nhom

    return "Khác"


def lay_phien_khach():
    if "guest_db" not in st.session_state:
        db = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_KEY"]
        )

        ket_qua = db.auth.sign_in_anonymously({
            "options": {}
        })

        if ket_qua.user is None:
            raise LoiLuuChat("Chưa tạo được phiên khách.")

        st.session_state.guest_db = db

    return st.session_state.guest_db


def luu_luot_chat(du_lieu):
    try:
        db = lay_phien_khach()

        # Kiểm tra ID để thử lưu lại không tạo bản ghi trùng.
        da_co = (
            db.table("chat_logs")
            .select("id")
            .eq("id", du_lieu["id"])
            .limit(1)
            .execute()
            .data
        )

        if da_co:
            return

        ket_qua = (
            db.table("chat_logs")
            .insert(du_lieu)
            .execute()
        )

        if not ket_qua.data:
            raise LoiLuuChat(
                "Database chưa xác nhận lưu hội thoại."
            )

    except LoiLuuChat:
        raise

    except Exception as e:
        ma_loi = getattr(e, "code", None)

        chi_tiet = (
            f" Mã lỗi: {ma_loi}."
            if ma_loi else ""
        )

        raise LoiLuuChat(
            "Chưa lưu được hội thoại. Kiểm tra Anonymous "
            "Sign-Ins, bảng chat_logs và quyền truy cập."
            + chi_tiet
        ) from None