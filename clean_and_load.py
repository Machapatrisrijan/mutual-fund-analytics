from pathlib import Path
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path("bluestock_mf.db")
engine = create_engine(f"sqlite:///{DB_PATH}")


def clean_nav_history(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["amfi_code", "date"])

    # Remove exact duplicates first
    df = df.drop_duplicates(subset=["amfi_code", "date"], keep="last")
    df = df.sort_values(["amfi_code", "date"]).reset_index(drop=True)

    # Forward-fill missing NAV across weekends/holidays per fund
    df["nav"] = df.groupby("amfi_code")["nav"].ffill()

    # Validate NAV > 0
    invalid_nav = df[df["nav"].isna() | (df["nav"] <= 0)]
    if not invalid_nav.empty:
        print(f"[WARN] nav_history: dropping {len(invalid_nav)} invalid NAV rows")
        df = df[df["nav"] > 0]

    return df


def clean_investor_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["transaction_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df["amount"] = pd.to_numeric(df["amount_inr"], errors="coerce")

    type_map = {
        "sip": "SIP",
        "systematic investment plan": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "redemption": "Redemption",
        "redeem": "Redemption",
    }
    df["transaction_type"] = (
        df["transaction_type"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(type_map)
    )

    valid_kyc = {"VERIFIED", "PENDING", "REJECTED", "EXPIRED"}
    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.upper()
    df.loc[~df["kyc_status"].isin(valid_kyc), "kyc_status"] = "UNKNOWN"

    df = df.dropna(subset=["date", "transaction_type"])
    df = df[df["amount"] > 0].drop_duplicates().reset_index(drop=True)
    return df


def clean_scheme_performance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    return_cols = [c for c in df.columns if "return" in c.lower()]
    for col in return_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["expense_ratio"] = pd.to_numeric(df["expense_ratio_pct"], errors="coerce")
    df["expense_ratio_flag"] = np.where(
        df["expense_ratio"].between(0.1, 2.5, inclusive="both"),
        "OK",
        "OUT_OF_RANGE",
    )

    # Flag extreme return anomalies (e.g., outside -90% to +300%)
    anomaly_mask = pd.Series(False, index=df.index)
    for col in return_cols:
        anomaly_mask = anomaly_mask | (df[col] < -90) | (df[col] > 300)
    df["return_anomaly_flag"] = np.where(anomaly_mask, "ANOMALY", "NORMAL")

    return df.drop_duplicates().reset_index(drop=True)


def main():
    # 1. Clean the three mandatory datasets
    nav_df = clean_nav_history(pd.read_csv(RAW_DIR / "02_nav_history.csv"))
    tx_df = clean_investor_transactions(pd.read_csv(RAW_DIR / "08_investor_transactions.csv"))
    perf_df = clean_scheme_performance(pd.read_csv(RAW_DIR / "07_scheme_performance.csv"))

    nav_df.to_csv(PROCESSED_DIR / "nav_history_clean.csv", index=False)
    tx_df.to_csv(PROCESSED_DIR / "investor_transactions_clean.csv", index=False)
    perf_df.to_csv(PROCESSED_DIR / "scheme_performance_clean.csv", index=False)

    # 2. Process remaining raw CSVs so you have 10 cleaned CSVs in data/processed/
    processed_files = {
        "nav_history": nav_df,
        "investor_transactions": tx_df,
        "scheme_performance": perf_df,
    }

    for csv_path in sorted(RAW_DIR.glob("*.csv")):
        stem = csv_path.stem
        if stem in processed_files:
            continue
        df_other = pd.read_csv(csv_path).drop_duplicates().reset_index(drop=True)
        out_path = PROCESSED_DIR / f"{stem}_clean.csv"
        df_other.to_csv(out_path, index=False)
        processed_files[stem] = df_other

    # 3. Load into SQLite & verify row counts
    for table_name, df in processed_files.items():
        df.to_sql(table_name, engine, if_exists="replace", index=False)
        with engine.connect() as conn:
            db_count = conn.execute(text(f'SELECT COUNT(*) FROM "{table_name}"')).scalar()
        print(f"{table_name}: CSV={len(df)} | SQLite={db_count}")


if __name__ == "__main__":
    main()
