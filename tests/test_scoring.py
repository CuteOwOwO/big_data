import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.scoring import build_site_selection_report, calculate_competition


def build_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"region": "臺北市", "district": "大安區", "industry_name": "咖啡館", "keywords": "咖啡"},
            {"region": "臺北市", "district": "大安區", "industry_name": "咖啡館", "keywords": "咖啡"},
            {"region": "臺北市", "district": "信義區", "industry_name": "咖啡館", "keywords": "咖啡"},
            {"region": "臺北市", "district": "信義區", "industry_name": "美容美體服務", "keywords": "美容"},
        ]
    )


def test_calculate_competition_range():
    result = calculate_competition(build_frame(), "臺北市", "大安區", "咖啡")
    assert 0 <= result.competition_score <= 100
    assert result.competitor_count == 2
    assert result.risk_level in {"Low", "Medium", "High"}


def test_build_site_selection_report():
    result = calculate_competition(build_frame(), "臺北市", "信義區", "美容")
    report = build_site_selection_report(result, "臺北市", "信義區", "美容")
    assert "Site Selection Report" in report
    assert "信義區" in report


def test_calculate_competition_from_aggregate():
    aggregate = pd.DataFrame(
        [
            {
                "region": "臺北市",
                "district": "大安區",
                "industry_name": "咖啡館",
                "competitor_count": 50,
            },
            {
                "region": "臺北市",
                "district": "信義區",
                "industry_name": "咖啡館",
                "competitor_count": 25,
            },
        ]
    )
    result = calculate_competition(aggregate, "臺北市", "大安區", "咖啡")
    assert result.competitor_count == 50
    assert result.district_rank == 1
    assert result.competition_score == 100
