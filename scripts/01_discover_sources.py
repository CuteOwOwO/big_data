from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.source_catalog import SOURCES


OUTPUT_PATH = PROJECT_ROOT / "outputs" / "source_discovery.json"


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "selected_project": "ShopRadar",
        "reason": "Official business/tax registry data is easier to validate and supports an offline fallback.",
        "sources": SOURCES,
    }
    OUTPUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote source inventory snapshot to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
