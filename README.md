# Bluestock Mutual Fund Analytics Capstone Project

An end-to-end financial data engineering, quantitative risk analytics, and business intelligence platform for Indian mutual fund evaluation.

---

## 📌 1. Project Overview

The **Bluestock Mutual Fund Analytics** project establishes an automated pipeline to ingest, clean, store, analyze, and visualize mutual fund datasets. By combining Python data automation (`Pandas`, `NumPy`, `SciPy`), relational `SQLite` database persistence, and Microsoft `Power BI` interactive dashboards, the platform empowers retail investors and financial analysts to evaluate fund performance through risk-adjusted metrics, cost structures, and market trends.

---

## 🎯 2. Problem Statement

Mutual fund investment decisions are frequently hindered by:
1. **Data Fragmentation**: NAV series, scheme master details, expense ratios, and market benchmark indices reside in disconnected data portals.
2. **Expense Ratio Opacity**: Retail investors often overlook the 0.75%–1.50% annual wealth drag caused by broker commissions in Regular mutual fund plans compared to Direct plans.
3. **Overreliance on Raw CAGR**: Evaluating funds strictly by historical returns without considering Alpha (excess return), Beta (volatility), Sharpe Ratio (total risk efficiency), or Sortino Ratio (downside risk protection) exposes portfolios to uncompensated risk.

---

## 🚀 3. Project Objectives

The project accomplishes 8 core technical objectives:
1. **Automated Data Ingestion**: Ingest historical scheme master data and daily NAV series (`data_ingestion.py`).
2. **Scalable ETL & Database Persistence**: Clean, normalize, and load relational schemas into SQLite (`clean_and_load.py`, `sql/`).
3. **Real-Time Live NAV Integration**: Automate daily NAV retrieval via live API polling (`live_nav_fetch.py`).
4. **Statistical Exploratory Data Analysis (EDA)**: Conduct category distribution, AMC concentration, and TER analysis (`build_eda.py`, `EDA_Analysis.ipynb`).
5. **Advanced Risk-Adjusted Analytics**: Compute CAGR, Alpha (α), Beta (β), Sharpe Ratio, Sortino Ratio, Volatility, and Maximum Drawdown (`build_advanced.py`, `run_performance_analytics.py`).
6. **Mutual Fund Recommendation Engine**: Develop quantitative selection rules to recommend top-tier funds (`recommender.py`, `Advanced_Analytics.ipynb`).
7. **Interactive Power BI Dashboard**: Build a 4-page interactive dashboard (`bluestock_mf_dashboard.pbix`).
8. **Relational Database Inspection**: Provide database verification and diagnostic utilities (`inspect_db.py`).

---

## 🛠️ 4. Technologies Used

- **Programming Language**: Python 3.12 (Pandas, NumPy, SciPy, Matplotlib)
- **Database & Storage**: SQLite 3, Relational SQL Schemas (`sql/`)
- **Interactive Analytics**: Jupyter Notebooks (`.ipynb`)
- **Business Intelligence**: Microsoft Power BI Desktop (`.pbix`)
- **Environment & Versioning**: Dependencies & Requirements (`requirements.txt`)

---

## 📊 5. Dataset Descriptions

- **Historical Scheme Master (`data/`)**: Contains scheme codes, scheme names, AMC names, asset category (Equity, Debt, Hybrid, Solution-Oriented), sub-category, plan type (Direct vs Regular), and option (Growth vs IDCW). *(Note: Exact scheme count dependent on local ingestion files).*
- **Daily NAV Time Series**: Historical Net Asset Value time series for all tracked schemes.
- **Benchmark Indices Series**: Historical benchmark price series (Nifty 50, BSE Sensex, Nifty Midcap 150) used for Alpha and Beta regression calculations.
- **SQLite Database (`sql/` / SQLite)**: Relational store mapping `scheme_master` tables to daily `nav_history` tables via primary and foreign key constraints.

---

## 🔄 6. ETL Workflow

```
[ Data Ingestion ] ──> [ Data Cleaning & Transformation ] ──> [ SQLite Loading ] ──> [ Performance Analytics ] ──> [ Power BI ]
   data_ingestion.py        clean_and_load.py                     sql/ setup             run_performance_analytics.py    bluestock_mf_dashboard.pbix
   live_nav_fetch.py        Null Handling & Deduplication         SQLite DB              recommender.py
```

1. **Extract**: `data_ingestion.py` extracts raw files into `data/`, while `live_nav_fetch.py` fetches live NAV feeds.
2. **Transform**: `clean_and_load.py` removes null values, formats dates into ISO-8601 (`YYYY-MM-DD`), caps outlier NAV spikes, and flags Direct vs Regular plans.
3. **Load**: Normalized DataFrames populate relational tables in SQLite.
4. **Verify**: `inspect_db.py` validates database primary key uniqueness and query speed.

---

## 🗄️ 7. Database Description

