# Bluestock Mutual Fund Analytics Capstone Project

An end-to-end financial data engineering, quantitative risk analytics, and business intelligence platform for Indian mutual fund evaluation.

---

## 📌 1. Project Overview

The **Bluestock Mutual Fund Analytics** project establishes an automated pipeline to ingest, clean, store, analyze, and visualize mutual fund datasets. By combining Python data automation (`Pandas`, `NumPy`, `SciPy`), relational `SQLite` database persistence (`data/bluestock_mf.db`), and Microsoft `Power BI` interactive dashboards (`dashboard/bluestock_mf_dashboard.pbix`), the platform empowers retail investors and financial analysts to evaluate fund performance through risk-adjusted metrics, cost structures, investor demographics, and market trends.

The project source code and assets are mirrored across GitHub repository `Machapatrisrijan/mutual-fund-analytics` and Google Drive folder `mutual-fund-analytics`.

---

## 🎯 2. Problem Statement

Mutual fund investment decisions in the Indian financial sector are frequently hindered by:
1. **Data Fragmentation**: Historical NAV time series, scheme master metadata, expense ratios, and market benchmark indices reside in disconnected data portals.
2. **Expense Ratio Opacity**: Retail investors often overlook the 0.75%–1.50% annual wealth drag caused by broker commissions in Regular mutual fund plans compared to Direct plans.
3. **Overreliance on Raw CAGR**: Evaluating funds strictly by historical returns without considering Alpha, Beta, Sharpe Ratio, or Sortino Ratio exposes portfolios to uncompensated risk.
4. **Investor Behavior & Demographic Blind Spots**: Lack of visibility into retail investor transaction behavior (Lumpsum vs. SIP vs. Redemption) across geographic regions and age demographics.

---

## 🚀 3. Project Objectives

The project accomplishes 8 core technical objectives:
1. **Automated Data Ingestion**: Ingest historical scheme master data and daily NAV time series (`data_ingestion.py`).
2. **Scalable ETL & Database Persistence**: Clean, normalize, and load relational schemas into SQLite database (`clean_and_load.py`, `sql/`).
3. **Real-Time Live NAV Integration**: Automate daily NAV retrieval via live API polling (`live_nav_fetch.py`).
4. **Statistical Exploratory Data Analysis (EDA)**: Conduct category distribution, AMC AUM concentration, and TER analysis (`build_eda.py`, `EDA_Analysis.ipynb`).
5. **Advanced Risk-Adjusted Analytics**: Compute CAGR, Alpha (α), Beta (β), Sharpe Ratio, Sortino Ratio, Volatility, and Maximum Drawdown (`build_advanced.py`, `run_performance_analytics.py`).
6. **Mutual Fund Recommendation Engine**: Develop quantitative selection rules to recommend top-tier funds (`recommender.py`, `Advanced_Analytics.ipynb`).
7. **Interactive 5-Page Power BI Dashboard**: Build a 5-page interactive dashboard (`dashboard/bluestock_mf_dashboard.pbix`).
8. **Relational Database Inspection & Verification**: Provide database verification, table PRAGMA inspection, and diagnostic utilities (`inspect_db.py`).

---

## 🛠️ 4. Technologies Used

- **Programming Language**: Python 3.12 (`pandas`, `numpy`, `scipy`, `matplotlib`)
- **Database Engine**: SQLite 3 (`data/bluestock_mf.db`), Relational SQL Schemas (`sql/`)
- **Interactive Analytics**: Jupyter Notebooks (`EDA_Analysis.ipynb`, `Advanced_Analytics.ipynb`)
- **Business Intelligence**: Microsoft Power BI Desktop (`dashboard/bluestock_mf_dashboard.pbix`)
- **Development Environment**: VS Code Workspace, Python Virtual Environment (`venv/`)
- **Cloud & Source Control**: Git, GitHub Repository (`Machapatrisrijan/mutual-fund-analytics`), Google Drive Cloud Mirror

