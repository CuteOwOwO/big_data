from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.source_catalog import (
    AGGREGATE_CSV_PATH,
    CLEANED_CSV_PATH,
    DATASET_PAGE_URL,
    OUTPUTS_DIR,
    REAL_DATA_VERIFICATION_PATH,
    SQLITE_PATH,
    ZIP_URL,
)


DATABASE_SUMMARY_PATH = OUTPUTS_DIR / "database_summary.md"
CLEANING_SUMMARY_PATH = OUTPUTS_DIR / "cleaning_summary.json"


def extract_update_note() -> str:
    if not REAL_DATA_VERIFICATION_PATH.exists():
        return ""
    for line in REAL_DATA_VERIFICATION_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("- Update note row:"):
            return line.split("`")[1]
    return ""


def load_processing_mode() -> str:
    if not CLEANING_SUMMARY_PATH.exists():
        return "unknown"
    return json.loads(CLEANING_SUMMARY_PATH.read_text(encoding="utf-8")).get("mode", "unknown")


def main() -> None:
    frame = pd.read_csv(CLEANED_CSV_PATH, dtype={"record_id": "string"})
    aggregate_frame = pd.read_csv(AGGREGATE_CSV_PATH)
    processing_mode = load_processing_mode()
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(SQLITE_PATH)
    try:
        frame.to_sql("shops", conn, if_exists="replace", index=False)
        aggregate_frame.to_sql("district_industry_summary", conn, if_exists="replace", index=False)
        metadata = {
            "build_time_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "dataset_page_url": DATASET_PAGE_URL,
            "zip_url": ZIP_URL,
            "processing_mode": processing_mode,
            "source_update_note": extract_update_note() if processing_mode == "real-data" else "sample mode",
            "detail_row_count": str(len(frame)),
            "aggregate_record_count": str(int(aggregate_frame["competitor_count"].sum())),
            "region_count": str(aggregate_frame["region"].nunique(dropna=True)),
            "district_count": str(aggregate_frame["district"].nunique(dropna=True)),
            "industry_count": str(aggregate_frame["industry_name"].nunique(dropna=True)),
            "notes": (
                "Detail rows are row-limited for the MVP; district-industry aggregates cover the full official source."
                if processing_mode == "real-data"
                else "Built from the lightweight 1,000-row sample for quick demo use only."
            ),
        }
        conn.execute("DROP TABLE IF EXISTS metadata")
        conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT)")
        conn.executemany("INSERT INTO metadata (key, value) VALUES (?, ?)", metadata.items())
        conn.commit()
    finally:
        conn.close()

    preview = frame.head(3).to_dict(orient="records")
    DATABASE_SUMMARY_PATH.write_text(
        "\n".join(
            [
                "# Database Summary",
                "",
                "- Database path: `data/processed/shopradar.db`",
                "- Tables: `shops`, `district_industry_summary`, `metadata`",
                f"- Processing mode: `{processing_mode}`",
                f"- Row count: {len(frame):,}",
                f"- Aggregate row count: {len(aggregate_frame):,}",
                f"- Full aggregate source records: {int(aggregate_frame['competitor_count'].sum()):,}",
                f"- Region count: {aggregate_frame['region'].nunique(dropna=True)}",
                f"- Industry count: {aggregate_frame['industry_name'].nunique(dropna=True)}",
                "",
                "## Sample Rows",
                "",
                "```json",
                json.dumps(preview, ensure_ascii=False, indent=2),
                "```",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Built SQLite database at {SQLITE_PATH}")


if __name__ == "__main__":
    main()
