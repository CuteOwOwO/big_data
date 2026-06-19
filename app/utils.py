from __future__ import annotations

import csv
import re
from datetime import date
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple


REGION_HINTS = [
    "臺北市",
    "台北市",
    "新北市",
    "桃園市",
    "臺中市",
    "台中市",
    "臺南市",
    "台南市",
    "高雄市",
    "基隆市",
    "新竹市",
    "嘉義市",
    "新竹縣",
    "苗栗縣",
    "彰化縣",
    "南投縣",
    "雲林縣",
    "嘉義縣",
    "屏東縣",
    "宜蘭縣",
    "花蓮縣",
    "臺東縣",
    "台東縣",
    "澎湖縣",
    "金門縣",
    "連江縣",
]


def normalize_text(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def parse_capital(value: object) -> int | None:
    cleaned = re.sub(r"[^\d]", "", normalize_text(value))
    return int(cleaned) if cleaned else None


def parse_established_date(value: object) -> str:
    text = re.sub(r"[^\d]", "", normalize_text(value))
    if not text:
        return ""
    if len(text) == 8:
        year = int(text[:4])
        month = int(text[4:6])
        day = int(text[6:8])
    elif len(text) == 7:
        year = int(text[:3]) + 1911
        month = int(text[3:5])
        day = int(text[5:7])
    elif len(text) == 6:
        year = int(text[:2]) + 1911
        month = int(text[2:4])
        day = int(text[4:6])
    else:
        return ""
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return ""


def extract_region_district(address: object) -> Tuple[str, str]:
    text = normalize_text(address).replace("台", "臺")
    region = "未知"
    district = "未知"

    for hint in REGION_HINTS:
        normalized_hint = hint.replace("台", "臺")
        if text.startswith(normalized_hint):
            region = normalized_hint
            break

    if region == "未知":
        match = re.match(r"^(.{2,3}[市縣])", text)
        if match:
            region = match.group(1).replace("台", "臺")

    remainder = text[len(region) :] if region != "未知" and text.startswith(region) else text
    district_match = re.search(r"(.{1,4}(區|市|鎮|鄉))", remainder)
    if district_match:
        district = district_match.group(1)

    return region, district


def choose_industry(row: Dict[str, object]) -> Tuple[str, str]:
    for code_key, name_key in (
        ("行業代號", "名稱"),
        ("行業代號1", "名稱1"),
        ("行業代號2", "名稱2"),
        ("行業代號3", "名稱3"),
    ):
        code = normalize_text(row.get(code_key, ""))
        name = normalize_text(row.get(name_key, ""))
        if code or name:
            return code, name or "未分類"
    return "", "未分類"


def build_keywords(*values: object) -> str:
    seen = set()
    tokens: List[str] = []
    for value in values:
        for token in re.split(r"[、,，/／\s()（）]+", normalize_text(value)):
            token = token.strip()
            if len(token) < 2:
                continue
            if token not in seen:
                seen.add(token)
                tokens.append(token)
    return ", ".join(tokens)


def normalize_record(row: Dict[str, object]) -> Dict[str, object]:
    region, district = extract_region_district(row.get("營業地址", ""))
    industry_code, industry_name = choose_industry(row)
    business_name = normalize_text(row.get("營業人名稱", "")) or "未提供名稱"
    address = normalize_text(row.get("營業地址", ""))
    return {
        "record_id": normalize_text(row.get("統一編號", "")) or normalize_text(row.get("總機構統一編號", "")),
        "business_name": business_name,
        "region": region,
        "district": district,
        "industry_code": industry_code,
        "industry_name": industry_name,
        "capital": parse_capital(row.get("資本額", "")),
        "established_date": parse_established_date(row.get("設立日期", "")),
        "organization_type": normalize_text(row.get("組織別名稱", "")),
        "address_partial": address[:40],
        "keywords": build_keywords(
            business_name,
            industry_name,
            row.get("名稱1", ""),
            row.get("名稱2", ""),
            row.get("名稱3", ""),
        ),
    }


def write_csv_rows(path: Path, fieldnames: Sequence[str], rows: Sequence[Dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def load_csv_rows(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def detect_encoding(path: Path) -> str:
    with path.open("rb") as handle:
        head = handle.read(4096)
    if head.startswith(b"\xef\xbb\xbf"):
        return "UTF-8 with BOM"
    for trim in range(4):
        try:
            sample = head[:-trim] if trim else head
            sample.decode("utf-8")
            return "UTF-8"
        except UnicodeDecodeError:
            continue
    return "Unknown"


def count_lines(path: Path) -> int:
    line_count = 0
    with path.open("r", encoding="utf-8", newline="") as handle:
        for _ in handle:
            line_count += 1
    return line_count


def sample_rows(rows: Iterable[Dict[str, object]], limit: int = 5) -> List[Dict[str, object]]:
    result = []
    for row in rows:
        result.append(dict(row))
        if len(result) >= limit:
            break
    return result
