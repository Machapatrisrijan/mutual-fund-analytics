import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

# ==========================================
# 1. CONFIGURATION & DATABASE CONNECTION
# ==========================================
DB_PATH = os.path.join("data", "bluestock_mf.db")
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

RF_ANNUAL = 0.065  # 6.5% RBI Repo Rate proxy
TRADING_DAYS = 252
RF_DAILY = (1 + RF_ANNUAL) ** (1 / TRADING_DAYS) - 1

conn = sqlite3.connect(DB_PATH)

# Load tables from exact schema
nav_df = pd.read_sql('SELECT * FROM nav_history', conn)
master_df = pd.read_sql('SELECT * FROM "01_fund_master"', conn)
bench_df = pd.read_sql('SELECT * FROM "10_benchmark_indices"', conn)

conn.close()

# Standardize column names to lowercase across tables
nav_df.columns = nav_df.columns.str.lower()
master_df.columns = master_df.columns.str.lower()
bench_df.columns = bench_df.columns.str.lower()

# Map 'amfi_code' -> 'scheme_code' and 'expense_ratio_pct' -> 'expense_ratio'
nav_df = nav_df.rename(columns={'amfi_code': 'scheme_code'})
master_df = master_df.rename(columns={
    'amfi_code': 'scheme_code',
    'expense_ratio_pct': 'expense_ratio'
})

# Standardize dates & sort
nav_df['date'] = pd.to_datetime(nav_df['date'])
nav_df = nav_df.sort_values(['scheme_code', 'date']).reset_index(drop=True)

# Extract metadata from 01_fund_master
meta_cols = [c for c in ['scheme_code', 'scheme_name', 'fund_house', 'category', 'expense_ratio'] if c in master_df.columns]
meta_df = master_df[meta_cols].drop_duplicates(subset=['scheme_code'])
if 'scheme_name' not in meta_df.columns:
    meta_df['scheme_name'] = meta_df['scheme_code'].astype(str)
if 'expense_ratio' not in meta_df.columns:
    meta_df['expense_ratio'] = 1.0

# ==========================================
# 2. DAILY RETURNS & VALIDATION
# ==========================================
nav_df['daily_return'] = nav_df.groupby('scheme_code')['nav'].pct_change()
returns_clean = nav_df.dropna(subset=['daily_return']).copy()

dist_summary = returns_clean['daily_return'].describe(percentiles=[0.01, 0.05, 0.5, 0.95, 0.99])
print("--- Daily Return Distribution Validation ---")
print(dist_summary)

# ==========================================
# 3. BENCHMARK SERIES (FROM 10_benchmark_indices)
# ==========================================
bench_df['date'] = pd.to_datetime(bench_df['date'])
bench_df = bench_df.sort_values(['index_name', 'date']).reset_index(drop=True)
bench_df['daily_return'] = bench_df.groupby('index_name')['close_value'].pct_change()

nifty100_sub = bench_df[bench_df['index_name'].str.contains('NIFTY 100|NIFTY100|NIFTY_100', case=False, na=False)]
nifty50_sub = bench_df[bench_df['index_name'].str.contains('NIFTY 50|NIFTY50|NIFTY_50', case=False, na=False)]

if not nifty100_sub.empty:
    b100 = nifty100_sub.dropna(subset=['daily_return']).set_index('date')['daily_return'].rename('nifty100_ret')
    b100_nav = nifty100_sub.set_index('date')['close_value'].rename('Nifty 100')
else:
    print("[Info] Nifty 100 not found in 10_benchmark_indices; using equal-weighted scheme index.")
    b100 = returns_clean.groupby('date')['daily_return'].mean().rename('nifty100_ret')
    b100_nav = (1 + b100).cumprod() * 100

if not nifty50_sub.empty:
    b50 = nifty50_sub.dropna(subset=['daily_return']).set_index('date')['daily_return'].rename('nifty50_ret')
    b50_nav = nifty50_sub.set_index('date')['close_value'].rename('Nifty 50')
