from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PATH = PROJECT_ROOT / "data" / "sample" / "shops_sample_1000.csv"


def test_lightweight_sample_exists_and_has_expected_schema():
    frame = pd.read_csv(SAMPLE_PATH, dtype={"record_id": "string"})
    assert len(frame) == 1000
    assert {
        "record_id",
        "business_name",
        "region",
        "district",
        "industry_name",
        "capital",
    }.issubset(frame.columns)
