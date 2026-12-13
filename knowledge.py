import unicodedata

import streamlit as st
from supabase import create_client

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def lay_kien_thuc():
    db = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

    return (
        db.table("knowledge")
        .select("*")
        .order("title")
        .execute()
        .data
    )


def chuan_hoa(chuoi):
    chuoi = str(chuoi).lower().replace("đ", "d")
    chuoi = unicodedata.normalize("NFD", chuoi)

    return "".join(
        ky_tu
        for ky_tu in chuoi
        if unicodedata.category(ky_tu) != "Mn"
    )


def tim_kien_thuc(cau_hoi, lich_su, so_bat_dau):
    tai_lieu = lay_kien_thuc()

    if not tai_lieu:
        return [], []

    van_ban = [
        chuan_hoa(
            f"{tl['title']} {tl['category']} {tl['content']}"
        )
        for tl in tai_lieu
    ]

    cau_truoc = [
        tin["content"]
        for tin in lich_su
        if tin["role"] == "user"
    ][-1:]

    truy_van = chuan_hoa(
        " ".join(cau_truoc + [cau_hoi])
    )

    vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5)
    )

    ma_tran = vectorizer.fit_transform(van_ban)
    vector_cau_hoi = vectorizer.transform([truy_van])

    diem = cosine_similarity(
        vector_cau_hoi,
        ma_tran
    )[0]

    ket_qua = []
    nguon = []

    for vi_tri in diem.argsort()[::-1][:3]:
        i = int(vi_tri)

        if diem[i] < 0.08:
            continue

        tl = tai_lieu[i]
        so = so_bat_dau + len(ket_qua)
        mo_phong = tl["source_type"] == "mo_phong"

        ket_qua.append({
            "so_nguon": so,
            "tieu_de": tl["title"],
            "chu_de": tl["category"],
            "noi_dung": tl["content"],
            "loai": "Mô phỏng" if mo_phong else "Thực tế",
            "nguon": tl.get("source_url")
        })

        nguon.append({
            "so": so,
            "ten": tl["title"],
            "url": tl.get("source_url"),
            "mo_phong": mo_phong
        })

    return ket_qua, nguon


def hien_thi_kho():
    try:
        tai_lieu = lay_kien_thuc()

    except Exception:
        st.error(
            "Không đọc được kho kiến thức. "
            "Hãy kiểm tra bảng knowledge và quyền SELECT."
        )
        return

    tu_khoa = st.text_input(
        "Tìm tài liệu",
        placeholder="Bảo hành, hỗ trợ..."
    ).strip()

    if tu_khoa:
        tu_khoa = chuan_hoa(tu_khoa)

        tai_lieu = [
            tl for tl in tai_lieu
            if tu_khoa in chuan_hoa(
                f"{tl['title']} {tl['category']} {tl['content']}"
            )
        ]

    st.caption(f"Có {len(tai_lieu)} tài liệu")

    if not tai_lieu:
        st.info("Không có tài liệu phù hợp.")
        return

    for tl in tai_lieu:
        with st.expander(tl["title"], expanded=True):
            st.caption(f"Chủ đề: {tl['category']}")

            if tl["source_type"] == "mo_phong":
                st.warning("Tài liệu mô phỏng phục vụ đồ án.")
            else:
                st.caption("Loại dữ liệu: Thực tế")

            st.markdown(tl["content"])

            if tl.get("source_url"):
                st.link_button("Xem nguồn", tl["source_url"])