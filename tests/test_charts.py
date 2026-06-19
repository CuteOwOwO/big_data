import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.charts import make_capital_distribution_chart, make_horizontal_bar_chart


def test_horizontal_chart_sorts_largest_bar_to_top():
    frame = pd.DataFrame(
        {
            "district": ["A", "B", "C"],
            "count": [10, 30, 20],
        }
    )
    fig = make_horizontal_bar_chart(
        frame,
        x_col="count",
        y_col="district",
        title="Test",
        x_label="Businesses",
        y_label="District",
        hover_value_label="Businesses",
        top_n=2,
    )
    assert fig is not None
    assert list(fig.data[0].y) == ["C", "B"]
    assert list(fig.data[0].x) == [20, 30]


def test_horizontal_chart_handles_empty_or_missing_columns():
    assert (
        make_horizontal_bar_chart(
            pd.DataFrame(),
            "count",
            "district",
            "Test",
            "Businesses",
            "District",
            "Businesses",
        )
        is None
    )
    assert (
        make_horizontal_bar_chart(
            pd.DataFrame({"wrong": [1]}),
            "count",
            "district",
            "Test",
            "Businesses",
            "District",
            "Businesses",
        )
        is None
    )


def test_capital_chart_uses_readable_string_categories():
    frame = pd.DataFrame(
        {
            "capital_range": ["0-100k", "100k-500k"],
            "business_count": [20, 10],
        }
    )
    fig = make_capital_distribution_chart(frame)
    assert fig is not None
    assert list(fig.data[0].x) == ["0-100k", "100k-500k"]