---

## 📊 5. Dataset & File Descriptions

- **SQLite Database (`data/bluestock_mf.db`)**: Primary relational database containing scheme_master, nav_history, and benchmark tables.
- **Power BI Workbook (`dashboard/bluestock_mf_dashboard.pbix`)**: Complete 5-page interactive report (1.6 MB).
- **Python Modules**:
  - `data_ingestion.py`: Automated historical AMFI data fetcher.
  - `clean_and_load.py`: ETL script for schema normalization, deduplication, and loading into SQLite.
  - `live_nav_fetch.py`: Daily API script for live NAV polling.
  - `build_eda.py` & `EDA_Analysis.ipynb`: Exploratory data analysis scripts.
  - `build_advanced.py` & `Advanced_Analytics.ipynb`: Quantitative risk metrics engine.
  - `run_performance_analytics.py`: Master analytics execution script.
  - `recommender.py`: Automated mutual fund recommendation algorithm.
  - `inspect_db.py`: Database table inspector using sqlite3 and pandas.

---

## 🔄 6. ETL Workflow

1. **Extract**: `data_ingestion.py` pulls historical NAVs, while `live_nav_fetch.py` polls live NAV feeds.
2. **Transform**: `clean_and_load.py` fills missing values, enforces ISO-8601 dates (`YYYY-MM-DD`), caps outlier NAV spikes, and categorizes Direct vs Regular plans.
3. **Load**: Populates normalized tables in `data/bluestock_mf.db`.
4. **Verify**: `inspect_db.py` queries `sqlite_master` and runs `PRAGMA table_info()` to validate schemas.

---

## 🗄️ 7. Database Architecture (`inspect_db.py`)

As verified by `inspect_db.py` in VS Code screenshot:

```python
import sqlite3
import pandas as pd

DB_PATH = "data/bluestock_mf.db"
conn = sqlite3.connect(DB_PATH)

tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn)
for table in tables["name"]:
    columns = pd.read_sql(f'PRAGMA table_info("{table}")', conn)
```

**Key Database Tables**:
- `scheme_master`: Metadata linking `scheme_code` (PK), `scheme_name`, `amc_name`, `category`, `sub_category`, `plan_type` (Direct/Regular), `ter_pct`.
- `nav_history`: Time-series mapping `scheme_code` (FK), `nav_date`, `nav_value`, and `daily_return`.
- `benchmark_index`: Daily closing values and returns for Nifty 50, BSE Sensex, and Nifty Midcap 150.

---

## 📈 8. Power BI Dashboard Specifications (5 Interactive Pages)

The Power BI report `dashboard/bluestock_mf_dashboard.pbix` features 5 fully interactive analytical pages verified directly from your project screenshots:

### Page 1: Industry Overview
- **Key Performance Indicators**:
  - **Total AUM**: ₹62.74 Lakh Cr
  - **Latest SIP Inflow**: ₹31K Cr
  - **Total Schemes**: 34
- **Fund House AUM Rankings (`Total AUM (Cr) by fund_house`)**:
  1. **SBI Mutual Fund**: ₹1,250K Cr
  2. **ICICI Prudential MF**: ₹1,074K Cr
  3. **HDFC Mutual Fund**: ₹930K Cr
  4. **Nippon India MF**: ₹700K Cr
  5. **Kotak Mahindra MF**: ₹580K Cr
  6. **Aditya Birla Sun Life MF**: ₹460K Cr
  7. **UTI Mutual Fund**: ₹410K Cr
  8. **Axis Mutual Fund**: ₹350K Cr
  9. **Mirae Asset MF**: ₹290K Cr
  10. **DSP Mutual Fund**: ₹230K Cr
- **AUM Trend (Lakh Cr)**: Longitudinal baseline tracking across 2022–2025 at ₹392 Lakh Cr.
- **Interactive Slicers**: Fund House multi-select, Plan filter (Direct vs. Regular), Category filter (Debt vs. Equity).

