# Fund Performance Analytics Report

## 1. Methodology & Assumptions
- **Risk-Free Rate ($R_f$)**: `6.50%` annualized (RBI Repo Rate proxy), converted to daily compounding over `252` trading days.
- **Sharpe & Sortino Ratios**: Annualized excess return over total standard deviation (Sharpe) and negative-day downside standard deviation (Sortino).
- **Alpha & Beta**: Ordinary Least Squares (`scipy.stats.linregress`) of daily scheme returns against Nifty 100 returns, with annualized $\alpha = \text{intercept} \times 252$.
- **Composite Scorecard (0–100)**: `30%` 3Y CAGR Rank + `25%` Sharpe Rank + `20%` Alpha Rank + `15%` Inverse Expense Ratio Rank + `10%` Inverse Max Drawdown Rank.

## 2. Top 10 Ranked Funds (Composite Scorecard)

|   overall_rank | scheme_name                                        | cagr_1y   | cagr_3y   | cagr_5y   |   sharpe_ratio |   sortino_ratio | alpha   |   beta | max_drawdown   |   composite_score |
|---------------:|:---------------------------------------------------|:----------|:----------|:----------|---------------:|----------------:|:--------|-------:|:---------------|------------------:|
|              1 | Mirae Asset Large Cap Fund - Regular - Growth      | 20.36%    | 34.00%    | N/A       |           1.46 |            2.41 | 26.98%  |   0.02 | -11.27%        |             86.25 |
|              2 | ICICI Pru Midcap Fund - Regular - Growth           | 29.60%    | 31.78%    | N/A       |           1.19 |            2.05 | 29.26%  |   0    | -18.19%        |             82.25 |
|              3 | Kotak Flexicap Fund - Regular - Growth             | 26.66%    | 29.58%    | N/A       |           1.32 |            2.39 | 27.33%  |  -0.02 | -12.97%        |             82    |
|              4 | HDFC Mid-Cap Opportunities Fund - Regular - Growth | 53.23%    | 32.44%    | N/A       |           1.1  |            1.85 | 27.20%  |   0.01 | -16.22%        |             80.75 |
|              5 | ICICI Pru Bluechip Fund - Direct - Growth          | 13.06%    | 32.49%    | N/A       |           1.04 |            1.83 | 21.19%  |   0.02 | -12.59%        |             80    |
|              6 | Axis Midcap Fund - Regular - Growth                | 22.26%    | 35.11%    | N/A       |           1.01 |            1.72 | 26.08%  |  -0.07 | -20.96%        |             77    |
|              7 | SBI Bluechip Fund - Regular Plan - Growth          | 60.44%    | 30.46%    | N/A       |           1.22 |            2.17 | 23.20%  |  -0.03 | -15.01%        |             74.81 |
|              8 | Mirae Asset Tax Saver Fund - Regular - Growth      | 39.75%    | 29.18%    | N/A       |           1.25 |            2.17 | 28.27%  |   0.02 | -16.40%        |             73.69 |
|              9 | ABSL Frontline Equity Fund - Regular - Growth      | 47.92%    | 28.97%    | N/A       |           1.04 |            1.82 | 21.40%  |   0.02 | -11.29%        |             68.19 |
|             10 | SBI Small Cap Fund - Regular Plan - Growth         | 82.78%    | 26.67%    | N/A       |           0.95 |            1.69 | 30.34%  |  -0.02 | -28.71%        |             67.38 |

## 3. Benchmark Comparison (Top 5 Funds vs. Nifty 100 & Nifty 50)

![Benchmark Comparison Chart](benchmark_comparison.png)

## 4. Complete 40-Scheme CAGR & Drawdown Comparison Table

