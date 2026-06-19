# Final Status

## Submission State

- Selected project: `ShopRadar`
- Final demo mode: real government data
- Official dataset page: `https://data.gov.tw/dataset/9400`
- Official ZIP URL: `https://eip.fia.gov.tw/data/BGMOPEN1.zip`
- GitHub repository excludes large raw data, ZIP archives, the local Python runtime, caches, and `data/processed/shopradar.db`.
- Large excluded artifacts can be recreated with the documented commands.

## Rebuild Real Data

```bash
pip install -r requirements.txt
python scripts/02_download_data.py
python scripts/03_clean_data.py
python scripts/04_build_database.py
streamlit run app/streamlit_app.py
pytest
```

`scripts/02_download_data.py` downloads and extracts the official source. `scripts/03_clean_data.py` reads the full CSV in chunks, stores up to 100,000 detail records, and builds full district-industry aggregates.

## Real-Data Results

- Verified source rows: `1,708,517`
- Detail rows written: `100,000`
- Aggregate rows written: `169,390`
- Regions represented in full aggregate: `22`
- Districts represented in full aggregate: `472`
- Industries represented in full aggregate: `1,577`
- Detail CSV: `data/processed/shops_cleaned.csv`
- Full aggregate CSV: `data/processed/district_industry_summary.csv`
- SQLite database: `data/processed/shopradar.db`
- SQLite tables: `shops`, `district_industry_summary`, `metadata`

## Sample Mode

`data/sample/shops_sample_1000.csv` contains 1,000 lightweight records derived from the verified real-data pipeline.

```bash
python scripts/03_clean_data.py --sample
python scripts/04_build_database.py
streamlit run app/streamlit_app.py
```

Sample mode is only for a fast offline demo. It must not be presented as full-market analysis. The final project results and final demo use the real-data workflow.

## GitHub Exclusions

The following are excluded through `.gitignore`:

- `tools/python311/`
- `data/raw/`
- `*.zip`
- `BGMOPEN1.csv`
- `data/processed/shopradar.db`
- `__pycache__/`
- `.pytest_cache/`

The repository therefore does not include the large government raw dataset. It includes scripts and documentation needed to download and rebuild it.

## Verification

- `python scripts/02_download_data.py`: passed
- `python scripts/03_clean_data.py`: passed
- `python scripts/04_build_database.py`: passed
- `pytest`: passed, `14 passed`
- Streamlit smoke test: passed, local server returned `HTTP 200`
- Streamlit full-page AppTest: passed with `0` runtime exceptions

## Notes

- The full source is processed with `pandas` chunks of 50,000 rows.
- The dashboard prioritizes `data/processed/district_industry_summary.csv` for regional competition analysis.
- Detail records remain available for previews and capital distribution.
- Markdown documentation uses repository-relative paths only.

## Dashboard Chart Polish

- Replaced all main `st.bar_chart` views with reusable Plotly chart helpers in `app/charts.py`.
- Improved `Competitor count by district` with Top-N sorting, horizontal bars, dynamic height, full hover labels, and integer formatting.
- Improved `Top industries in selected area` with horizontal bars suited to long Chinese industry names.
- Improved `Business count by region` with ordered horizontal bars and compact Top-N display.
- Improved `Capital distribution` with stable string categories, clear axis labels, formatted counts, and Plotly hover details.
- Added a sidebar control for showing 5 to 20 categories.
- Added empty-data and missing-column safeguards so charts return a friendly message instead of crashing.
- Moved the detail table into an expandable section to keep the default demo view focused on analysis.
- All competition charts still use the real full aggregate dataset when available.

## Known UI Limitations

- The detail-record preview is limited to 500 rows.
- Capital distribution uses the row-limited detail dataset, while district, industry, and region charts use the full aggregate dataset.
- Very long labels remain fully available in hover text, although displayed labels may still occupy extra vertical space.
- Streamlit 1.58 emits a future deprecation notice for `use_container_width=True`; it currently works and does not affect the dashboard.
