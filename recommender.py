from pathlib import Path
import sqlite3
import pandas as pd

BASE = Path(__file__).resolve().parent
DB = BASE / "data" / "bluestock_mf.db"


def recommend(risk_appetite, top_n=3):
    """Rank schemes in the selected risk grade by historical Sharpe ratio."""
    if not DB.exists():
        raise FileNotFoundError(f"Database not found: {DB}")
    conn = sqlite3.connect(DB)
    try:
        df = pd.read_sql_query(
            'SELECT scheme_name, fund_house, risk_grade, sharpe_ratio, '
            'return_3yr_pct, return_5yr_pct FROM "07_scheme_performance"', conn
        )
    finally:
        conn.close()
    df["risk_grade_clean"] = df["risk_grade"].astype(str).str.strip().str.lower()
    df["sharpe_ratio"] = pd.to_numeric(df["sharpe_ratio"], errors="coerce")
    mapping = {"low": ["low"], "moderate": ["moderate"], "high": ["high", "very high"]}
    appetite = risk_appetite.strip().lower()
    if appetite not in mapping:
        raise ValueError("Choose Low, Moderate, or High.")
    result = df[df["risk_grade_clean"].isin(mapping[appetite])].dropna(subset=["sharpe_ratio"])
    result = result.sort_values("sharpe_ratio", ascending=False).head(top_n)
    if result.empty:
        print(f"No funds found for {risk_appetite} risk appetite.")
        return result
    result = result.rename(columns={
        "scheme_name": "Fund Name", "fund_house": "Fund House",
        "risk_grade": "Risk Grade", "sharpe_ratio": "Sharpe Ratio",
        "return_3yr_pct": "3Y Return (%)", "return_5yr_pct": "5Y Return (%)"
    })
    print(f"\nTOP {len(result)} FUNDS FOR {risk_appetite.upper()} RISK APPETITE")
    print(result[[c for c in ["Fund Name", "Fund House", "Risk Grade", "Sharpe Ratio", "3Y Return (%)", "5Y Return (%)"] if c in result.columns]].to_string(index=False))
    print("\nHistorical screening only; this is not a guarantee of future returns.")
    return result


if __name__ == "__main__":
    print("Select risk appetite: 1. Low  2. Moderate  3. High")
    choice = input("Enter 1, 2, or 3: ").strip()
    choices = {"1": "Low", "2": "Moderate", "3": "High"}
    if choice not in choices:
        print("Invalid selection. Run again and enter 1, 2, or 3.")
    else:
        recommend(choices[choice])
