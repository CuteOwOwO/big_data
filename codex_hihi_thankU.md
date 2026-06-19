你現在要扮演一個非常可靠、會自我檢查、會做取捨的 senior full-stack data product engineer。請幫我完成一個 Big Data Systems final project 的 MVP。

這不是要做成商業級產品，而是要做出一個「可以展示完整 data monetization system」的專題：有資料取得、資料清理、儲存、分析、推薦/配對邏輯、dashboard、README、可重現流程、報告大綱。請你務必穩定完成，不要做太大，不要追求華麗但不能跑的東西。

# 一、作業背景與目標

Final project 題目是：Design a System That Monetizes Data。

我們要做一個把公開資料轉換成中小企業可付費使用的決策工具。系統必須能說明：

1. Target customer 是誰。
2. 需求怎麼被資料證明。
3. 客戶願意投入多少時間、努力或金錢。
4. 技術架構：data sources → ingestion → storage → processing → delivery。
5. GitHub repository 要完整，README 要清楚。
6. 最好能部署 dashboard，但如果沒有部署，也要能 local run。

請你優先完成可運作 demo，不要空談。

# 二、專題優先順序

你要採用「Primary project + Fallback project」策略。

## Primary Project: TenderRadar

題目名稱：

TenderRadar: Public Tender Intelligence and Matching System for Small Businesses

一句話：

TenderRadar helps small and medium-sized businesses discover suitable public procurement opportunities or understand historical government procurement patterns by transforming open tender/procurement data into searchable dashboards and match scores.

Target customer：

Taiwanese small and medium-sized businesses, especially small software studios, IT service providers, design agencies, consultants, and system integration companies that do not have enough time or manpower to monitor government procurement opportunities manually.

核心價值：

中小企業常常沒有時間每天查政府標案，也不容易判斷哪些案子適合自己。TenderRadar 透過公開採購資料，整理標案名稱、機關、金額、日期、類型與關鍵字，讓公司可以快速找到可能適合自己的標案或政府客戶方向。

## Fallback Project: ShopRadar

如果 TenderRadar 的資料取得或欄位清理在合理時間內失敗，請自動切換到 ShopRadar。

題目名稱：

ShopRadar: Competitor Density Intelligence for Small Business Site Selection

一句話：

ShopRadar helps small business owners evaluate whether a district is too competitive for opening a new shop by analyzing public business registration data and estimating competitor density by industry and location.

Target customer：

People who want to open small businesses such as cafés, beverage shops, restaurants, beauty salons, nail salons, or small retail stores.

核心價值：

開店前，創業者需要知道某區域同類型店家多不多。ShopRadar 將營業登記資料轉換成競爭密度 dashboard，協助使用者比較不同地區與行業別。

# 三、非常重要：停損規則

請你不要在爛資料上卡太久。

你必須先做 data validation phase，產出 `data_inventory.md`。

TenderRadar 可以繼續做的最低標準：

* 成功取得至少 100 筆可用資料。
* 至少能清出這些欄位中的 4 個：

  * tender title / procurement title / 標案名稱
  * agency / 機關名稱
  * amount / budget / award amount / 預算或決標金額
  * date / announcement date / award date / 日期
  * category / procurement type / 採購類型
  * url / source link
* 資料來源必須是公開資料、官方資料或可合法使用的資料。
* 能夠用這些資料做 dashboard 和 match score。

如果 TenderRadar 做不到以上條件，請不要硬撐。請在 `data_inventory.md` 明確寫下失敗原因，然後切換到 ShopRadar。

ShopRadar 的資料來源優先使用公開營業登記、稅籍登記、商業登記、公司登記或類似的官方 open data。只要能取得地區、行業名稱或營業項目，就可以繼續做。

# 四、搜尋資料的策略

請先用程式與命令列做資料搜尋與驗證，不要靠想像。

請遵守以下搜尋原則：

1. 優先找官方 open data。

   * 政府資料開放平台
   * 公共工程委員會相關 open data
   * 政府採購 / 標案 / 決標 / 採購案件相關資料集
   * 全國營業登記 / 稅籍登記 / 公司登記相關資料集

