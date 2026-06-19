# Architecture

```mermaid
flowchart LR
    A[Official Taiwan Open Data<br/>Business/Tax Registry] --> B[02_download_data.py]
    A2[Bundled CSV Sample Fallback] --> B
    B --> C[data/raw/business_tax_raw.csv]
    C --> D[03_clean_data.py]
    D --> E[data/processed/shops_cleaned.csv]
    D --> E2[data/processed/district_industry_summary.csv]
    E --> F[04_build_database.py]
    E2 --> F
    F --> G[(SQLite: shopradar.db)]
    G --> H[app/data_loader.py]
    H --> I[app/scoring.py]
    H --> J[Streamlit Dashboard]
    I --> J
    G --> K[05_generate_sample_report.py]
    K --> L[Markdown Customer Report]
```

## Notes

- `02_download_data.py` attempts the official ZIP first and copies the bundled CSV if download fails.
- Cleaning keeps up to 100,000 detail rows and builds district-industry aggregates from the complete source using chunks.
- SQLite is used instead of a larger warehouse because the grading requirement emphasizes local execution.
