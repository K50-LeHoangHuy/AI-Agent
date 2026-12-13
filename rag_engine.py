"""Embeddings Cloudflare + chỉ mục FAISS; chỉ tài liệu công khai được đưa vào đây."""
import hashlib
import io
import json
import unicodedata
import zipfile
from datetime import datetime, timezone

import faiss
import numpy as np
import requests
import streamlit as st
from supabase import create_client

EMBED_MODEL = "@cf/baai/bge-m3"
CHUNK_SIZE = 1200
OVERLAP = 180


class LoiRAG(Exception):
    pass


def bam(value):
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def client_cong_khai():
    return create_client(str(st.secrets["SUPABASE_URL"]).strip(),
                         str(st.secrets["SUPABASE_KEY"]).strip())


def client_quan_tri():
    db = st.session_state.get("admin_db")
    if db is None:
        raise LoiRAG("Bạn cần đăng nhập quản trị viên.")
    user = db.auth.get_user().user
    if not user or str(user.id) != str(st.secrets["ADMIN_USER_ID"]).strip():
        raise LoiRAG("Tài khoản không có quyền cập nhật chỉ mục.")
    return db


def doc_het(db, table):
    rows, start = [], 0
    while True:
        page = db.table(table).select("*").order("id").range(start, start + 199).execute().data or []
        rows.extend(page)
        if len(page) < 200:
            return rows
        start += 200


@st.cache_data(ttl=30, show_spinner=False)
def doc_chi_muc():
    try:
        return doc_het(client_cong_khai(), "rag_documents")
    except Exception:
        raise LoiRAG("Chưa đọc được chỉ mục RAG. Kiểm tra SQL, quyền truy cập và kết nối Supabase.") from None


def xoa_cache():
    doc_chi_muc.clear()
    tao_faiss.clear()


@st.cache_data(ttl=3600, max_entries=256, show_spinner=False)
def nhung(texts):
    """Cache chỉ dùng văn bản công khai; không gửi lịch sử chat vào cache chung."""
    if not texts:
        return []
    try:
        account = str(st.secrets["CF_ACCOUNT_ID"]).strip()
        token = str(st.secrets["CF_API_TOKEN"]).strip()
        response = requests.post(
            f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{EMBED_MODEL}",
            headers={"Authorization": f"Bearer {token}"},
            json={"text": list(texts)}, timeout=(10, 90))
        body = response.json()
    except requests.RequestException:
        raise LoiRAG("Chưa kết nối được dịch vụ embeddings. Hãy thử lại.") from None
    except Exception:
        raise LoiRAG("Chưa đọc được cấu hình hoặc phản hồi embeddings.") from None
    if not response.ok or not isinstance(body, dict) or not body.get("success"):
        raise LoiRAG(f"Embeddings chưa xử lý được yêu cầu (HTTP {response.status_code}). Kiểm tra token và hạn mức Cloudflare.")
    result = body.get("result") or {}
    vectors = result.get("data") if isinstance(result, dict) else None
    try:
        array = np.asarray(vectors, dtype="float32")
        if (array.ndim != 2 or array.shape[0] != len(texts) or array.shape[1] < 2
                or not np.isfinite(array).all() or (np.linalg.norm(array, axis=1) == 0).any()):
            raise ValueError()
    except (ValueError, TypeError):
        raise LoiRAG("Dịch vụ embeddings trả về vector không hợp lệ.") from None
    return array.tolist()


def chia_doan(text, page=None):
    text = " ".join(unicodedata.normalize("NFC", text or "").split())
    result = []
    for start in range(0, len(text), CHUNK_SIZE - OVERLAP):
        chunk = text[start:start + CHUNK_SIZE]
        if chunk:
            result.append({"text": chunk, "page": page})
        if start + CHUNK_SIZE >= len(text):
            break
    return result


def doc_file(name, data):
    if len(data) > 10 * 1024 * 1024:
        raise LoiRAG("Giới hạn mỗi file là 10 MB.")
    ext = name.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise LoiRAG("Hãy dùng PDF không có mật khẩu.")
        if len(reader.pages) > 200:
            raise LoiRAG("Mỗi PDF tối đa 200 trang.")
        chunks = []
        for number, page in enumerate(reader.pages, 1):
            chunks.extend(chia_doan(page.extract_text() or "", number))
    elif ext == "docx":
        from docx import Document
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if sum(x.file_size for x in archive.infolist()) > 30 * 1024 * 1024:
                raise LoiRAG("DOCX sau giải nén quá lớn.")
        doc = Document(io.BytesIO(data))
        texts = [p.text for p in doc.paragraphs]
        texts += [" | ".join(c.text for c in row.cells) for t in doc.tables for row in t.rows]
        chunks = chia_doan("\n".join(texts))
    elif ext == "txt":
        chunks = chia_doan(data.decode("utf-8-sig"))
    else:
        raise LoiRAG("Chỉ hỗ trợ PDF có chữ, DOCX và TXT UTF-8. File DOC cũ cần đổi sang DOCX.")
    if not chunks:
        raise LoiRAG("Không tìm thấy chữ trong file. PDF ảnh quét cần được OCR trước.")
    if len(chunks) > 150:
        raise LoiRAG("Tài liệu quá dài (tối đa 150 đoạn). Hãy chia thành các file nhỏ hơn.")
    return chunks


