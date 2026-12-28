from pathlib import Path
import sqlite3
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

warnings.filterwarnings('ignore', category=FutureWarning)
BASE = Path(__file__).resolve().parent
DB = BASE / 'data' / 'bluestock_mf.db'
OUT = BASE / 'outputs' / 'advanced_analytics'
OUT.mkdir(parents=True, exist_ok=True)


def read_table(conn, name):
    return pd.read_sql_query(f'SELECT * FROM "{name}"', conn)


def date_parse(s, dayfirst=False):
    return pd.to_datetime(s, errors='coerce', dayfirst=dayfirst)


def run_analysis(show_plots=True):
    if not DB.exists():
        raise FileNotFoundError(f'Database not found: {DB}. Keep bluestock_mf.db in the data folder.')

    conn = sqlite3.connect(DB)
    try:
        nav = read_table(conn, '02_nav_history')
        master = read_table(conn, '01_fund_master')
        perf = read_table(conn, '07_scheme_performance')
        tx = read_table(conn, '08_investor_transactions')
        holdings = read_table(conn, '09_portfolio_holdings')
    finally:
        conn.close()

    # Validate the exact columns confirmed in your database inspection.
    required = {
        '02_nav_history': (nav, {'amfi_code', 'date', 'nav'}),
        '01_fund_master': (master, {'Amfi_Code', 'Scheme_Name', 'Fund_House', 'Category'}),
        '07_scheme_performance': (perf, {'amfi_code', 'scheme_name', 'risk_grade', 'sharpe_ratio'}),
        '08_investor_transactions': (tx, {'investor_id', 'transaction_date', 'amfi_code', 'transaction_type', 'amount_inr'}),
        '09_portfolio_holdings': (holdings, {'amfi_code', 'sector', 'weight_pct'}),
    }
    for table_name, (frame, cols) in required.items():
        missing = cols - set(frame.columns)
        if missing:
            raise ValueError(f'{table_name} is missing columns: {sorted(missing)}')

    # Standardize fund metadata.
    master['Amfi_Code'] = pd.to_numeric(master['Amfi_Code'], errors='coerce')
    perf['amfi_code'] = pd.to_numeric(perf['amfi_code'], errors='coerce')
    meta = master.rename(columns={
        'Amfi_Code': 'amfi_code', 'Scheme_Name': 'master_scheme_name',
        'Fund_House': 'master_fund_house', 'Category': 'master_category',
        'Risk_Category': 'master_risk_grade'
    })
    meta = meta[['amfi_code', 'master_scheme_name', 'master_fund_house', 'master_category', 'master_risk_grade']]
    perf_meta = perf[['amfi_code', 'scheme_name', 'fund_house', 'category', 'risk_grade', 'sharpe_ratio']].drop_duplicates('amfi_code')
    meta = meta.merge(perf_meta, on='amfi_code', how='outer')
    meta['scheme_name'] = meta['scheme_name'].fillna(meta['master_scheme_name'])
    meta['fund_house'] = meta['fund_house'].fillna(meta['master_fund_house'])
    meta['category'] = meta['category'].fillna(meta['master_category'])
    meta['risk_grade'] = meta['risk_grade'].fillna(meta['master_risk_grade'])
    meta = meta.drop_duplicates('amfi_code')

    # Prepare NAV and daily returns.
    nav['amfi_code'] = pd.to_numeric(nav['amfi_code'], errors='coerce')
    nav['date'] = date_parse(nav['date'])
    nav['nav'] = pd.to_numeric(nav['nav'], errors='coerce')
    nav = nav.dropna(subset=['amfi_code', 'date', 'nav'])
    nav = nav[nav['nav'] > 0].sort_values(['amfi_code', 'date'])
    nav = nav.drop_duplicates(['amfi_code', 'date'], keep='last')
    nav = nav.merge(meta[['amfi_code', 'scheme_name', 'fund_house', 'category']], on='amfi_code', how='left')
    nav['scheme_name'] = nav['scheme_name'].fillna(nav['amfi_code'].astype(int).astype(str))
    nav['daily_return'] = nav.groupby('amfi_code')['nav'].pct_change()
    nav['daily_return'] = nav['daily_return'].replace([np.inf, -np.inf], np.nan)

    # TASK 1 — Historical VaR and CVaR (5th percentile / worst 5% tail).
    risk_rows = []
    for code, grp in nav.groupby('amfi_code'):
        r = grp['daily_return'].dropna()
        if len(r) < 20:
            continue
        var = r.quantile(0.05)
        tail = r[r <= var]
        cvar = tail.mean()
        first = grp.iloc[0]
        risk_rows.append({
            'amfi_code': int(code), 'scheme_name': first['scheme_name'],
            'fund_house': first.get('fund_house'), 'category': first.get('category'),
            'observations': len(r), 'VaR_95_daily_threshold_pct': var * 100,
            'CVaR_95_daily_threshold_pct': cvar * 100,
            'VaR_95_daily_loss_pct': -var * 100,
            'CVaR_95_daily_loss_pct': -cvar * 100
        })
    var_report = pd.DataFrame(risk_rows)
    if var_report.empty:
        raise ValueError('No funds have at least 20 valid daily NAV returns.')
    var_report = var_report.sort_values('VaR_95_daily_loss_pct', ascending=False)
    var_report.to_csv(OUT / 'var_cvar_report.csv', index=False)
    print(f'\nTASK 1: VaR/CVaR calculated for {len(var_report)} schemes')
    print(var_report.head(10).to_string(index=False))

    # TASK 2 — Rolling 90-trading-day Sharpe, zero risk-free rate.
    nav = nav.sort_values(['amfi_code', 'date']).copy()
    nav['roll_mean_90'] = nav.groupby('amfi_code')['daily_return'].transform(lambda x: x.rolling(90, min_periods=90).mean())
    nav['roll_std_90'] = nav.groupby('amfi_code')['daily_return'].transform(lambda x: x.rolling(90, min_periods=90).std())
    nav['rolling_sharpe_90'] = nav['roll_mean_90'].div(nav['roll_std_90'].replace(0, np.nan)) * np.sqrt(252)
    latest = (nav.dropna(subset=['rolling_sharpe_90']).sort_values('date')
              .groupby('amfi_code', as_index=False).tail(1)
              .sort_values('rolling_sharpe_90', ascending=False))
    selected = latest.head(5)['amfi_code'].tolist()
    if len(selected) < 5:
        fallback = perf.copy()
        fallback['sharpe_ratio'] = pd.to_numeric(fallback['sharpe_ratio'], errors='coerce')
        for code in fallback[fallback['amfi_code'].isin(nav['amfi_code'].unique())].sort_values('sharpe_ratio', ascending=False)['amfi_code']:
            if code not in selected:
                selected.append(code)
            if len(selected) >= 5:
                break
    plot_df = nav[nav['amfi_code'].isin(selected)].dropna(subset=['rolling_sharpe_90'])
    plt.figure(figsize=(14, 7))
    if not plot_df.empty:
        sns.lineplot(data=plot_df, x='date', y='rolling_sharpe_90', hue='scheme_name', linewidth=1.7)
        plt.axhline(0, color='black', linestyle='--', linewidth=0.8)
        plt.legend(title='Fund', bbox_to_anchor=(1.02, 1), loc='upper left')
    else:
        plt.text(0.5, 0.5, 'Insufficient data for 90-day rolling Sharpe', ha='center', va='center')
        plt.axis('off')
    plt.title('90-Trading-Day Rolling Sharpe Ratio — Five Key Funds', fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Annualized Rolling Sharpe Ratio (zero risk-free rate)')
    plt.tight_layout()
    chart_path = OUT / 'rolling_sharpe_chart.png'
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    if show_plots:
        plt.show()
    plt.close()
    print(f'\nTASK 2: Chart saved to {chart_path}')

    # Prepare investor transactions. The inspected source uses dd-mm-yyyy dates.
    tx['investor_id'] = tx['investor_id'].astype(str).str.strip()
    tx['amfi_code'] = pd.to_numeric(tx['amfi_code'], errors='coerce')
    tx['amount_inr'] = pd.to_numeric(tx['amount_inr'], errors='coerce')
    tx['transaction_date'] = date_parse(tx['transaction_date'], dayfirst=True)
    tx['transaction_type'] = tx['transaction_type'].astype(str).str.strip()
    tx = tx.dropna(subset=['investor_id', 'transaction_date'])
    first_dates = tx.groupby('investor_id')['transaction_date'].min().rename('first_transaction_date')
    tx = tx.join(first_dates, on='investor_id')
    tx['cohort_year'] = tx['first_transaction_date'].dt.year
    sip = tx[tx['transaction_type'].str.contains('SIP', case=False, na=False)].copy()
    sip = sip.dropna(subset=['amount_inr'])
    code_names = meta.set_index('amfi_code')['scheme_name'].to_dict()

    # TASK 3 — Cohort by first-ever transaction year; investment metrics from SIPs.
    if not sip.empty:
        cohorts = sip.groupby('cohort_year').agg(
            investor_count=('investor_id', 'nunique'),
            avg_sip_amount_inr=('amount_inr', 'mean'),
            total_sip_invested_inr=('amount_inr', 'sum'),
            sip_transaction_count=('investor_id', 'size')
        ).reset_index()
        top_fund = (sip.dropna(subset=['amfi_code']).groupby(['cohort_year', 'amfi_code']).size()
                    .rename('sip_count').reset_index()
                    .sort_values(['cohort_year', 'sip_count'], ascending=[True, False])
                    .drop_duplicates('cohort_year'))
        top_fund['top_fund_preference'] = top_fund['amfi_code'].map(code_names)
        cohorts = cohorts.merge(top_fund[['cohort_year', 'top_fund_preference', 'sip_count']], on='cohort_year', how='left')
    else:
        cohorts = pd.DataFrame(columns=['cohort_year', 'investor_count', 'avg_sip_amount_inr', 'total_sip_invested_inr', 'sip_transaction_count', 'top_fund_preference', 'sip_count'])
    cohorts.to_csv(OUT / 'investor_cohort_report.csv', index=False)
    print('\nTASK 3: Investor cohort report')
    print(cohorts.to_string(index=False) if not cohorts.empty else 'No SIP transactions found.')

    # TASK 4 — SIP continuity: at least six distinct SIP dates; average gap >35 days = At-Risk.
    continuity_rows = []
    if not sip.empty:
        for investor, grp in sip.groupby('investor_id'):
            if len(grp) < 6:
                continue
            dates = grp['transaction_date'].drop_duplicates().sort_values()
            gaps = dates.diff().dt.days.dropna()
            if gaps.empty:
                continue
            avg_gap = float(gaps.mean())
            continuity_rows.append({
                'investor_id': investor, 'sip_transaction_count': len(grp),
                'distinct_sip_dates': len(dates), 'average_gap_days': avg_gap, 'maximum_gap_days': int(gaps.max()),
                'continuity_status': 'At-Risk' if avg_gap > 35 else 'Regular'
            })
    continuity = pd.DataFrame(continuity_rows)
    continuity.to_csv(OUT / 'sip_continuity_report.csv', index=False)
    eligible = len(continuity)
    at_risk = int((continuity['continuity_status'] == 'At-Risk').sum()) if eligible else 0
    regular = eligible - at_risk
    continuity_rate = regular / eligible * 100 if eligible else np.nan
    risk_rate = at_risk / eligible * 100 if eligible else np.nan
    print('\nTASK 4: SIP continuity')
    print(f'Eligible investors: {eligible:,} | Regular: {regular:,} | At-Risk: {at_risk:,}')
    print(f'Continuity rate: {continuity_rate:.2f}%' if eligible else 'Continuity rate unavailable: no eligible investors.')

    # TASK 5 — Prepare companion recommender.py using the existing risk_grade and Sharpe fields.
    rec = perf.copy()
    rec['sharpe_ratio'] = pd.to_numeric(rec['sharpe_ratio'], errors='coerce')
    rec = rec.dropna(subset=['scheme_name', 'risk_grade', 'sharpe_ratio'])
    rec[['scheme_name', 'fund_house', 'risk_grade', 'sharpe_ratio', 'return_3yr_pct', 'return_5yr_pct']].to_csv(OUT / 'recommender_fund_data.csv', index=False)
    print('\nTASK 5: Recommender data prepared from 07_scheme_performance.')

    # TASK 6 — Sector HHI. Aggregate stock weights to sector, normalize, sum squared shares.
    h = holdings.copy()
    h['amfi_code'] = pd.to_numeric(h['amfi_code'], errors='coerce')
    h['weight_pct'] = pd.to_numeric(h['weight_pct'], errors='coerce')
    if 'portfolio_date' in h.columns:
        h['portfolio_date'] = date_parse(h['portfolio_date'])
        latest_dates = h.groupby('amfi_code')['portfolio_date'].transform('max')
        h = h[h['portfolio_date'].eq(latest_dates)]
    h = h.dropna(subset=['amfi_code', 'sector', 'weight_pct'])
    h = h[h['weight_pct'] >= 0]
    equity_codes = set(meta.loc[meta['master_category'].astype(str).str.contains('equity', case=False, na=False), 'amfi_code'].dropna())
    equity_h = h[h['amfi_code'].isin(equity_codes)].copy() if equity_codes else h.copy()
    if not equity_codes:
        print('WARNING: Equity category labels not found; HHI is calculated for all funds with holdings.')
    sector_sum = equity_h.groupby(['amfi_code', 'sector'], as_index=False)['weight_pct'].sum()
    hhi_rows = []
    for code, grp in sector_sum.groupby('amfi_code'):
        total = grp['weight_pct'].sum()
        if total <= 0:
            continue
        shares = grp['weight_pct'] / total
        info = meta[meta['amfi_code'] == code]
        name = info['scheme_name'].iloc[0] if not info.empty else str(int(code))
        hhi = float((shares ** 2).sum())
        hhi_rows.append({
            'amfi_code': int(code), 'scheme_name': name,
            'sector_count': grp['sector'].nunique(), 'HHI_0_to_1': hhi,
            'HHI_0_to_10000': hhi * 10000,
            'concentration_label': 'High' if hhi >= 0.25 else ('Moderate' if hhi >= 0.15 else 'Lower')
        })
    hhi_report = pd.DataFrame(hhi_rows).sort_values('HHI_0_to_1', ascending=False) if hhi_rows else pd.DataFrame()
    hhi_report.to_csv(OUT / 'sector_hhi_report.csv', index=False)
    print('\nTASK 6: Sector HHI report')
    print(hhi_report.head(10).to_string(index=False) if not hhi_report.empty else 'No equity holdings available for HHI.')

    # Five data-driven insights.
    if not var_report.empty:
        hi = var_report.iloc[0]
        lo = var_report.sort_values('VaR_95_daily_loss_pct').iloc[0]
        i1 = f"**Historical downside risk:** {hi['scheme_name']} has the highest 95% daily VaR loss ({hi['VaR_95_daily_loss_pct']:.3f}%). {lo['scheme_name']} has the lowest ({lo['VaR_95_daily_loss_pct']:.3f}%)."
    else:
        i1 = '**Historical downside risk:** Not enough NAV history.'
    if not latest.empty:
        best = latest.iloc[0]
        i2 = f"**Rolling risk-adjusted performance:** {best['scheme_name']} has the highest latest available 90-day rolling Sharpe ({best['rolling_sharpe_90']:.3f})."
    else:
        i2 = '**Rolling risk-adjusted performance:** No complete 90-day window available.'
    if not cohorts.empty:
        biggest = cohorts.loc[cohorts['total_sip_invested_inr'].idxmax()]
        avgmax = cohorts.loc[cohorts['avg_sip_amount_inr'].idxmax()]
        i3 = f"**Investor cohorts:** {int(biggest['cohort_year'])} cohort invested the most through SIPs (₹{biggest['total_sip_invested_inr']:,.0f}); {int(avgmax['cohort_year'])} cohort had the highest average SIP amount (₹{avgmax['avg_sip_amount_inr']:,.2f})."
    else:
        i3 = '**Investor cohorts:** No SIP cohort data available.'
    i4 = f'**SIP continuity:** {continuity_rate:.2f}% of eligible investors are Regular and {risk_rate:.2f}% are At-Risk (eligibility: six distinct SIP dates).' if eligible else '**SIP continuity:** No investors met the six-distinct-date eligibility rule.'
    if not hhi_report.empty:
        hi_hhi, lo_hhi = hhi_report.iloc[0], hhi_report.iloc[-1]
        i5 = f"**Sector concentration:** {hi_hhi['scheme_name']} has the highest HHI ({hi_hhi['HHI_0_to_1']:.3f}); {lo_hhi['scheme_name']} has the lowest ({lo_hhi['HHI_0_to_1']:.3f}). Higher HHI means more concentrated sector exposure."
    else:
        i5 = '**Sector concentration:** HHI could not be calculated from the available holdings.'
    insights = [i1, i2, i3, i4, i5]

    print('\nFIVE ADVANCED INSIGHTS')
    for n, item in enumerate(insights, 1):
        print(f'{n}. {item.replace("**", "")}')
    try:
        from IPython.display import display, Markdown
        display(Markdown('## Five Advanced Insights\n\n' + '\n\n'.join(f'{n}. {x}' for n, x in enumerate(insights, 1))))
        display(Markdown('## VaR/CVaR — Top 10 Funds by VaR Loss'))
        display(var_report.head(10))
        display(Markdown('## Investor Cohort Report'))
        display(cohorts)
        display(Markdown('## SIP Continuity Summary'))
        display(pd.DataFrame([{'eligible_investors': eligible, 'regular': regular, 'at_risk': at_risk, 'continuity_rate_pct': continuity_rate, 'at_risk_rate_pct': risk_rate}]))
        display(Markdown('## Sector HHI — Top 10 Concentrated Funds'))
        display(hhi_report.head(10))
    except Exception:
        pass

    print('\nOUTPUTS SAVED IN:', OUT)
    return {'insights': insights}


def write_recommender():
    code = '''from pathlib import Path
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
    print(f"\\nTOP {len(result)} FUNDS FOR {risk_appetite.upper()} RISK APPETITE")
    print(result[[c for c in ["Fund Name", "Fund House", "Risk Grade", "Sharpe Ratio", "3Y Return (%)", "5Y Return (%)"] if c in result.columns]].to_string(index=False))
    print("\\nHistorical screening only; this is not a guarantee of future returns.")
    return result


if __name__ == "__main__":
    print("Select risk appetite: 1. Low  2. Moderate  3. High")
    choice = input("Enter 1, 2, or 3: ").strip()
    choices = {"1": "Low", "2": "Moderate", "3": "High"}
    if choice not in choices:
        print("Invalid selection. Run again and enter 1, 2, or 3.")
    else:
        recommend(choices[choice])
'''
    (BASE / 'recommender.py').write_text(code, encoding='utf-8')
    print('[Created] recommender.py')


def create_notebook():
    nb = nbf.v4.new_notebook()
    nb.cells = [
        nbf.v4.new_markdown_cell('# Advanced Analytics + Risk Metrics\n\nThis notebook runs all six requested analyses using the verified SQLite tables. Outputs are saved under `outputs/advanced_analytics/`.'),
        nbf.v4.new_markdown_cell('## 1. Historical VaR and CVaR (95%)\nVaR is the 5th percentile of daily NAV returns. CVaR is the mean of returns at or below the VaR threshold. Positive loss columns are provided for easier interpretation.'),
        nbf.v4.new_markdown_cell('## 2. Rolling 90-Day Sharpe Ratio\nThe calculation uses rolling daily mean / rolling daily standard deviation × √252. Risk-free rate is assumed to be zero.'),
        nbf.v4.new_markdown_cell('## 3. Investor Cohort Analysis\nCohort year is the year of the investor’s first recorded transaction. SIP averages and total investment are calculated from SIP transactions.'),
        nbf.v4.new_markdown_cell('## 4. SIP Continuity\nEligible investors have at least six distinct SIP transaction dates. Average gap greater than 35 calendar days is At-Risk.'),
        nbf.v4.new_markdown_cell('## 5. Fund Recommender\nThe companion `recommender.py` filters the existing risk grades and ranks matching funds by the Sharpe ratio in `07_scheme_performance`. High appetite includes High and Very High.'),
        nbf.v4.new_markdown_cell('## 6. Sector HHI\nStock weights are aggregated by sector and normalized to sum to one per fund. HHI is the sum of squared sector shares.'),
        nbf.v4.new_code_cell('from build_advanced import run_analysis\nresults = run_analysis(show_plots=True)'),
        nbf.v4.new_markdown_cell('## Generated deliverables\n- `var_cvar_report.csv`\n- `rolling_sharpe_chart.png`\n- `investor_cohort_report.csv`\n- `sip_continuity_report.csv`\n- `sector_hhi_report.csv`\n- `recommender.py`')
    ]
    path = BASE / 'Advanced_Analytics.ipynb'
    nbf.write(nb, path)
    print(f'[Created] {path}')
    try:
        executor = ExecutePreprocessor(timeout=1200, kernel_name='python3')
        executor.preprocess(nb, {'metadata': {'path': str(BASE)}})
        nbf.write(nb, path)
        print('[Success] Notebook executed and saved.')
    except Exception as exc:
        nbf.write(nb, path)
        print('\nWARNING: Notebook created but automatic execution failed.')
        print('Open it in Jupyter and run the code cell manually. Details:', exc)


if __name__ == '__main__':
    write_recommender()
    run_analysis(show_plots=True)
    create_notebook()
    print('\nCOMPLETED: Advanced analytics files generated.')
