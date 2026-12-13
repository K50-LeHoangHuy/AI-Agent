from datetime import datetime, time, timedelta, timezone

import pandas as pd
import plotly.express as px
import streamlit as st


MUI_GIO_VN = timezone(timedelta(hours=7))


def doc_du_lieu(db, bat_dau, ket_thuc):
    du_lieu = []
    vi_tri = 0
    kich_thuoc = 500

    while True:
        ket_qua = (
            db.table("chat_logs")
            .select(
                "id, conversation_id, question, answer, "
                "category, response_ms, created_at"
            )
            .gte("created_at", bat_dau)
            .lt("created_at", ket_thuc)
            .order("created_at")
            .order("id")
            .range(vi_tri, vi_tri + kich_thuoc - 1)
            .execute()
            .data
        )

        if not ket_qua:
            break

        du_lieu.extend(ket_qua)
        vi_tri += len(ket_qua)

    return du_lieu


def hien_thi_thong_ke():
    db = st.session_state.get("admin_db")

    if db is None:
        st.info("Bạn cần đăng nhập quản trị để xem thống kê.")

        if st.button("Đến trang đăng nhập"):
            st.session_state.trang = "Quản trị"
            st.rerun()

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
            "Chưa xác minh được phiên đăng nhập. "
            "Hãy kiểm tra mạng hoặc đăng nhập lại."
        )
        return

    if not hop_le:
        st.error("Tài khoản không có quyền xem thống kê.")
        return

    hom_nay = datetime.now(MUI_GIO_VN).date()

    cot1, cot2 = st.columns(2)

    with cot1:
        tu_ngay = st.date_input(
            "Từ ngày",
            value=hom_nay - timedelta(days=6),
            key="tk_tu_ngay"
        )

    with cot2:
        den_ngay = st.date_input(
            "Đến ngày",
            value=hom_nay,
            key="tk_den_ngay"
        )

    if tu_ngay > den_ngay:
        st.error("Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.")
        return

    bat_dau = datetime.combine(
        tu_ngay,
        time.min,
        tzinfo=MUI_GIO_VN
    ).astimezone(timezone.utc)

    ket_thuc = datetime.combine(
        den_ngay + timedelta(days=1),
        time.min,
        tzinfo=MUI_GIO_VN
    ).astimezone(timezone.utc)

    st.button("Làm mới dữ liệu", key="lam_moi_thong_ke")

    try:
        du_lieu = doc_du_lieu(
            db,
            bat_dau.isoformat(),
            ket_thuc.isoformat()
        )

    except Exception:
        st.error(
            "Không đọc được chat_logs. Kiểm tra kết nối "
            "và UID quản trị trong chính sách SELECT."
        )
        return

    if not du_lieu:
        st.info("Chưa có lượt chat được lưu trong khoảng ngày này.")
        return

    df = pd.DataFrame(du_lieu)

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        utc=True
    ).dt.tz_convert(MUI_GIO_VN)

    df["response_ms"] = pd.to_numeric(
        df["response_ms"],
        errors="coerce"
    )

    df["category"] = df["category"].fillna("Khác")

    cac_chu_de = sorted(df["category"].unique().tolist())

    chu_de = st.selectbox(
        "Lọc theo chủ đề",
        ["Tất cả"] + cac_chu_de
    )

    if chu_de != "Tất cả":
        df = df[df["category"] == chu_de].copy()

    if df.empty:
        st.info("Không có dữ liệu phù hợp.")
        return

    df["ngay"] = df["created_at"].dt.date
    df["thoi_gian_giay"] = df["response_ms"] / 1000

    st.caption(
        "Số liệu theo bộ lọc hiện tại, múi giờ Việt Nam. "
        "Chỉ tính các lượt hỏi–đáp đã lưu thành công."
    )

    cot1, cot2, cot3 = st.columns(3)

    with cot1:
        st.metric("Lượt hỏi", len(df))

    with cot2:
        st.metric(
            "Cuộc trò chuyện",
            df["conversation_id"].nunique()
        )

    with cot3:
        trung_binh = df["thoi_gian_giay"].mean()

        st.metric(
            "Phản hồi trung bình",
            f"{trung_binh:.2f} giây"
        )

    st.subheader("Lượt hỏi theo ngày")

    cac_ngay = pd.date_range(
        start=tu_ngay,
        end=den_ngay,
        freq="D"
    ).date

    theo_ngay = (
        df.groupby("ngay")
        .size()
        .reindex(cac_ngay, fill_value=0)
        .rename_axis("Ngày")
        .reset_index(name="Lượt hỏi")
    )

    bieu_do_ngay = px.line(
        theo_ngay,
        x="Ngày",
        y="Lượt hỏi",
        markers=True,
        color_discrete_sequence=["#10a37f"]
    )

    bieu_do_ngay.update_yaxes(
        rangemode="tozero",
        dtick=1
    )

    st.plotly_chart(
        bieu_do_ngay,
        use_container_width=True
    )

    st.subheader("Các chủ đề được hỏi")

    theo_chu_de = (
        df.groupby("category")
        .size()
        .reset_index(name="Lượt hỏi")
        .rename(columns={"category": "Chủ đề"})
        .sort_values("Lượt hỏi", ascending=False)
    )

    bieu_do_chu_de = px.bar(
        theo_chu_de,
        x="Chủ đề",
        y="Lượt hỏi",
        text="Lượt hỏi",
        color_discrete_sequence=["#10a37f"]
    )

    bieu_do_chu_de.update_yaxes(dtick=1)

    st.plotly_chart(
        bieu_do_chu_de,
        use_container_width=True
    )

    st.caption(
        "Chủ đề được phân loại bằng từ khóa; "
        "có thể chưa đúng với mọi cách diễn đạt."
    )

    st.subheader("Phân bố thời gian phản hồi")

    bieu_do_thoi_gian = px.histogram(
        df,
        x="thoi_gian_giay",
        nbins=15,
        labels={
            "thoi_gian_giay": "Thời gian xử lý (giây)"
        },
        color_discrete_sequence=["#10a37f"]
    )

    bieu_do_thoi_gian.update_yaxes(title="Lượt hỏi")

    st.plotly_chart(
        bieu_do_thoi_gian,
        use_container_width=True
    )

    st.caption(
        "Thời gian xử lý gồm tra cứu dữ liệu và gọi AI, "
        "không gồm thời gian lưu hội thoại."
    )

    with st.expander("Xem chi tiết hội thoại"):
        tu_khoa = st.text_input(
            "Tìm trong câu hỏi",
            key="tk_tim_cau_hoi"
        ).strip()

        chi_tiet = df.copy()

        if tu_khoa:
            chi_tiet = chi_tiet[
                chi_tiet["question"].str.contains(
                    tu_khoa,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        chi_tiet = chi_tiet.sort_values(
            "created_at",
            ascending=False
        )

        st.dataframe(
            chi_tiet[
                [
                    "created_at",
                    "question",
                    "answer",
                    "category",
                    "thoi_gian_giay"
                ]
            ].rename(columns={
                "created_at": "Thời điểm",
                "question": "Câu hỏi",
                "answer": "Câu trả lời",
                "category": "Chủ đề",
                "thoi_gian_giay": "Thời gian (giây)"
            }),
            hide_index=True,
            use_container_width=True
        )