def noi_dung_sp(sp):
    # Bao gồm giá và metadata trong hash để không sử dụng chỉ mục đã cũ.
    fields = ("id", "name", "brand", "cpu", "ram_gb", "ssd_gb", "gpu", "price",
              "description", "source_url", "source_name", "collected_at", "is_store_inventory")
    return json.dumps({k: sp.get(k) for k in fields}, ensure_ascii=False, sort_keys=True, default=str)


def tai_lieu_sp(sp):
    content = noi_dung_sp(sp)
    return {"id": "product:" + str(sp["id"]), "kind": "product", "title": sp["name"],
            "fingerprint": bam(content), "source_url": sp.get("source_url"),
            "simulated": False, "chunks": [{"text": content, "page": None}]}


def tai_lieu_kt(row):
    content = f"{row.get('title', '')}\n{row.get('category', '')}\n{row.get('content', '')}"
    return {"id": "knowledge:" + str(row["id"]), "kind": "knowledge", "title": row["title"],
            "fingerprint": bam([content, row.get("source_url"), row.get("source_type")]),
            "source_url": row.get("source_url"), "simulated": row.get("source_type") == "mo_phong",
            "chunks": chia_doan(content)}


def luu_tai_lieu(db, doc):
    chunks = doc["chunks"]
    embedded = []
    for start in range(0, len(chunks), 10):
        batch = chunks[start:start + 10]
        vectors = nhung(tuple(x["text"] for x in batch))
        embedded.extend([{**chunk, "vector": vector} for chunk, vector in zip(batch, vectors)])
    # Một upsert nguyên tử: không công bố nửa tài liệu nếu batch embeddings bị lỗi.
    payload = {**doc, "chunks": embedded, "model": EMBED_MODEL,
               "updated_at": datetime.now(timezone.utc).isoformat()}
    result = db.table("rag_documents").upsert(payload, on_conflict="id").execute()
    if not result.data:
        raise LoiRAG("Chưa lưu được tài liệu. Kiểm tra quyền quản trị và RLS.")
    xoa_cache()


def dong_bo(progress=None):
    from db import lay_laptop
    db = client_quan_tri()
    docs = [tai_lieu_sp(sp) for sp in lay_laptop()]
    docs += [tai_lieu_kt(row) for row in doc_het(db, "knowledge")]
    old = {row["id"]: row for row in doc_het(db, "rag_documents")}
    changed = 0
    for i, doc in enumerate(docs):
        previous = old.get(doc["id"], {})
        if previous.get("fingerprint") != doc["fingerprint"] or previous.get("model") != EMBED_MODEL:
            luu_tai_lieu(db, doc)
            changed += 1
        if progress:
            progress((i + 1) / max(1, len(docs)))
    ids = {doc["id"] for doc in docs}
    for key, row in old.items():
        if row["kind"] in ("product", "knowledge") and key not in ids:
            db.table("rag_documents").delete().eq("id", key).execute()
    xoa_cache()
    return len(docs), changed


@st.cache_resource(max_entries=24, show_spinner=False)
def tao_faiss(vectors):
    array = np.asarray(vectors, dtype="float32")
    if array.ndim != 2 or not np.isfinite(array).all() or (np.linalg.norm(array, axis=1) == 0).any():
        raise LoiRAG("Chỉ mục có vector không hợp lệ. Hãy đồng bộ lại.")
    faiss.normalize_L2(array)
    index = faiss.IndexFlatIP(array.shape[1])
    index.add(array)
    return index


def tim_doan(query, docs, limit=4):
    chunks = [{**chunk, "doc": doc} for doc in docs if doc.get("model") == EMBED_MODEL
              for chunk in doc["chunks"]]
    if not chunks:
        return []
    index = tao_faiss(tuple(tuple(x["vector"]) for x in chunks))
    # Không cache câu hỏi khách vào cache dùng chung.
    vectors = nhung.__wrapped__((query,))
    vector = np.asarray(vectors, dtype="float32")
    if vector.shape[1] != index.d:
        raise LoiRAG("Kích thước embeddings đã thay đổi. Hãy xây dựng lại chỉ mục.")
    faiss.normalize_L2(vector)
    scores, positions = index.search(vector, min(limit, len(chunks)))
    threshold = float(st.secrets.get("RAG_MIN_SCORE", 0.42))
    return [{**chunks[int(i)], "score": float(score)} for score, i in zip(scores[0], positions[0])
            if i >= 0 and score >= threshold]