### Page 2: Fund Performance
- **Key Performance Indicators**:
  - **Average 3Y Return**: 14.09%
  - **Average Sharpe Ratio**: 1.36
  - **Average Risk (Volatility)**: 14.96%
- **Scheme Returns Grid**:
  - *ABSL Frontline Equity Fund (Regular - Growth)*: 1Y Return = 14.82%, 3Y Return = 13.78%
  - *ABSL Liquid Fund (Regular - Growth)*: 1Y Return = 6.18%, 3Y Return = 5.14%
  - Sample Total 1Y Return Sum = 575.04%, 3Y Return Sum = 563.56%
- **Average NAV Growth Curve**: Time-series trajectory climbing from NAV 200 (2022) to 350+ (2026).
- **Risk-Return Scatter Matrix**:
  - Evaluates 3Y Return % vs. Annualized Volatility % vs. AUM (Cr) bubble size.
  - Color-coded by Risk Grade (High, Low, Moderate, Moderately High, Very High).
  - Highlights top funds: Kotak Emerging Equity Fund, DSP Top 100 Equity Fund, Mirae Asset Emerging Bluechip Fund, ICICI Pru Bluechip Fund.

### Page 3: Investor Analytics
- **Key Performance Indicators**:
  - **Transaction Amount**: ₹352.16 Cr
  - **Total Transactions**: 33K
  - **Total Investors**: 5K
- **Transaction Type Breakdown (Donut Chart)**:
  - **Lumpsum**: 58.49%
  - **Redemption**: 35.34%
  - **SIP**: 6.17%
- **Geographic & Demographic Insights**:
  - Interactive India Map displaying Transaction Amount (Cr) & Total Investors by state.
  - Top transaction volume states: Punjab, Tamil Nadu, Madhya Pradesh, Rajasthan.
  - Average SIP Amount across Age Groups: Consistent ~₹10K across 18–25, 26–35, 36–45, 46–55, and 56+ age groups.

### Page 4: SIP & Market Trends
- **Key Performance Indicators**:
  - **Latest SIP Inflow**: ₹31K Cr
  - **Active SIP Accounts**: 345.10 Cr
  - **SIP AUM**: ₹414.34 Lakh Cr
- **Category Net Inflows (FY25 Cr)**:
  - Liquid (~0.4M Cr), Sectoral/Thematic (~0.15M Cr), Flexi Cap (~0.12M Cr), Large & Mid Cap (~0.10M Cr).
- **Monthly SIP Inflow vs. Nifty 50 Close**: Combo chart tracking monthly SIP volume bars alongside Nifty 50 month-end closing benchmark line (~20K).
- **Category Inflow Matrix**: Comprehensive monthly breakdown across 12 asset classes (Total Monthly Inflow Volume: 932,239).

### Page 5: Fund NAV Details
- **Interactive Controls**: AMFI Code range slider (100016 – 149324), Scheme Name, Fund House, Date.
- **NAV Trajectory**: Historical NAV rising from 207 (2022) -> 233 (2023) -> 270.92 (March 28, 2024) -> 358 (2026).
- **Stock Holdings & Sector Weight Allocations**:
  - Wipro Ltd (IT): 134.84% weight sum
  - Infosys Ltd (IT): 128.78%
  - Titan Company Ltd (Consumer Goods): 127.61%
  - Sun Pharmaceutical Industries (Pharma): 118.80%
  - Reliance Industries Ltd (Energy): 117.91%
  - Tata Motors Ltd (Automobile): 114.68%
  - Power Grid Corporation (Utilities): 110.39%
  - Mahindra & Mahindra Ltd (Automobile): 110.29%
  - UltraTech Cement Ltd (Cement): 105.03%
  - Nestle India Ltd (FMCG): 103.32%
  - State Bank of India (Banking): 100.78%
  - IndusInd Bank Ltd (Banking): 99.58%
  - Kotak Mahindra Bank (Banking): 90.92%
  - Total Portfolio Sector Weight Sum: 3,399.99%

