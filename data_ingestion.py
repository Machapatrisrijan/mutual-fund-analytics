import os
import glob
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)


def inspect_all_datasets():
    csv_files = sorted(glob.glob(os.path.join(RAW_DATA_DIR, "*.csv")))
    
    if not csv_files:
        print(f"No CSV files found in {RAW_DATA_DIR}. Please place your 10 CSV files there.")
        return {}

    datasets = {}
    summary_lines = ["=== DAY 1 DATA QUALITY & INGESTION SUMMARY ===\n"]

    for file_path in csv_files:
        file_name = os.path.basename(file_path)
        table_name = os.path.splitext(file_name)[0]
        
        print("=" * 60)
        print(f"DATASET: {file_name}")
        print("=" * 60)
        
        df = pd.read_csv(file_path)
        datasets[table_name] = df

        print(f"\nShape: {df.shape}")
        print(f"\nData Types:\n{df.dtypes}")
        print(f"\nFirst 5 Rows:\n{df.head()}\n")

        # Check anomalies (nulls & exact duplicates)
        null_counts = df.isnull().sum()
        nulls_present = null_counts[null_counts > 0].to_dict()
        dup_count = df.duplicated().sum()

        summary_lines.append(f"File: {file_name}")
        summary_lines.append(f"  - Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        summary_lines.append(f"  - Duplicate rows: {dup_count}")
        summary_lines.append(f"  - Columns with missing values: {nulls_present if nulls_present else 'None'}\n")

    return datasets, summary_lines


def explore_and_validate(datasets: dict, summary_lines: list):
    # Find fund_master and nav_history keys flexibly (in case filenames have prefixes)
    fund_master_key = next((k for k in datasets if "fund_master" in k.lower()), None)
    nav_history_key = next((k for k in datasets if "nav_history" in k.lower()), None)

    if fund_master_key:
        fm = datasets[fund_master_key]
        print("=" * 60)
        print("EXPLORING FUND MASTER")
        print("=" * 60)
        
        # Adjust column names below if your CSV uses slightly different casing
        cols_to_inspect = ["fund_house", "category", "sub_category", "risk_grade", "riskometer"]
        for col in cols_to_inspect:
            if col in fm.columns:
                unique_vals = fm[col].dropna().unique()
                print(f"\nUnique {col} ({len(unique_vals)}): {unique_vals}")
                summary_lines.append(f"Fund Master - Unique {col}: {len(unique_vals)}")

    if fund_master_key and nav_history_key:
        fm = datasets[fund_master_key]
        nh = datasets[nav_history_key]
        
        # Identify the AMFI scheme code column
        code_col_fm = next((c for c in fm.columns if "amfi" in c.lower() or "scheme_code" in c.lower()), None)
        code_col_nh = next((c for c in nh.columns if "amfi" in c.lower() or "scheme_code" in c.lower()), None)

        if code_col_fm and code_col_nh:
            fm_codes = set(fm[code_col_fm].dropna().unique())
            nh_codes = set(nh[code_col_nh].dropna().unique())

            missing_in_nav = fm_codes - nh_codes
            extra_in_nav = nh_codes - fm_codes

            validation_msg = (
                f"\n=== AMFI CODE VALIDATION ===\n"
                f"Total codes in fund_master: {len(fm_codes)}\n"
                f"Total codes in nav_history: {len(nh_codes)}\n"
                f"Codes in fund_master missing from nav_history ({len(missing_in_nav)}): {list(missing_in_nav)[:10]}\n"
                f"Orphan codes in nav_history not in fund_master ({len(extra_in_nav)}): {list(extra_in_nav)[:10]}\n"
            )
            print(validation_msg)
            summary_lines.append(validation_msg)
        else:
            print("\n[Note] Could not auto-detect AMFI code column names. Check column headers in fund_master and nav_history.")

    # Write summary report
    report_path = os.path.join(REPORTS_DIR, "day1_data_quality_summary.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_lines))
    print(f"Data quality summary saved to {report_path}")


if __name__ == "__main__":
    result = inspect_all_datasets()
    if result:
        datasets, summary_lines = result
        explore_and_validate(datasets, summary_lines)