2. 優先找 CSV、JSON、XML、ZIP 內含 CSV。
   不要優先爬 HTML 頁面，除非它只是為了找下載連結。

3. 搜尋關鍵字建議：

TenderRadar:

* 政府採購 開放資料 CSV
* 標案 資料集 CSV
* 決標 金額 CSV
* 採購案件 統計資料 CSV
* 公共工程委員會 open data
* tender procurement Taiwan open data
* government procurement dataset Taiwan CSV

ShopRadar:

* 全國營業 稅籍 登記 資料集 CSV
* 商業登記 開放資料 CSV
* 公司登記 資料集 CSV
* 營業項目 行業代碼 CSV
* business registration Taiwan open data CSV

4. 每找到一個資料源，都要先記錄到 `data_inventory.md`：

   * source name
   * source page URL
   * direct download URL if available
   * format
   * row count
   * column names
   * sample 3 rows
   * usability score from 1 to 5
   * problems / limitations
   * final decision: use / backup / reject

5. 如果資料很大，不要一次全部塞進 memory。

   * 使用 pandas chunksize
   * 或先下載 sample
   * 或只取必要欄位
   * 或先限制前 50,000 rows 做 MVP

6. 如果網路不能用，請不要停住。

   * 建立 `data/sample_*.csv` 做 demo。
   * 在 README 寫清楚：如果有網路，如何下載真實資料。
   * 仍然完成 dashboard、database、pipeline、tests。
   * 但你必須清楚標註 sample data 是 fallback，不要假裝是真實資料。

# 五、技術棧建議

請選穩定、簡單、容易 local run 的技術，不要做太複雜。

建議：

* Python 3
* pandas
* requests
* beautifulsoup4
* sqlite3 或 DuckDB
* Streamlit dashboard
* Plotly 或 matplotlib
* scikit-learn 可選，用於 TF-IDF / keyword matching
* pytest 做基本測試

請不要用過重的架構，例如 Kafka、Spark、Kubernetes，除非你只是寫在報告的 scalability future work。MVP 不需要。

# 六、專案結構

請建立清楚的 repo 結構：

```text
.
├── README.md
├── requirements.txt
├── .env.example
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
├── scripts/
│   ├── 01_discover_sources.py
│   ├── 02_download_data.py
│   ├── 03_clean_data.py
│   ├── 04_build_database.py
│   └── 05_generate_sample_report.py
├── app/
│   ├── streamlit_app.py
│   ├── scoring.py
│   ├── data_loader.py
│   └── utils.py
├── tests/
│   ├── test_cleaning.py
│   ├── test_scoring.py
│   └── test_data_loader.py
├── docs/
│   ├── data_inventory.md
│   ├── architecture.md
│   ├── report_outline.md
│   └── demand_validation_plan.md
└── outputs/
    ├── cleaned_dataset_preview.csv
    ├── database_summary.md
    └── example_customer_report.md
```

# 七、TenderRadar 功能需求

如果 TenderRadar 資料成功，請完成以下功能。

## 1. Data ingestion

建立 script 自動下載或讀取採購 / 標案 / 決標資料。

需要支援：

* direct CSV URL
* ZIP containing CSV
* HTML page containing CSV links
* local sample fallback

下載後存到：

```text
data/raw/
```

## 2. Data cleaning

清理並標準化欄位，輸出：

```text
data/processed/tenders_cleaned.csv
```

標準欄位名稱：

```text
record_id
title
agency
amount
date
category
region
source_url
description
keywords
```

如果某些欄位不存在，用空值或 unknown，不要亂填。

金額欄位要盡量轉成 numeric。
日期欄位要盡量轉成 ISO format。
title / agency / category 要去掉明顯空白和亂碼。

## 3. Database

建立 SQLite database：

```text
data/processed/tenderradar.db
```

至少包含：

```text
tenders
metadata
```

metadata 要記錄：

* build time
* source count
* row count
* columns
* cleaning warnings

## 4. Matching score

