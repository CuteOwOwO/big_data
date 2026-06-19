from __future__ import annotations

import sqlite3
import sys
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.source_catalog import OUTPUTS_DIR, SQLITE_PATH


OUTPUT_PATH = OUTPUTS_DIR / "example_customer_report.md"


def main() -> None:
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = [dict(row) for row in conn.execute("SELECT * FROM shops").fetchall()]
    finally:
        conn.close()

    district_counts = Counter((row["region"], row["district"]) for row in rows)
    industry_counts = Counter(row["industry_name"] for row in rows)
    top_district = district_counts.most_common(1)[0]
    top_industry = industry_counts.most_common(1)[0]

    OUTPUT_PATH.write_text(
        "\n".join(
            [
                "# Example Customer Report",
                "",
                f"- Total records analyzed: {len(rows):,}",
                f"- Most crowded district in the MVP build: {top_district[0][0]} {top_district[0][1]} ({top_district[1]:,} records)",
                f"- Most common industry: {top_industry[0]} ({top_industry[1]:,} records)",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
