-- 1. Top 5 funds by latest AUM
SELECT f.amfi_code, f.scheme_name, a.aum_crore
FROM fact_aum a
JOIN dim_fund f ON f.fund_id = a.fund_id
ORDER BY a.aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month
SELECT d.year, d.month, f.amfi_code, ROUND(AVG(n.nav), 2) AS avg_nav
FROM fact_nav n
JOIN dim_fund f ON f.fund_id = n.fund_id
JOIN dim_date d ON d.date_id = n.date_id
GROUP BY d.year, d.month, f.amfi_code
ORDER BY d.year, d.month;

-- 3. SIP YoY growth
WITH sip_yearly AS (
    SELECT d.year, SUM(t.amount) AS total_sip
    FROM fact_transactions t
    JOIN dim_date d ON d.date_id = t.date_id
    WHERE t.transaction_type = 'SIP'
    GROUP BY d.year
)
SELECT
    year,
    total_sip,
    LAG(total_sip) OVER (ORDER BY year) AS prev_year_sip,
    ROUND(
        (total_sip - LAG(total_sip) OVER (ORDER BY year)) * 100.0
        / NULLIF(LAG(total_sip) OVER (ORDER BY year), 0),
        2
    ) AS yoy_growth_pct
FROM sip_yearly;

-- 4. Transactions by state
SELECT state, COUNT(*) AS txn_count, ROUND(SUM(amount), 2) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_amount DESC;

-- 5. Funds with expense_ratio < 1%
SELECT DISTINCT f.amfi_code, f.scheme_name, p.expense_ratio
FROM fact_performance p
JOIN dim_fund f ON f.fund_id = p.fund_id
WHERE p.expense_ratio < 1.0
ORDER BY p.expense_ratio ASC;

-- 6. Net flows (SIP + Lumpsum - Redemption) by fund
SELECT
    f.scheme_name,
    ROUND(SUM(CASE WHEN t.transaction_type IN ('SIP', 'Lumpsum') THEN t.amount ELSE -t.amount END), 2) AS net_flow
FROM fact_transactions t
JOIN dim_fund f ON f.fund_id = t.fund_id
GROUP BY f.fund_id, f.scheme_name
ORDER BY net_flow DESC;

-- 7. KYC status breakdown
SELECT kyc_status, COUNT(*) AS txn_count, ROUND(SUM(amount), 2) AS total_amount
FROM fact_transactions
GROUP BY kyc_status;

-- 8. Flagged performance anomalies or out-of-range expense ratios
SELECT f.amfi_code, f.scheme_name, p.expense_ratio, p.expense_ratio_flag, p.return_anomaly_flag
FROM fact_performance p
JOIN dim_fund f ON f.fund_id = p.fund_id
WHERE p.expense_ratio_flag <> 'OK' OR p.return_anomaly_flag <> 'NORMAL';

-- 9. Fund house share of total AUM
SELECT
    f.fund_house,
    ROUND(SUM(a.aum_crore), 2) AS total_aum_crore,
    ROUND(SUM(a.aum_crore) * 100.0 / SUM(SUM(a.aum_crore)) OVER (), 2) AS pct_share
FROM fact_aum a
JOIN dim_fund f ON f.fund_id = a.fund_id
GROUP BY f.fund_house
ORDER BY total_aum_crore DESC;

-- 10. Monthly SIP vs Redemption ratio
SELECT
    d.year,
    d.month,
    SUM(CASE WHEN t.transaction_type = 'SIP' THEN t.amount ELSE 0 END) AS sip_amt,
    SUM(CASE WHEN t.transaction_type = 'Redemption' THEN t.amount ELSE 0 END) AS redemption_amt
FROM fact_transactions t
JOIN dim_date d ON d.date_id = t.date_id
GROUP BY d.year, d.month
ORDER BY d.year, d.month;
