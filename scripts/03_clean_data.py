from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.source_catalog import (
    AGGREGATE_CSV_PATH,
    CHUNK_SIZE,
    CLEANED_CSV_PATH,
    MVP_ROW_LIMIT,
    OUTPUTS_DIR,
    RAW_CSV_PATH,
    RAW_USECOLS,
    SHOPS_SAMPLE_PATH,
    STANDARD_FIELDS,
)
from app.utils import normalize_record, write_csv_rows


SUMMARY_PATH = OUTPUTS_DIR / "cleaning_summary.json"
PREVIEW_PATH = OUTPUTS_DIR / "cleaned_dataset_preview.csv"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean ShopRadar data and build district-industry aggregates.")
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use data/sample/shops_sample_1000.csv instead of the official raw CSV.",
    )
    return parser.parse_args()


def normalize_chunk(frame: pd.DataFrame) -> list[dict]:
    records = []
    for row in frame.fillna("").to_dict(orient="records"):
        record = normalize_record(row)
        if record["record_id"]:
            records.append(record)
    return records


def update_aggregates(aggregates: dict, records: list[dict]) -> None:
    for record in records:
        key = (record["region"], record["district"], record["industry_name"])
        capital = record["capital"]
        aggregates[key]["competitor_count"] += 1
        if capital is not None:
            aggregates[key]["total_capital"] += int(capital)
            aggregates[key]["capital_records"] += 1


def aggregate_rows(aggregates: dict) -> list[dict]:
    rows = []
    for (region, district, industry_name), values in aggregates.items():
        capital_records = values["capital_records"]
        rows.append(
            {
                "region": region,
                "district": district,
                "industry_name": industry_name,
                "competitor_count": values["competitor_count"],
                "total_capital": values["total_capital"],
                "avg_capital": round(values["total_capital"] / capital_records, 2)
                if capital_records
                else 0,
            }
        )
    return sorted(rows, key=lambda row: (row["region"], row["district"], row["industry_name"]))


def process_sample() -> tuple[list[dict], list[dict], int]:
    frame = pd.read_csv(SHOPS_SAMPLE_PATH, dtype={"record_id": "string"}).fillna("")
    records = frame.to_dict(orient="records")
    aggregates = defaultdict(lambda: {"competitor_count": 0, "total_capital": 0, "capital_records": 0})
    update_aggregates(aggregates, records)
    return records, aggregate_rows(aggregates), len(records)


def process_real_data() -> tuple[list[dict], list[dict], int]:
    if not RAW_CSV_PATH.exists():
        raise FileNotFoundError(
            "Official CSV not found. Run `python scripts/02_download_data.py` first, "
            "or use `python scripts/03_clean_data.py --sample`."
        )

    detail_rows: list[dict] = []
    seen_ids = set()
    rows_seen = 0
    aggregates = defaultdict(lambda: {"competitor_count": 0, "total_capital": 0, "capital_records": 0})

    for chunk in pd.read_csv(
        RAW_CSV_PATH,
        encoding="utf-8",
        dtype=str,
        usecols=RAW_USECOLS,
        skiprows=[1],
        chunksize=CHUNK_SIZE,
    ):
        rows_seen += len(chunk)
        records = normalize_chunk(chunk)
        update_aggregates(aggregates, records)

        if len(detail_rows) < MVP_ROW_LIMIT:
            for record in records:
                if record["record_id"] in seen_ids:
                    continue
                seen_ids.add(record["record_id"])
                detail_rows.append(record)
                if len(detail_rows) >= MVP_ROW_LIMIT:
                    break

    return detail_rows, aggregate_rows(aggregates), rows_seen


def main() -> None:
    args = parse_args()
    mode = "sample" if args.sample else "real-data"
    detail_rows, aggregates, rows_seen = process_sample() if args.sample else process_real_data()

    write_csv_rows(CLEANED_CSV_PATH, STANDARD_FIELDS, detail_rows)
    write_csv_rows(PREVIEW_PATH, STANDARD_FIELDS, detail_rows[:10])
    aggregate_frame = pd.DataFrame(
        aggregates,
        columns=[
            "region",
            "district",
            "industry_name",
            "competitor_count",
            "total_capital",
            "avg_capital",
        ],
    )
    AGGREGATE_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    aggregate_frame.to_csv(AGGREGATE_CSV_PATH, index=False, encoding="utf-8-sig")

    summary = {
        "mode": mode,
        "input_path": str(
            SHOPS_SAMPLE_PATH.relative_to(PROJECT_ROOT)
            if args.sample
            else RAW_CSV_PATH.relative_to(PROJECT_ROOT)
        ),
        "output_path": str(CLEANED_CSV_PATH.relative_to(PROJECT_ROOT)),
        "aggregate_output_path": str(AGGREGATE_CSV_PATH.relative_to(PROJECT_ROOT)),
        "full_rows_processed": rows_seen,
        "detail_rows_written": len(detail_rows),
        "aggregate_rows_written": len(aggregates),
        "chunk_size": CHUNK_SIZE if not args.sample else None,
        "detail_row_limit": MVP_ROW_LIMIT if not args.sample else len(detail_rows),
        "detail_regions": len({row["region"] for row in detail_rows}),
        "detail_industries": len({row["industry_name"] for row in detail_rows}),
        "aggregate_regions": int(aggregate_frame["region"].nunique(dropna=True)),
        "aggregate_districts": int(aggregate_frame["district"].nunique(dropna=True)),
        "aggregate_industries": int(aggregate_frame["industry_name"].nunique(dropna=True)),
    }
    SUMMARY_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
