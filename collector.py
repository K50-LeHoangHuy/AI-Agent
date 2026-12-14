"""Thu thập trang laptop công khai của HACOM, xem trước rồi lưu bằng quyền admin."""
import hashlib
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
import streamlit as st
from bs4 import BeautifulSoup


ROOT = "https://hacom.vn"
AGENT = "LaptopAIStudentProject/1.0"
MAX_BYTES = 3_000_000
BRANDS = ["Asus", "Lenovo", "Dell", "HP", "Acer", "MSI", "Apple",
          "Gigabyte", "LG", "Huawei", "Samsung", "Microsoft", "Thunderobot"]


class CollectionError(Exception):
    pass


class CollectionBlocked(CollectionError):
    pass


def norm(value):
    value = unicodedata.normalize("NFD", str(value).lower().replace("đ", "d"))
    value = "".join(c for c in value if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", value).strip()


def canonical(url):
    p = urlsplit(urljoin(ROOT, url))
    if p.scheme != "https" or p.netloc != "hacom.vn":
        raise CollectionError("Chỉ hỗ trợ trang HTTPS thuộc hacom.vn.")
    return urlunsplit((p.scheme, p.netloc, p.path, "", ""))


def fetch(session, url, robots=None):
    p = urlsplit(url)
    if p.scheme != "https" or p.netloc != "hacom.vn":
        raise CollectionError("Đường dẫn ngoài nguồn được hỗ trợ.")
    if robots is not None and not robots.can_fetch(AGENT, url):
        raise CollectionError("robots.txt không cho phép thu thập đường dẫn này.")
    try:
        with session.get(url, timeout=(8, 20), allow_redirects=False,
                         stream=True) as response:
            if response.status_code in (401, 403, 429):
                raise CollectionBlocked(
                    f"Nguồn trả HTTP {response.status_code}. Đã dừng, không vượt chặn."
                )
            if 300 <= response.status_code < 400:
                raise CollectionError("Trang chuyển hướng; chưa tự động theo chuyển hướng.")
            if response.status_code != 200:
                raise CollectionError(f"Nguồn trả HTTP {response.status_code}.")
            content = bytearray()
            for chunk in response.iter_content(65536):
                content.extend(chunk)
                if len(content) > MAX_BYTES:
                    raise CollectionError("Trang vượt giới hạn dung lượng 3 MB.")
            return content.decode("utf-8", errors="replace")
    except requests.RequestException:
        raise CollectionError("Không kết nối được nguồn hoặc đã hết thời gian chờ.") from None


def walk_json(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_json(child)


def schema_products(soup):
    products = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            data = json.loads(script.string or script.get_text())
        except (ValueError, TypeError):
            continue
        for node in walk_json(data):
            kind = node.get("@type", [])
            kind = [kind] if isinstance(kind, str) else kind
            if isinstance(kind, list) and "Product" in kind:
                products.append(node)
    return products


def parse_vnd(value):
    """Chỉ nhận số tiền VND nguyên; không đoán chuỗi giá/giá khoảng."""
    text = str(value).strip()
    try:
        amount = Decimal(text)
    except InvalidOperation:
        if not re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", text):
            return None
        amount = Decimal(re.sub(r"[.,]", "", text))
    if not amount.is_finite() or amount != amount.to_integral_value():
        return None
    amount = int(amount)
    return amount if 1_000_000 <= amount <= 1_000_000_000 else None


def find_price(product):
    offers = product.get("offers", [])
    offers = [offers] if isinstance(offers, dict) else offers
    if not isinstance(offers, list):
        return None
    prices = set()
    for offer in offers:
        if not isinstance(offer, dict):
            continue
        # Không dùng lowPrice, giá trả góp hay giá nhiều biến thể.
        if str(offer.get("priceCurrency", "")).upper() != "VND":
            continue
        price = parse_vnd(offer.get("price", ""))
        if price is not None:
            prices.add(price)
    return prices.pop() if len(prices) == 1 else None


def cpu_from_text(text, apple=False):
    # Chỉ nhận mẫu CPU, không trả nguyên ô có thể chứa GPU.
    patterns = [
        r"\b(?:Intel\s+)?(?:Core\s+)?Ultra\s*[3579]\s*[- ]?\s*\d{3,5}[A-Za-z]{0,4}\b",
        r"\b(?:Intel\s+)?Core\s+[3579]\s*[- ]?\s*\d{3,5}[A-Za-z]{0,4}\b",
        r"\b(?:Intel\s+)?(?:Core\s+)?i[3579]\s*[- ]?\s*(?:\d{4,5}[A-Za-z]{0,4}|N\d{3})\b",
        r"\b(?:AMD\s+)?Ryzen(?:\s+AI)?\s+[3579]\s*[- ]?\s*\d{2,5}[A-Za-z]{0,4}\b",
        r"\bR[3579]\s+\d{2,5}[A-Za-z]{0,4}\b",
        r"\bU[3579]\s+\d{3,5}[A-Za-z]{0,4}\b",
        r"\b(?:Intel\s+)?N\d{3}\b",
        r"\bSnapdragon\s+X\s+(?:Elite|Plus)(?:\s+X[\w-]+)?\b"
    ]
    if apple:
        patterns.insert(0, r"\b(?:Apple\s+)?M\d(?:\s+(?:Pro|Max|Ultra))?\b")
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(0).strip()
    return ""


def ram_from_text(text, explicit=False):
    multiplied = re.search(r"(?<!\w)(\d{1,2})\s*[x*×]\s*(\d{1,3})\s*GB\b", text, re.I)
    if multiplied:
        total = int(multiplied.group(1)) * int(multiplied.group(2))
        return total if 1 <= total <= 1024 else None
    match = re.search(r"(?<!\w)(\d{1,3})\s*GB\b", text, re.I)
    if match and (explicit or re.search(r"\bRAM\b", text, re.I)):
        return int(match.group(1)) or None
    return None


def gpu_from_text(text):
    # Ví dụ 'Intel Graphics' là GPU, tuyệt đối không đưa sang CPU.
    patterns = [
        r"\b(?:NVIDIA\s+)?(?:GeForce\s+)?(?:RTX|GTX|MX)\s*\d{3,4}(?:\s*Ti)?(?:\s*\d+\s*G(?:B)?)?",
        r"\bIntel\s+(?:Iris\s+Xe|UHD|HD|Arc|Graphics)\b[^/|;\n]{0,80}",
        r"\bAMD\s+Radeon\b[^/|;\n]{0,100}",
        r"\b(?:Apple\s+)?M\d[^/|;\n]{0,40}\bGPU\b[^/|;\n]{0,30}"
    ]
    cleaned = re.sub(r"[®™]", "", text)
    for pattern in patterns:
        match = re.search(pattern, cleaned, re.I)
        if match:
            return match.group(0).strip()
    return ""


def parse_product(html, url):
    soup = BeautifulSoup(html, "html.parser")
    heading = soup.find("h1")
    title = heading.get_text(" ", strip=True) if heading else ""
    products = schema_products(soup)
    product = max(products, key=lambda p: SequenceMatcher(
        None, norm(title), norm(p.get("name", ""))).ratio()) if products else {}
    name = " ".join(str(product.get("name") or title).split())
    if not re.search(r"\b(laptop|macbook)\b", name, re.I):
        raise CollectionError("Không xác nhận được đây là trang laptop.")

    brand = product.get("brand")
    if isinstance(brand, dict):
        brand = brand.get("name")
    if not isinstance(brand, str) or not brand.strip():
        brand = next((b for b in BRANDS if re.search(
            rf"\b{re.escape(b)}\b", name, re.I)), None)
    if not brand:
        raise CollectionError("Không xác định được hãng; đã bỏ qua để tránh đoán.")

    specs = {}
    for row in soup.select("tr"):
        cells = row.find_all(["td", "th"], recursive=False)
        if len(cells) >= 2:
            label = norm(cells[0].get_text(" ", strip=True)).rstrip(":")
            specs.setdefault(label, cells[1].get_text(" ", strip=True))
    props = product.get("additionalProperty", []) or []
    props = [props] if isinstance(props, dict) else props
    for prop in props:
        if isinstance(prop, dict) and prop.get("name") and prop.get("value"):
            specs.setdefault(norm(prop["name"]).rstrip(":"), str(prop["value"]))

    def field(aliases):
        for alias in aliases:
            if specs.get(alias):
                return specs[alias]
        return ""

    # Ưu tiên phần cấu hình trong tên sản phẩm, tránh nhầm mã máy thành CPU.
    config_parts = [p for p in re.findall(r"\(([^()]*)\)", name)
                    if re.search(r"RAM|SSD|\d+\s*GB", p, re.I)]
    config = " / ".join(config_parts) if config_parts else name
    raw_cpu = field(["cpu", "bo vi xu ly", "bo xu ly", "chip xu ly"])
    cpu = cpu_from_text(config, norm(brand) == "apple")
    if not cpu:
        cpu = cpu_from_text(raw_cpu, norm(brand) == "apple")

    ram = None
    for part in re.split(r"[/|]", config):
        part = part.strip()
        if re.search(r"\bRAM\b", part, re.I):
            ram = ram_from_text(part, explicit=True)
        elif re.fullmatch(r"(?:\d{1,2}\s*[x*×]\s*)?\d{1,3}\s*GB(?:\s*(?:LP)?DDR[\w -]*)?", part, re.I):
            ram = ram_from_text(part, explicit=True)
        if ram:
            break
    if ram is None:
        ram = ram_from_text(field(["ram", "bo nho ram", "dung luong ram"]), explicit=True)

    storage = field(["o cung", "o luu tru", "luu tru", "ssd", "dung luong o cung"])
    storage_pattern = r"(\d+(?:[.,]\d+)?)\s*(GB|TB)(?:(?![+|/]).){0,45}?\bSSD\b"
    storage_matches = re.findall(storage_pattern, storage, re.I) if storage else []
    if not storage_matches:
        storage_matches = re.findall(storage_pattern, name, re.I)
    if not storage_matches and specs.get("ssd"):
        storage_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*(GB|TB)", specs["ssd"], re.I)
    ssd = None
    if len(storage_matches) == 1:
        capacity = float(storage_matches[0][0].replace(",", "."))
        ssd = int(capacity * (1024 if storage_matches[0][1].upper() == "TB" else 1))

    gpu = gpu_from_text(config)
    if not gpu:
        gpu = gpu_from_text(field(["vga", "gpu", "card do hoa", "do hoa", "chip do hoa"]))
    if not gpu:
        # Một số bảng nguồn bị lệch nhãn CPU/GPU: chỉ chuyển giá trị
        # khi nhận diện rõ đây là tên GPU, không đoán GPU từ loại CPU.
        gpu = gpu_from_text(raw_cpu)
    if not gpu and norm(brand) == "apple":
        match = re.search(r"\b(\d+)\s*(?:core|lõi)\s*GPU\b", config, re.I)
        if match:
            gpu = f"GPU {match.group(1)} lõi (theo tên sản phẩm)"

    url = canonical(url)
    notes = "Thông số tham khảo thu thập từ trang sản phẩm HACOM."
    if storage:
        notes += " Ổ lưu trữ được công bố: " + storage[:350]
    return {
        "name": name, "brand": brand.strip(), "cpu": cpu[:500] or None,
        "ram_gb": ram if ram and ram > 0 else None,
        "ssd_gb": ssd if ssd and ssd > 0 else None,
        "gpu": gpu[:500] or None, "price": find_price(product),
        "description": notes, "source_url": url,
        "source_name": "HACOM", "data_origin": "website",
        "source_key": "hacom:" + hashlib.sha256(url.encode()).hexdigest(),
        "is_store_inventory": False,
        "collected_at": datetime.now(timezone.utc).isoformat()
    }


def product_links(html):
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.select("a[href]"):
        image = a.find("img")
        label = a.get("title") or a.get_text(" ", strip=True) or (image.get("alt", "") if image else "")
        if not re.search(r"\b(laptop|macbook)\b", label, re.I):
            continue
        if not re.search(r"\d+\s*GB|Core|Ryzen|Ultra|\bM[1-5]\b", label, re.I):
            continue
        try:
            url = canonical(a["href"])
        except CollectionError:
            continue
        if url not in links and urlsplit(url).path.startswith(("/laptop-", "/macbook-")):
            links.append(url)
    return links


def collect(limit, callback):
    records, errors, seen = [], [], set()
    with requests.Session() as session:
        session.headers.update({"User-Agent": AGENT})
        robots = RobotFileParser()
        robots.parse(fetch(session, ROOT + "/robots.txt").splitlines())
        delay = max(1.0, float(robots.crawl_delay(AGENT) or 0))
        for page in range(1, 5):
            time.sleep(delay)
            url = ROOT + "/laptop" + (f"?page={page}" if page > 1 else "")
            callback(len(records), limit, f"Đang đọc danh mục trang {page}...")
            try:
                links = product_links(fetch(session, url, robots))
            except CollectionBlocked:
                raise
            except CollectionError as exc:
                errors.append({"url": url, "loi": str(exc)})
                continue
            fresh = [link for link in links if link not in seen]
            if not fresh:
                break
            for link in fresh:
                seen.add(link)
                time.sleep(delay)
                callback(len(records), limit, f"Đã lấy {len(records)}/{limit} sản phẩm. Đang đọc trang tiếp theo...")
                try:
                    records.append(parse_product(fetch(session, link, robots), link))
                except CollectionBlocked as exc:
                    errors.append({"url": link, "loi": str(exc)})
                    return records, errors
                except Exception as exc:
                    message = str(exc) if isinstance(exc, CollectionError) else "Cấu trúc trang chưa được hỗ trợ."
                    errors.append({"url": link, "loi": message})
                if len(records) >= limit:
                    return records, errors
                if len(seen) >= limit * 3:
                    return records, errors
    return records, errors


def clean_records(records):
    if not records:
        return [], {"doc_duoc": 0, "hop_le": 0, "loai_bo": 0}
    df = pd.DataFrame(records)
    before = len(df)
    for col in ["name", "brand", "source_url", "source_key"]:
        df[col] = df[col].astype("string").str.strip()
    df = df.dropna(subset=["name", "brand", "source_url", "source_key"])
    df = df[(df["name"] != "") & (df["brand"] != "")]
    df = df.drop_duplicates(subset=["source_key"], keep="last")
    for col in ["ram_gb", "ssd_gb", "price"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        minimum = 1_000_000 if col == "price" else 1
        df.loc[df[col] < minimum, col] = float("nan")
    result = json.loads(df.to_json(orient="records", force_ascii=False))
    for record in result:
        for col in ["ram_gb", "ssd_gb", "price"]:
            if record[col] is not None:
                record[col] = int(record[col])
    return result, {"doc_duoc": before, "hop_le": len(result), "loai_bo": before - len(result)}


def hien_thi_thu_thap():
    db = st.session_state.get("admin_db")
    if db is None:
        st.info("Đăng nhập tại Quản trị để thu thập và lưu dữ liệu.")
        return
    try:
        user = db.auth.get_user().user
        if user is None or str(user.id) != str(st.secrets["ADMIN_USER_ID"]).strip():
            st.error("Tài khoản không có quyền quản trị.")
            return
    except Exception:
        st.error("Chưa xác minh được phiên quản trị. Hãy kiểm tra mạng hoặc đăng nhập lại.")
        return

    st.write("Nguồn: https://hacom.vn/laptop")
    st.caption("Giá được thu thập là giá tham khảo của nguồn, không xác nhận tồn kho hoặc giá cửa hàng demo.")
    limit = st.selectbox("Số sản phẩm tối đa", [5, 20, 50, 100])
    if st.button("Thu thập và xem trước", type="primary"):
        st.session_state.pop("web_dataset", None)
        st.session_state.pop("web_errors", None)
        st.session_state.pop("web_report", None)
        progress = st.progress(0.0)
        label = st.empty()
        def callback(count, total, text):
            progress.progress(min(count / total, 1.0))
            label.caption(text)
        try:
            records, errors = collect(limit, callback)
        except CollectionError as exc:
            st.error(str(exc))
            return
        except Exception:
            st.error("Chưa thu thập được dữ liệu. Không có bản ghi mới nào được lưu.")
            return
        cleaned, report = clean_records(records)
        st.session_state.web_dataset = cleaned
        st.session_state.web_errors = errors
        st.session_state.web_report = report
        progress.progress(1.0)
        label.caption("Đã kết thúc lượt thu thập.")

    report = st.session_state.get("web_report")
    if report is not None:
        st.write({"Đọc được": report["doc_duoc"], "Sau làm sạch": report["hop_le"], "Loại bỏ/trùng": report["loai_bo"]})
    if st.session_state.get("web_errors"):
        with st.expander("Các trang lỗi hoặc bị bỏ qua"):
            st.dataframe(pd.DataFrame(st.session_state.web_errors), hide_index=True)
    records = st.session_state.get("web_dataset", [])
    if not records:
        if report is not None:
            st.warning("Chưa lấy được sản phẩm. Có thể nguồn chặn truy cập hoặc đổi cấu trúc HTML. Chưa ghi gì vào database.")
        return

    df = pd.DataFrame(records)
    st.dataframe(df[["name", "brand", "cpu", "ram_gb", "ssd_gb", "gpu", "price", "source_url"]], hide_index=True)
    st.caption("Ô trống = chưa đọc được hoặc chưa xác minh. Quy ước chuẩn hóa dung lượng: 1 TB = 1024 GB. Kiểm tra tên/cấu hình và giá với trang nguồn trước khi lưu.")
    st.download_button("Tải dataset CSV đã xử lý", df.to_csv(index=False).encode("utf-8-sig"), "laptops_hacom.csv", "text/csv")
    confirmed = st.checkbox("Tôi đã kiểm tra bản xem trước và muốn cập nhật database.")
    if st.button("Lưu / cập nhật Supabase", disabled=not confirmed):
        success = 0
        try:
            for start in range(0, len(records), 20):
                batch = records[start:start + 20]
                result = db.table("products").upsert(batch, on_conflict="source_key").execute()
                success += len(result.data or [])
        except Exception:
            st.error(f"Đã nhận xác nhận lưu {success} bản ghi trước khi có lỗi. Có thể thử lại; source_key giúp tránh thêm trùng. Kiểm tra quyền admin và các cột nguồn.")
            return
        st.success(f"Database xác nhận ghi/cập nhật {success} bản ghi. Mở Danh sách laptop để kiểm tra.")
