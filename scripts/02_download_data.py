from __future__ import annotations

import csv
import json
import shutil
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.source_catalog import (
    CHUNK_SIZE,
    DATASET_PAGE_URL,
    DATA_INVENTORY_PATH,
    EXTRACT_DIR,
    RAW_CSV_PATH,
    RAW_DIR,
    REAL_DATA_VERIFICATION_PATH,
    SAMPLE_PATH,
    ZIP_PATH,
    ZIP_URL,
)
from app.utils import count_lines, detect_encoding


def download_zip() -> tuple[bool, str]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if ZIP_PATH.exists():
        try:
            with zipfile.ZipFile(ZIP_PATH, "r") as archive:
                archive.testzip()
            return True, "Reused existing official ZIP already present on disk."
        except zipfile.BadZipFile:
            ZIP_PATH.unlink(missing_ok=True)

    try:
        with urlopen(ZIP_URL, timeout=120) as response, ZIP_PATH.open("wb") as target:
            shutil.copyfileobj(response, target)
        return True, "Downloaded official dataset successfully."
    except Exception as exc:  # pragma: no cover
        return False, str(exc)


def extract_zip() -> Path:
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "r") as archive:
        archive.extractall(EXTRACT_DIR)
        csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
    if not csv_names:
        raise FileNotFoundError("No CSV file found inside BGMOPEN1.zip")
    return EXTRACT_DIR / csv_names[0]


def inspect_csv(csv_path: Path) -> dict:
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        columns = next(reader)
        update_note_row = next(reader)
        update_note = update_note_row[0] if update_note_row else ""

    first_rows = pd.read_csv(
        csv_path,
        encoding="utf-8",
        dtype=str,
        skiprows=[1],
        nrows=5,
    ).fillna("")

    physical_line_count = count_lines(csv_path)
    data_row_count = max(0, physical_line_count - 2)

    return {
        "file_name": csv_path.name,
        "file_size_bytes": csv_path.stat().st_size,
        "encoding_guess": detect_encoding(csv_path),
        "physical_line_count": physical_line_count,
        "data_row_count": data_row_count,
        "update_note": update_note,
        "column_names": columns,
        "first_five_rows": first_rows.to_dict(orient="records"),
        "chunksize_note": f"Downstream cleaning uses pandas chunksize={CHUNK_SIZE}.",
    }


def write_markdown(inspection: dict, mode: str, download_message: str) -> None:
    rows_json = json.dumps(inspection["first_five_rows"], ensure_ascii=False, indent=2)
    verification = "\n".join(
        [
            "# Real Data Verification",
            "",
            f"- Mode: {mode}",
            f"- Dataset page: {DATASET_PAGE_URL}",
            f"- ZIP URL: {ZIP_URL}",
            f"- File name: `{inspection['file_name']}`",
            f"- File size: {inspection['file_size_bytes']:,} bytes",
            f"- Encoding guess: {inspection['encoding_guess']}",
            f"- Physical line count: {inspection['physical_line_count']:,}",
            f"- Estimated data rows: {inspection['data_row_count']:,}",
            f"- Update note row: `{inspection['update_note']}`",
            f"- Download status: {download_message}",
            "",
            "## Column Names",
            "",
            ", ".join(inspection["column_names"]),
            "",
            "## First 5 Rows",
            "",
            "```json",
            rows_json,
            "```",
            "",
            "## MVP Sampling Strategy",
            "",
            "- Full source retained on disk from the official government ZIP.",
            "- Cleaning reads the CSV in pandas chunks and caps the MVP build at the first 100,000 data rows.",
            "- The second physical row is an update-note row and must be skipped before analytical processing.",
        ]
    )
    REAL_DATA_VERIFICATION_PATH.write_text(verification + "\n", encoding="utf-8")

    inventory = "\n".join(
        [
            "# Data Inventory",
            "",
            "Selected project: `ShopRadar`",
            "",
            "## Official Source",
            "",
            f"- Source page URL: {DATASET_PAGE_URL}",
            f"- Direct download URL: {ZIP_URL}",
            f"- Extracted file: `{inspection['file_name']}`",
            f"- File size: {inspection['file_size_bytes']:,} bytes",
            f"- Encoding guess: {inspection['encoding_guess']}",
            f"- Physical line count: {inspection['physical_line_count']:,}",
            f"- Estimated usable data rows: {inspection['data_row_count']:,}",
            f"- Update note row embedded in file: `{inspection['update_note']}`",
            "- Column names:",
        ]
        + [f"  - {column}" for column in inspection["column_names"]]
        + [
            "",
            "## First 5 Data Rows",
            "",
            "```json",
            rows_json,
            "```",
            "",
            "## Decision",
            "",
            "- Final decision: use",
            "- Processing approach: official CSV + pandas chunksize + first 100,000 rows for MVP build",
            "- Fallback policy: only fall back to the bundled sample if the official ZIP cannot be downloaded or extracted",
            "",
            "## Fallback Reference",
            "",
            f"- Bundled fallback sample: `{SAMPLE_PATH.relative_to(PROJECT_ROOT)}`",
        ]
    )
    DATA_INVENTORY_PATH.write_text(inventory + "\n", encoding="utf-8")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    success, download_message = download_zip()
    mode = "real-data"
    csv_path: Path

    if success:
        csv_path = extract_zip()
    else:
        mode = "fallback-sample"
        EXTRACT_DIR.mkdir(parents=True, exist_ok=True)
        csv_path = EXTRACT_DIR / SAMPLE_PATH.name
        shutil.copyfile(SAMPLE_PATH, csv_path)

    inspection = inspect_csv(csv_path)
    write_markdown(inspection, mode, download_message)
    print(json.dumps(inspection, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