The SQLite database structure includes:
- `scheme_master`: `scheme_code` (PK), `scheme_name`, `amc_name`, `category`, `sub_category`, `plan_type`, `ter_pct`.
- `nav_history`: `id` (PK), `scheme_code` (FK), `nav_date`, `nav_value`, `daily_return`.
- `benchmark_index`: `date` (PK), `index_name`, `closing_price`, `daily_return`.

---

## 📈 8. EDA Summary

- **Category Composition**: Equity schemes dominate total AUM, followed by Hybrid, Debt, and Passive ETF schemes.
- **Expense Ratio Advantage**: Direct plans offer a 0.75%–1.50% lower Total Expense Ratio (TER) than Regular plans, producing substantial long-term wealth compounding benefits.
- **AMC Concentration**: The top 10 AMCs control over 55% of retail Equity AUM.

---

## 💻 9. Power BI Dashboard Details (`bluestock_mf_dashboard.pbix`)

The interactive Power BI workbook features 4 core pages:
1. **Industry Overview & AMC Market Share**: High-level KPIs (Total AUM, Scheme Count, AMC Share).
2. **Fund Performance Analysis**: Interactive filtering of CAGR returns, Alpha, and Beta rankings.
3. **Investor Risk Analytics**: Scatter plots comparing Sharpe Ratio, Sortino Ratio, and Max Drawdown risk.
4. **SIP Growth & Market Trends**: Interactive SIP investment compounding projections and NAV momentum charts.

---

## 🏃 10. Instructions to Run the Project

### Prerequisites
- Python 3.12+ installed
- SQLite3 CLI installed (optional)
- Power BI Desktop installed (Windows)

### Execution Steps
1. **Navigate to Repository Directory**:
   ```bash
   cd mutual-fund-analytics
   ```

2. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Data Ingestion & Live NAV Fetching**:
   ```bash
   python data_ingestion.py
   python live_nav_fetch.py
   ```

4. **Execute ETL & Database Population**:
   ```bash
   python clean_and_load.py
   python inspect_db.py
   ```

5. **Run Exploratory & Advanced Performance Analytics**:
   ```bash
   python build_eda.py
   python build_advanced.py
   python run_performance_analytics.py
   python recommender.py
   ```

6. **Launch Jupyter Notebooks for Deep Analysis**:
   ```bash
   jupyter notebook EDA_Analysis.ipynb
   jupyter notebook Advanced_Analytics.ipynb
   ```

---

## 📊 11. Instructions to Open Power BI Dashboard

1. Launch **Microsoft Power BI Desktop**.
2. Click **File -> Open report**.
3. Browse to the repository root directory and select `bluestock_mf_dashboard.pbix`.
4. If prompted for data source updates, verify the SQLite DB path or refresh the data model connections.

---

## 📂 12. Repository Structure

```
mutual-fund-analytics/
├── data/                         # Raw ingested dataset CSVs/JSONs
├── outputs/                      # Processed analytical outputs & Parquet exports
├── reports/                      # Summary analytical reports
├── sql/                          # SQL schema definitions & SQLite setup scripts
├── __pycache__/                  # Compiled Python bytecode cache
├── data_ingestion.py             # Script to extract historical fund data
├── clean_and_load.py             # ETL script to clean and load data into SQLite
├── live_nav_fetch.py             # Script to fetch daily live NAV feeds
├── build_eda.py                  # Script to build EDA statistical metrics
├── build_advanced.py             # Script to compute advanced risk/return metrics
├── run_performance_analytics.py  # Script to execute performance analytics pipeline
├── recommender.py                # Mutual fund recommendation logic
├── inspect_db.py                 # Database inspection & verification tool
├── EDA_Analysis.ipynb            # Jupyter notebook for visual EDA
├── Advanced_Analytics.ipynb      # Jupyter notebook for advanced risk modeling
├── bluestock_mf_dashboard.pbix   # Power BI interactive dashboard file
├── requirements.txt              # Python package requirements
└── Deliverables/                 # Final capstone submission deliverables
```

---

## ⚠️ 13. Project Limitations

- **Static Dataset Ingestion**: Analysis depends on imported static historical records and public API availability.
- **Survivorship Bias**: Funds liquidated or merged prior to dataset acquisition are excluded.
- **Constant Risk-Free Rate**: A fixed 6.5% risk-free rate assumption was utilized for Sharpe ratio calculations rather than dynamic yield curves.

---

## 🔮 14. Future Scope

- **Machine Learning Portfolio Optimization**: Integrating Markowitz Efficient Frontier optimization.
- **Cloud Ingestion Pipeline**: Deploying SQLite schemas to AWS PostgreSQL with Apache Airflow.
- **Web BI Application**: Developing a Streamlit or FastAPI web dashboard.

---

## 👤 15. Author Information

- **Author**: Machapatrisrijan
- **Repository Owner**: Machapatrisrijan (mutual-fund-analytics)
- **Project**: Bluestock Mutual Fund Analytics Capstone Project