|   overall_rank |   scheme_code | scheme_name                                           | cagr_1y   | cagr_3y   | cagr_5y   | worst_dd_range           | tracking_error   |
|---------------:|--------------:|:------------------------------------------------------|:----------|:----------|:----------|:-------------------------|:-----------------|
|              1 |        148567 | Mirae Asset Large Cap Fund - Regular - Growth         | 20.36%    | 34.00%    | N/A       | 2023-07-11 to 2023-10-20 | 18.97%           |
|              2 |        120505 | ICICI Pru Midcap Fund - Regular - Growth              | 29.60%    | 31.78%    | N/A       | 2024-10-24 to 2025-01-23 | 23.20%           |
|              3 |        120843 | Kotak Flexicap Fund - Regular - Growth                | 26.66%    | 29.58%    | N/A       | 2022-03-07 to 2022-04-13 | 20.64%           |
|              4 |        100033 | HDFC Mid-Cap Opportunities Fund - Regular - Growth    | 53.23%    | 32.44%    | N/A       | 2022-03-11 to 2022-05-12 | 22.87%           |
|              5 |        120504 | ICICI Pru Bluechip Fund - Direct - Growth             | 13.06%    | 32.49%    | N/A       | 2022-10-04 to 2023-05-30 | 19.16%           |
|              6 |        119094 | Axis Midcap Fund - Regular - Growth                   | 22.26%    | 35.11%    | N/A       | 2022-04-14 to 2022-08-11 | 23.77%           |
|              7 |        119551 | SBI Bluechip Fund - Regular Plan - Growth             | 60.44%    | 30.46%    | N/A       | 2023-08-24 to 2024-02-05 | 19.12%           |
|              8 |        148569 | Mirae Asset Tax Saver Fund - Regular - Growth         | 39.75%    | 29.18%    | N/A       | 2023-08-10 to 2023-10-20 | 21.74%           |
|              9 |        101206 | ABSL Frontline Equity Fund - Regular - Growth         | 47.92%    | 28.97%    | N/A       | 2023-04-24 to 2023-07-05 | 19.27%           |
|             10 |        119598 | SBI Small Cap Fund - Regular Plan - Growth            | 82.78%    | 26.67%    | N/A       | 2024-08-28 to 2025-05-14 | 28.39%           |
|             11 |        149323 | DSP Midcap Fund - Regular - Growth                    | 21.48%    | 26.87%    | N/A       | 2022-06-06 to 2022-10-24 | 21.95%           |
|             12 |        149324 | DSP Small Cap Fund - Regular - Growth                 | 65.14%    | 27.00%    | N/A       | 2024-05-03 to 2025-01-03 | 27.92%           |
|             13 |        118632 | Nippon India Large Cap Fund - Regular - Growth        | 33.98%    | 22.65%    | N/A       | 2024-01-02 to 2024-07-19 | 19.21%           |
|             14 |        119552 | SBI Bluechip Fund - Direct Plan - Growth              | 5.71%     | 16.27%    | N/A       | 2024-05-21 to 2024-09-02 | 19.21%           |
|             15 |        125497 | HDFC Top 100 Fund - Direct Plan - Growth              | 28.68%    | 18.43%    | N/A       | 2023-12-22 to 2025-01-01 | 19.11%           |
|             16 |        118635 | Nippon India ETF Nifty 50 BeES                        | 22.49%    | 20.01%    | N/A       | 2022-01-03 to 2022-06-09 | 18.31%           |
|             17 |        118633 | Nippon India Large Cap Fund - Direct - Growth         | 25.54%    | 21.09%    | N/A       | 2023-10-30 to 2024-02-29 | 19.34%           |
|             18 |        102885 | UTI Nifty 50 Index Fund - Regular - Growth            | 20.21%    | 19.67%    | N/A       | 2022-02-03 to 2022-03-29 | 18.37%           |
|             19 |        148568 | Mirae Asset Emerging Bluechip Fund - Regular - Growth | 14.27%    | 14.75%    | N/A       | 2023-09-05 to 2024-01-24 | 20.32%           |
|             20 |        120503 | ICICI Pru Bluechip Fund - Regular - Growth            | 8.49%     | 13.98%    | N/A       | 2023-09-19 to 2023-11-09 | 19.29%           |
|             21 |        120507 | ICICI Pru Liquid Fund - Regular - Growth              | 7.43%     | 7.39%     | N/A       | 2025-10-16 to 2025-10-20 | 12.90%           |
|             22 |        120506 | ICICI Pru Value Discovery Fund - Regular - Growth     | 41.82%    | 18.42%    | N/A       | 2023-03-31 to 2023-08-14 | 19.60%           |
|             23 |        119093 | Axis Bluechip Fund - Direct - Growth                  | 19.77%    | 20.82%    | N/A       | 2022-02-24 to 2023-05-22 | 18.79%           |
|             24 |        102887 | UTI Flexi Cap Fund - Regular - Growth                 | 13.58%    | 25.56%    | N/A       | 2022-01-03 to 2022-07-04 | 20.22%           |
|             25 |        120844 | Kotak Liquid Fund - Regular - Growth                  | 7.12%     | 6.70%     | N/A       | 2024-04-12 to 2024-04-30 | 12.90%           |
|             26 |        149322 | DSP Top 100 Equity Fund - Regular - Growth            | 18.11%    | 18.04%    | N/A       | 2022-01-03 to 2022-02-04 | 19.33%           |
|             27 |        125498 | HDFC Mid-Cap Opportunities Fund - Direct - Growth     | 15.44%    | 11.25%    | N/A       | 2025-04-04 to 2025-09-12 | 22.36%           |
|             28 |        120841 | Kotak Bluechip Fund - Regular - Growth                | 16.84%    | 17.27%    | N/A       | 2024-01-09 to 2025-02-14 | 18.31%           |
|             29 |        118634 | Nippon India Small Cap Fund - Regular - Growth        | 15.81%    | 8.01%     | N/A       | 2025-04-09 to 2026-02-20 | 27.73%           |
|             30 |        119120 | SBI Magnum Gilt Fund - Regular Plan - Growth          | 5.52%     | 5.84%     | N/A       | 2024-09-16 to 2025-04-01 | 13.56%           |
|             31 |        118636 | Nippon India Gilt Securities Fund - Regular - Growth  | 10.45%    | 4.06%     | N/A       | 2023-02-09 to 2024-02-09 | 13.48%           |
|             32 |        101208 | ABSL Liquid Fund - Regular - Growth                   | 7.24%     | 6.32%     | N/A       | 2023-09-05 to 2023-09-12 | 12.90%           |
|             33 |        100025 | HDFC Short Term Debt Fund - Regular - Growth          | 3.70%     | 3.92%     | N/A       | 2023-05-23 to 2023-07-28 | 13.45%           |
|             34 |        120842 | Kotak Emerging Equity Fund - Regular - Growth         | 22.50%    | 7.76%     | N/A       | 2023-11-09 to 2024-10-17 | 21.92%           |
|             35 |        119599 | SBI Small Cap Fund - Direct Plan - Growth             | 13.95%    | -1.34%    | N/A       | 2023-01-17 to 2025-10-28 | 27.71%           |
|             36 |        119092 | Axis Bluechip Fund - Regular - Growth                 | 1.61%     | 0.53%     | N/A       | 2023-10-12 to 2025-02-07 | 18.91%           |
|             37 |        101207 | ABSL Small Cap Fund - Regular - Growth                | -23.99%   | -4.15%    | N/A       | 2024-11-21 to 2026-05-11 | 29.21%           |
|             38 |        119095 | Axis Small Cap Fund - Regular - Growth                | -42.80%   | -11.71%   | N/A       | 2025-05-22 to 2026-05-11 | 28.58%           |
|             39 |        100016 | HDFC Top 100 Fund - Regular Plan - Growth             | -2.22%    | 1.29%     | N/A       | 2022-03-30 to 2022-09-15 | 19.93%           |
|             40 |        102886 | UTI Mid Cap Fund - Regular - Growth                   | -16.80%   | -0.77%    | N/A       | 2025-01-07 to 2026-04-27 | 22.56%           |