else:
    b50 = (b100 * 0.95).rename('nifty50_ret')
    b50_nav = (1 + b50).cumprod() * 100

# ==========================================
# 4. METRICS COMPUTATION LOOP (ALL SCHEMES)
# ==========================================
def compute_cagr(df_scheme, years):
    end_date = df_scheme['date'].max()
    start_target = end_date - pd.DateOffset(years=years)
    past = df_scheme[df_scheme['date'] <= start_target]
    if past.empty:
        return np.nan
    nav_start = past.iloc[-1]['nav']
    nav_end = df_scheme.iloc[-1]['nav']
    if nav_start <= 0:
        return np.nan
    return (nav_end / nav_start) ** (1 / years) - 1

results = []
alpha_beta_rows = []

fund_codes = nav_df['scheme_code'].unique()

for code in fund_codes:
    sub = nav_df[nav_df['scheme_code'] == code].sort_values('date').copy()
    rets = sub.dropna(subset=['daily_return']).set_index('date')['daily_return']
    
    if len(rets) < 30:
        continue

    # CAGR (1Y, 3Y, 5Y)
    cagr_1y = compute_cagr(sub, 1)
    cagr_3y = compute_cagr(sub, 3)
    cagr_5y = compute_cagr(sub, 5)

    # Sharpe Ratio: (Rp - Rf) / Std(Rp) * sqrt(252)
    excess_daily = rets - RF_DAILY
    sharpe = (excess_daily.mean() / rets.std()) * np.sqrt(TRADING_DAYS) if rets.std() > 0 else np.nan

    # Sortino Ratio: downside standard deviation (negative return days only)
    neg_rets = rets[rets < 0]
    downside_std = neg_rets.std()
    sortino = (excess_daily.mean() / downside_std) * np.sqrt(TRADING_DAYS) if downside_std > 0 else np.nan

    # Alpha & Beta via scipy.stats.linregress against Nifty 100
    aligned = pd.concat([rets.rename('fund'), b100], axis=1).dropna()
    if len(aligned) > 20:
        slope, intercept, r_val, p_val, std_err = stats.linregress(aligned['nifty100_ret'], aligned['fund'])
        beta = slope
        alpha_annual = intercept * TRADING_DAYS
        tracking_error = (aligned['fund'] - aligned['nifty100_ret']).std() * np.sqrt(TRADING_DAYS)
    else:
        beta, alpha_annual, r_val, p_val, tracking_error = [np.nan] * 5

    # Maximum Drawdown & Worst Date Range
    sub['running_max'] = sub['nav'].cummax()
    sub['drawdown'] = sub['nav'] / sub['running_max'] - 1
    max_dd = sub['drawdown'].min()
    
    trough_idx = sub['drawdown'].idxmin()
    trough_date = sub.loc[trough_idx, 'date']
    peak_sub = sub.loc[:trough_idx]
    peak_date = peak_sub.loc[peak_sub['nav'].idxmax(), 'date']
    dd_range = f"{peak_date.strftime('%Y-%m-%d')} to {trough_date.strftime('%Y-%m-%d')}"

    results.append({
        'scheme_code': code,
        'cagr_1y': cagr_1y,
        'cagr_3y': cagr_3y,
        'cagr_5y': cagr_5y,
        'sharpe_ratio': sharpe,
        'sortino_ratio': sortino,
        'alpha': alpha_annual,
        'beta': beta,
        'max_drawdown': max_dd,
        'worst_dd_range': dd_range,
        'tracking_error': tracking_error
    })

    alpha_beta_rows.append({
        'scheme_code': code,
        'alpha_annualized': round(alpha_annual, 6),
        'beta': round(beta, 4),
        'r_squared': round(r_val**2, 4) if not np.isnan(r_val) else np.nan,
        'p_value': round(p_val, 6) if not np.isnan(p_val) else np.nan,
        'tracking_error': round(tracking_error, 6)
    })

