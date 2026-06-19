import sqlite3
import sys
import tempfile
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.data_loader import (
    capital_distribution,
    competitor_count_by_district,
    dataset_summary,
    filter_shops,
    load_metadata,
    load_shops_from_csv,
    load_shops_from_db,
)


def build_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "record_id": "1",
                "business_name": "A Cafe",
                "region": "臺北市",
                "district": "大安區",
                "industry_code": "563112",
                "industry_name": "咖啡館",
                "capital": 100000,
                "established_date": "2024-01-01",
                "organization_type": "獨資",
                "address_partial": "臺北市大安區",
                "keywords": "咖啡, 飲品",
            },
            {
                "record_id": "2",
                "business_name": "B Salon",
                "region": "臺北市",
                "district": "信義區",
                "industry_code": "969022",
                "industry_name": "美容美體服務",
                "capital": 150000,
                "established_date": "2024-02-01",
                "organization_type": "獨資",
                "address_partial": "臺北市信義區",
                "keywords": "美容, 保養",
            },
        ]
    )


def test_load_from_csv_and_filter():
    with tempfile.TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "shops.csv"
        build_frame().to_csv(path, index=False)
        frame = load_shops_from_csv(path)
        filtered = filter_shops(frame, region="臺北市", district="大安區", industry_keyword="咖啡")
        assert len(filtered) == 1
        assert filtered.iloc[0]["business_name"] == "A Cafe"


def test_load_from_db_and_metadata():
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "shops.db"
        frame = build_frame()
        conn = sqlite3.connect(db_path)
        try:
            frame.to_sql("shops", conn, index=False, if_exists="replace")
            conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT)")
            conn.executemany(
                "INSERT INTO metadata (key, value) VALUES (?, ?)",
                [("source_update_note", "19-JUN-26"), ("row_count", "2")],
            )
            conn.commit()
        finally:
            conn.close()

        loaded = load_shops_from_db(db_path)
        metadata = load_metadata(db_path)
        assert dataset_summary(loaded)["total_records"] == 2
        assert metadata["source_update_note"] == "19-JUN-26"


def test_aggregate_competitor_count_by_district():
    aggregate = pd.DataFrame(
        [
            {
                "region": "臺北市",
                "district": "大安區",
                "industry_name": "咖啡館",
                "competitor_count": 10,
            },
            {
                "region": "臺北市",
                "district": "大安區",
                "industry_name": "餐館",
                "competitor_count": 20,
            },
        ]
    )
    result = competitor_count_by_district(aggregate)
    assert result.iloc[0]["competitor_count"] == 30


def test_capital_distribution_uses_string_labels():
    result = capital_distribution(build_frame(), bins=2)
    assert list(result.columns) == ["capital_range", "business_count"]
    assert result["capital_range"].map(type).eq(str).all()
    assert result["business_count"].sum() == 2