做一個簡單、可解釋的 match score。

使用者輸入：

```text
company_keywords
preferred_agencies
min_amount
max_amount
region
category
```

計算：

```text
score =
keyword match score
+ category match score
+ amount fit score
+ agency match score
+ recency score
```

分數 0–100。

請把 scoring logic 寫在 `app/scoring.py`，而且要有註解。

## 5. Dashboard

用 Streamlit 做 dashboard：

頁面至少包含：

* Project title and value proposition
* Dataset summary
* Filters:

  * keyword
  * agency
  * amount range
  * date range
  * category
* Tender table
* Top agencies by total amount
* Amount distribution
* Tender count over time
* Matching page:

  * user enters company profile
  * system returns top matched tenders
  * explanation for each match
* Export:

  * download filtered CSV
  * generate short markdown report

# 八、如果 TenderRadar 只有歷史決標資料

如果你找到的是歷史決標或歷史採購資料，而不是現在可投標資料，請不要放棄，也不要假裝它是 live opportunities。

請把產品定位改成：

TenderRadar helps SMEs analyze historical government procurement patterns to identify promising agencies, budget ranges, and tender categories before deciding where to invest business development effort.

Dashboard 改成：

* Which agencies spend most in this category?
* What is the typical award amount?
* What keywords appear most frequently?
* Which categories are growing?
* What kinds of companies might target these procurement patterns?

這仍然是 data monetization product，因為它幫中小企業做市場情報。

# 九、ShopRadar fallback 功能需求

如果切到 ShopRadar，請完成以下功能。

## 1. Data ingestion

資料來源優先是官方營業登記 / 稅籍登記 / 商業登記 open data。

清理後輸出：

```text
data/processed/shops_cleaned.csv
```

標準欄位：

```text
record_id
business_name
region
district
industry
business_item
status
address_partial
source_url
keywords
```

如果地址太敏感或不完整，可以只保留縣市 / 鄉鎮區，不要顯示完整地址。

## 2. Competition score

使用者輸入：

```text
target_region
target_district
business_type
```

系統計算：

```text
competition_score =
same district same industry density
+ nearby district comparison
+ industry concentration
```

分數 0–100。

越高代表競爭越激烈。

## 3. Dashboard

用 Streamlit 做：

* Dataset summary
* Region / district / industry filters
* Competitor count by district
* Industry distribution
* Top crowded districts
* Competition score calculator
* Site selection report:

  * selected area
  * estimated competitor count
  * risk level
  * nearby alternatives
  * explanation

# 十、需求證據與商業模型文件

請建立：

```text
docs/demand_validation_plan.md
```

內容要包含：

1. Target customer
2. Pain point
3. Why this need exists
4. How to validate demand
5. Survey / interview questions
6. Willingness to pay hypothesis
7. Competitor / alternative analysis
8. Go-to-market difficulties

請先寫一版英文內容，方便我之後直接改成 final report。

TenderRadar 的商業模型可以寫：

* Free tier: limited search and dashboard.
* Pro plan: customized tender alerts and matching reports.
* SME plan: monthly subscription for opportunity discovery.
* Consulting package: monthly procurement intelligence report.

ShopRadar 的商業模型可以寫：

* Free tier: basic competitor density search.
* Pro report: paid location analysis report.
* Subscription: monitor areas and industries over time.
* B2B: partner with small business consultants or local incubators.

# 十一、報告大綱

請建立：

```text
docs/report_outline.md
```

用英文寫，結構至少包含：

1. GitHub repository link placeholder
2. Live demo URL placeholder
3. Executive summary
4. Target customer
5. Evidence of demand and data acquisition process
6. Willingness to pay
7. Technical architecture
8. Data sources
9. Storage and processing
10. Delivery interface
11. Business model
12. Go-to-market difficulties
13. Scalability and cost
14. Limitations and future work

請幫我把每一節都先寫 1–2 段草稿，不要只放標題。

# 十二、Architecture diagram

請在 `docs/architecture.md` 中用 Mermaid 畫架構圖。

至少包含：

