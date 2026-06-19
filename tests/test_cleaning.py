import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.utils import extract_region_district, normalize_record, parse_established_date


def test_extract_region_and_district():
    region, district = extract_region_district("臺北市大安區復興南路一段100號")
    assert region == "臺北市"
    assert district == "大安區"


def test_parse_roc_date():
    assert parse_established_date("1040413") == "2015-04-13"
    assert parse_established_date("0400711") == "1951-07-11"


def test_normalize_record_fields():
    record = normalize_record(
        {
            "營業地址": "新北市板橋區文化路一段120號",
            "統一編號": "90000009",
            "營業人名稱": "藍調咖啡板橋店",
            "資本額": "450000",
            "設立日期": "20180517",
            "組織別名稱": "獨資",
            "行業代號": "563112",
            "名稱": "咖啡館",
        }
    )
    assert record["record_id"] == "90000009"
    assert record["region"] == "新北市"
    assert record["district"] == "板橋區"
    assert record["industry_name"] == "咖啡館"
    assert record["capital"] == 450000