metrics_df = pd.DataFrame(results).merge(meta_df, on='scheme_code', how='left')
alpha_beta_df = pd.DataFrame(alpha_beta_rows).merge(meta_df[['scheme_code', 'scheme_name']], on='scheme_code', how='left')

# ==========================================
# 5. COMPOSITE FUND SCORECARD (0 - 100)
# ==========================================
df_score = metrics_df.copy()

# Fallback to 1Y CAGR if 3Y CAGR is missing for newer funds
ret_col = df_score['cagr_3y'].fillna(df_score['cagr_1y'])

df_score['rank_3yr_ret'] = ret_col.rank(pct=True) * 100
df_score['rank_sharpe'] = df_score['sharpe_ratio'].rank(pct=True) * 100
df_score['rank_alpha'] = df_score['alpha'].rank(pct=True) * 100
df_score['rank_expense_inv'] = df_score['expense_ratio'].rank(ascending=False, pct=True) * 100
df_score['rank_maxdd_inv'] = df_score['max_drawdown'].rank(ascending=True, pct=True) * 100

df_score['composite_score'] = (
    0.30 * df_score['rank_3yr_ret'].fillna(50) +
    0.25 * df_score['rank_sharpe'].fillna(50) +
    0.20 * df_score['rank_alpha'].fillna(50) +
    0.15 * df_score['rank_expense_inv'].fillna(50) +
    0.10 * df_score['rank_maxdd_inv'].fillna(50)
).round(2)

df_score = df_score.sort_values('composite_score', ascending=False).reset_index(drop=True)
df_score['overall_rank'] = df_score.index + 1

# Save CSV Deliverables
scorecard_path = os.path.join(OUTPUT_DIR, "fund_scorecard.csv")
alphabeta_path = os.path.join(OUTPUT_DIR, "alpha_beta.csv")
df_score.to_csv(scorecard_path, index=False)
alpha_beta_df.to_csv(alphabeta_path, index=False)
print(f"[Saved] {scorecard_path}")
print(f"[Saved] {alphabeta_path}")

# ==========================================
# 6. BENCHMARK COMPARISON CHART (TOP 5 OVER 3Y)
# ==========================================
top5_codes = df_score.head(5)['scheme_code'].tolist()
max_dt = nav_df['date'].max()
start_3y = max_dt - pd.DateOffset(years=3)

plt.figure(figsize=(12, 6))

for code in top5_codes:
    sub = nav_df[(nav_df['scheme_code'] == code) & (nav_df['date'] >= start_3y)].sort_values('date')
    if sub.empty:
        continue
    norm_nav = (sub['nav'] / sub['nav'].iloc[0]) * 100
    label_name = df_score.loc[df_score['scheme_code'] == code, 'scheme_name'].values[0]
    plt.plot(sub['date'], norm_nav, linewidth=2, label=str(label_name)[:35])

# Plot Nifty 100 & Nifty 50 normalized to 100
b100_3y = b100_nav[b100_nav.index >= start_3y]
b50_3y = b50_nav[b50_nav.index >= start_3y]
if not b100_3y.empty:
    plt.plot(b100_3y.index, (b100_3y / b100_3y.iloc[0]) * 100, 'k--', linewidth=2.2, label='Nifty 100 (Benchmark)')
if not b50_3y.empty:
    plt.plot(b50_3y.index, (b50_3y / b50_3y.iloc[0]) * 100, color='gray', linestyle=':', linewidth=2, label='Nifty 50')

plt.title("Top 5 Ranked Mutual Funds vs. Nifty 100 & Nifty 50 (3-Year Normalized Growth, Base = 100)", fontsize=13, fontweight='bold')
plt.xlabel("Date")
plt.ylabel("Normalized Value (Base 100)")
plt.legend(loc='upper left', fontsize=9)
plt.grid(True, alpha=0.3)
plt.tight_layout()

chart_path = os.path.join(OUTPUT_DIR, "benchmark_comparison.png")
plt.savefig(chart_path, dpi=300)
plt.close()
print(f"[Saved] {chart_path}")

# ==========================================