```text
Data Sources
→ Ingestion Scripts
→ Raw Data Storage
→ Cleaning / Normalization
→ SQLite / DuckDB
→ Analytics / Matching Score
→ Streamlit Dashboard
→ Customer Report / CSV Export
```

如果是 TenderRadar，要標明 tender/procurement data。
如果是 ShopRadar，要標明 business registration data。

# 十三、自我檢查要求

你每完成一個階段都要做 self-check，不要等到最後才發現壞掉。

請在終端或 markdown log 中記錄：

```text
[CHECKPOINT 1] Data source discovery
- sources found:
- source selected:
- reason:
- risk:

[CHECKPOINT 2] Data download
- downloaded files:
- row counts:
- encoding issues:
- missing fields:

[CHECKPOINT 3] Cleaning
- input rows:
- output rows:
- dropped rows:
- standardized columns:
- warnings:

[CHECKPOINT 4] Database
- database path:
- table names:
- row count:
- sample query result:

[CHECKPOINT 5] Dashboard
- can Streamlit app start?
- which pages work?
- screenshots if possible:

[CHECKPOINT 6] Tests
- pytest result:
- failed tests:
- fixed issues:

[CHECKPOINT 7] Final deliverables
- README complete?
- data_inventory complete?
- architecture complete?
- report_outline complete?
- app runnable?
```

請把總結寫到：

```text
outputs/final_status.md
```

# 十四、測試要求

至少要有基本測試：

1. cleaning function 能處理空值。
2. amount parsing 能處理逗號、NTD、空字串。
3. date parsing 不會讓整個 pipeline crash。
4. scoring function 回傳 0–100。
5. data loader 找不到 database 時要給清楚錯誤訊息。

請執行：

```bash
pytest
```

如果測試失敗，請修到通過。若因環境限制無法跑，請在 `outputs/final_status.md` 說明原因。

# 十五、README 要求

README 必須讓助教能跑起來。

至少包含：

```text
Project name
One-sentence pitch
Target customer
Data sources
System architecture
How to install
How to download or prepare data
How to build database
How to run dashboard
How to run tests
Repository structure
Known limitations
Future work
```

請給出明確指令，例如：

```bash
pip install -r requirements.txt
python scripts/02_download_data.py
python scripts/03_clean_data.py
python scripts/04_build_database.py
streamlit run app/streamlit_app.py
pytest
```

# 十六、LLM API 使用規則

這個專題不要依賴 LLM API 才能運作。

可以做 optional LLM feature，但必須有 fallback。

可選功能：

* 產生 tender opportunity summary
* 產生 site selection report
* 產生 customer-facing explanation

如果沒有 API key，必須用 template 生成 report。

不要把資料清理、配對分數、dashboard 核心功能交給 LLM。

# 十七、資料倫理與合法性

請只使用公開資料、官方資料或可合法下載的資料。

不要：

* 爬登入後資料
* 爬需要付費或禁止大量下載的資料
* 抓個資
* 顯示完整敏感地址
* 假裝資料是即時資料

請在 README 和 report outline 裡寫：

* data source limitations
* update frequency uncertainty
* possible missing fields
* legal/ethical considerations
* need to verify official information before making business decisions

# 十八、最後交付標準

請完成後確保以下東西存在：

```text
README.md
requirements.txt
data_inventory.md
architecture.md
report_outline.md
demand_validation_plan.md
cleaned dataset preview
SQLite database or clear build script
Streamlit dashboard
tests
outputs/final_status.md
```

請最後在 `outputs/final_status.md` 明確寫：

1. 最後採用的是 TenderRadar 還是 ShopRadar。
2. 為什麼採用這個方向。
3. 資料源有哪些。
4. 有多少筆資料。
5. dashboard 怎麼跑。
6. 哪些功能完成。
7. 哪些功能沒有完成。
8. 接下來我人工需要補什麼。
9. 這個專題如何對應 final project rubric。

請開始執行。先從 data source discovery 開始，然後做第一個 checkpoint。不要直接寫空架構，要先確認資料能不能用。