---

## 🏃 9. Instructions to Run the Project

### Prerequisites
- Python 3.12+ installed
- SQLite3 CLI (optional)
- Power BI Desktop (Windows)

### Execution Steps
1. Navigate to project repository directory:
   ```bash
   cd mutual-fund-analytics
   ```

2. Activate virtual environment:
   ```bash
   source venv/bin/activate
   ```

3. Install requirements and run data pipeline:
   ```bash
   python data_ingestion.py
   python live_nav_fetch.py
   python clean_and_load.py
   python inspect_db.py
   ```

4. Run performance analytics and recommender:
   ```bash
   python build_eda.py
   python build_advanced.py
   python run_performance_analytics.py
   python recommender.py
   ```

5. Open Jupyter Notebooks for visual inspection:
   ```bash
   jupyter notebook EDA_Analysis.ipynb
   ```

---

## 📊 10. Instructions to Open Power BI Dashboard

1. Launch **Microsoft Power BI Desktop**.
2. Select **File -> Open report**.
3. Browse to `dashboard/bluestock_mf_dashboard.pbix` inside the repository.
4. Verify the SQLite database connection points to `data/bluestock_mf.db`.

---

## 📂 11. Repository Structure

```
mutual-fund-analytics/
├── __pycache__/                  # Python bytecode cache
├── dashboard/                    # Power BI Dashboard directory
│   └── bluestock_mf_dashboard.pbix # 5-Page Power BI report workbook (1.6 MB)
├── data/                         # SQLite DB & raw datasets
│   └── bluestock_mf.db           # Relational SQLite database
├── notebooks/                    # Jupyter analysis notebooks
├── outputs/                      # Analytical CSV/Parquet outputs
├── reports/                      # Summary data reports
├── sql/                          # SQL schema creation scripts
├── venv/                         # Virtual environment
├── .gitignore                    # Git ignore rules
├── Advanced_Analytics.ipynb      # Advanced risk model notebook
├── build_advanced.py             # Risk metric engine
├── build_eda.py                  # Statistical EDA generation script
├── clean_and_load.py             # ETL pipeline script
├── data_ingestion.py             # Raw data fetcher script
├── EDA_Analysis.ipynb            # Visual EDA notebook
├── inspect_db.py                 # SQLite database inspector script
├── live_nav_fetch.py             # Daily live NAV polling API script
├── README.md                     # Project documentation
├── recommender.py                # Mutual fund selection algorithm
├── requirements.txt              # Project package requirements
├── run_performance_analytics.py  # Master pipeline runner
└── Deliverables/                 # Final capstone submission deliverables
    ├── Final_Report.pdf
    ├── Bluestock_MF_Presentation.pptx
    ├── README.md
    └── Final_Self_Review_Checklist.md
```

---

## ⚠️ 12. Project Limitations

- **Static Historical Scope**: Historical NAV time-series depend on dataset acquisition periods.
- **Survivorship Bias**: Closed or merged schemes prior to dataset extraction are omitted.
- **Risk-Free Rate Benchmark**: A constant 6.5% risk-free rate assumption was applied for Sharpe and Sortino ratio calculations.

---

## 🔮 13. Future Scope

- **Real-Time Automated Data Pipeline**: Deploying Airflow DAGs for automated daily SQLite updates.
- **Machine Learning Optimization**: Implementing Markowitz Efficient Frontier portfolio weighting.
- **Web Dashboard Deployment**: Converting Power BI reports into an interactive FastAPI / Streamlit web platform.

---

## 👤 14. Author & Maintainer Information

- **Author**: Machapatrisrijan
- **GitHub Repository**: Machapatrisrijan/mutual-fund-analytics
- **Google Drive Mirror**: mutual-fund-analytics
- **Project**: Bluestock Mutual Fund Analytics Capstone Project
