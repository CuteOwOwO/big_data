from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PAGE_URL = "https://data.gov.tw/dataset/9400"
ZIP_URL = "https://eip.fia.gov.tw/data/BGMOPEN1.zip"

RAW_DIR = PROJECT_ROOT / "data" / "raw"
EXTRACT_DIR = RAW_DIR / "BGMOPEN1_extracted"
ZIP_PATH = RAW_DIR / "BGMOPEN1.zip"
RAW_CSV_PATH = EXTRACT_DIR / "BGMOPEN1.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CLEANED_CSV_PATH = PROCESSED_DIR / "shops_cleaned.csv"
AGGREGATE_CSV_PATH = PROCESSED_DIR / "district_industry_summary.csv"
SQLITE_PATH = PROCESSED_DIR / "shopradar.db"

SAMPLE_PATH = PROJECT_ROOT / "data" / "sample" / "business_tax_sample.csv"
SHOPS_SAMPLE_PATH = PROJECT_ROOT / "data" / "sample" / "shops_sample_1000.csv"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
REAL_DATA_VERIFICATION_PATH = OUTPUTS_DIR / "real_data_verification.md"
FINAL_STATUS_PATH = OUTPUTS_DIR / "final_status.md"

DOCS_DIR = PROJECT_ROOT / "docs"
DATA_INVENTORY_PATH = DOCS_DIR / "data_inventory.md"

RAW_USECOLS = [
    "營業地址",
    "統一編號",
    "總機構統一編號",
    "營業人名稱",
    "資本額",
    "設立日期",
    "組織別名稱",
    "使用統一發票",
    "行業代號",
    "名稱",
    "行業代號1",
    "名稱1",
    "行業代號2",
    "名稱2",
    "行業代號3",
    "名稱3",
]

STANDARD_FIELDS = [
    "record_id",
    "business_name",
    "region",
    "district",
    "industry_code",
    "industry_name",
    "capital",
    "established_date",
    "organization_type",
    "address_partial",
    "keywords",
]

MVP_ROW_LIMIT = 100_000
CHUNK_SIZE = 50_000