def tim_san_pham(query, candidates):
    fingerprints = {"product:" + str(sp["id"]): tai_lieu_sp(sp)["fingerprint"] for sp in candidates}
    docs = [row for row in doc_chi_muc() if row["kind"] == "product"
            and fingerprints.get(row["id"]) == row["fingerprint"]]
    if candidates and not docs:
        raise LoiRAG("Danh mục chưa có chỉ mục cập nhật. Quản trị viên cần bấm Đồng bộ embeddings trong Quản trị.")
    matches = tim_doan(query, docs, 8)
    by_id = {"product:" + str(sp["id"]): sp for sp in candidates}
    return [by_id[hit["doc"]["id"]] for hit in matches]


def tim_kien_thuc(query, history, start):
    # Loại knowledge cũ ngay khi bản nguồn thay đổi hoặc bị xóa.
    current = {"knowledge:" + str(r["id"]): tai_lieu_kt(r)["fingerprint"]
               for r in doc_het(client_cong_khai(), "knowledge")}
    docs = [row for row in doc_chi_muc() if row["kind"] == "upload" or
            (row["kind"] == "knowledge" and current.get(row["id"]) == row["fingerprint"])]
    previous = [m["content"] for m in history if m.get("role") == "user"][-1:]
    hits = tim_doan("\n".join(previous + [query]), docs, 4)
    facts, sources = [], []
    for number, hit in enumerate(hits, start):
        doc = hit["doc"]
        page = f" · trang {hit['page']}" if hit.get("page") else ""
        title = doc["title"] + page
        facts.append({"so_nguon": number, "tieu_de": title, "noi_dung": hit["text"],
                      "loai": "Mô phỏng" if doc["simulated"] else "Thực tế", "nguon": doc.get("source_url")})
        sources.append({"so": number, "ten": title, "url": doc.get("source_url"),
                        "mo_phong": doc["simulated"]})
    return facts, sources


def hien_thi_quan_tri_rag():
    st.subheader("Tài liệu và chỉ mục AI")
    st.caption("Chỉ tải tài liệu công khai dành cho khách hàng. Nội dung đã lưu sẽ được dùng để trả lời khách.")
    try:
        db = client_quan_tri()
        docs = doc_het(db, "rag_documents")
        st.write(f"{len(docs)} tài liệu · {sum(len(d['chunks']) for d in docs)} đoạn đã lập chỉ mục")
        if st.button("Đồng bộ embeddings sản phẩm và kiến thức"):
            bar = st.progress(0.0)
            total, changed = dong_bo(bar.progress)
            st.success(f"Đã đồng bộ {total} tài liệu; cập nhật {changed} tài liệu thay đổi.")
        st.caption("Bấm đồng bộ sau mỗi lần thu thập hoặc sửa/xóa sản phẩm, kiến thức. File tải lên được lập chỉ mục ngay.")
        with st.form("rag_upload"):
            file = st.file_uploader("Tài liệu công khai", type=["pdf", "docx", "txt"])
            title = st.text_input("Tên tài liệu", max_chars=160)
            simulated = st.checkbox("Đây là tài liệu mô phỏng", value=True)
            url = st.text_input("URL nguồn (nếu có)")
            approved = st.checkbox("Tôi đã kiểm tra nội dung và cho phép dùng để trả lời khách hàng")
            submitted = st.form_submit_button("Đọc file và tạo embeddings")
        if submitted:
            if not file or not title.strip() or not approved:
                st.warning("Chọn file, nhập tên và xác nhận nội dung trước khi tải lên.")
            elif url.strip() and not url.strip().startswith(("https://", "http://")):
                st.warning("URL nguồn cần bắt đầu bằng https:// hoặc http://.")
            else:
                data = file.getvalue()
                chunks = doc_file(file.name, data)
                doc = {"id": "upload:" + bam(title.strip()), "kind": "upload", "title": title.strip(),
                       "fingerprint": bam([bam(data.hex()), simulated, url.strip()]),
                       "source_url": url.strip() or None, "simulated": simulated, "chunks": chunks}
                with st.spinner("Đang đọc tài liệu và tạo embeddings..."):
                    luu_tai_lieu(db, doc)
                st.success(f"Đã lập chỉ mục {len(chunks)} đoạn. Tải lại cùng tên tài liệu sẽ thay thế bản cũ.")
        uploaded = [d for d in docs if d["kind"] == "upload"]
        if uploaded:
            chosen = st.selectbox("Tài liệu đã tải lên", uploaded, format_func=lambda d: d["title"])
            with st.expander("Xem văn bản đã trích xuất"):
                st.text("\n\n".join(c["text"] for c in chosen["chunks"])[:12000])
            confirm = st.checkbox("Xác nhận xóa tài liệu đang chọn")
            if st.button("Xóa tài liệu", disabled=not confirm):
                db.table("rag_documents").delete().eq("id", chosen["id"]).execute()
                xoa_cache()
                st.rerun()
    except Exception as exc:
        st.error(str(exc) if isinstance(exc, LoiRAG) else "Chưa cập nhật được chỉ mục. Kiểm tra SQL/RLS, định dạng file và kết nối.")
