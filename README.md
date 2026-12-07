# Tech Stock & Crypto Volatility Analyzer

**Language:** English | [ภาษาไทย (Thai)](https://www.google.com/search?q=README_Project2_TH.md)

A reproducible Python quantitative finance pipeline that compares **1-year total return**, **annualized volatility**, **maximum peak-to-trough drawdown**, and **Sharpe ratio** across 5 mega-cap US technology stocks (`AAPL`, `MSFT`, `NVDA`, `GOOGL`, `AMZN`) and 2 major cryptocurrencies (`BTC`, `ETH`).

## Key Results (Dec 8, 2025 – Dec 7, 2026)

| Asset | Class | Start (USD) | Latest (USD) | 1Y Return | Ann. Volatility | Max Drawdown | Sharpe Ratio |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **AAPL** | Tech Stock | $277.89 | $345.60 | +24.37% | 24.96% | -11.32% | 0.82 |
| **AMZN** | Tech Stock | $226.89 | $254.29 | +12.08% | 37.36% | -19.35% | 0.22 |
| **MSFT** | Tech Stock | $491.02 | $452.18 | -7.91% | 35.10% | -26.90% | -0.34 |
| **GOOGL** | Tech Stock | $313.72 | $288.77 | -7.95% | 36.63% | -31.86% | -0.33 |
| **NVDA** | Tech Stock | $185.55 | $136.99 | -26.17% | 41.08% | -42.31% | -0.74 |
| **BTC** | Crypto | $91,282.38 | $48,567.17 | -46.79% | 48.42% | -48.23% | -1.05 |
| **ETH** | Crypto | $3,061.86 | $1,510.97 | -50.65% | 70.99% | -54.53% | -0.77 |

*Risk-free rate assumption: $R_f = 4.0\%$ annualized.*



## Methodology

1. **Logarithmic Returns:** Computed as $r_t = \ln(P_t / P_{t-1})$ for time-additive return modeling.
2. **Frequency-Aware Annualized Volatility:** Computes $\sigma_{\text{annual}} = \sigma_{\text{period}} \times \sqrt{N_{\text{yr}}}$, where $N_{\text{yr}}$ is derived from the exact elapsed time of each asset series so equity and crypto sampling intervals are compared fairly.
3. **Maximum Drawdown (MDD):** Measures the largest percentage drop from any running historical peak (`cummax`).
4. **Sharpe Ratio:** Evaluates excess annualized return over a 4.0% risk-free rate per unit of annualized volatility.

## Code Architecture (`volatility_analyzer.py`)

Structured into 5 documented sections with Python Type Hints and Dataclasses:
1. **Configuration & Data Structures** (`RISK_FREE_RATE`, `YFINANCE_TICKERS`, `AssetRiskMetrics`)
2. **Data Loading Layer** (`load_prices_from_csv`, `load_prices_from_yfinance`)
3. **Quantitative Risk & Return Engine** (`compute_asset_metrics`, `analyze_portfolio`)
4. **Data Visualization Engine** (`generate_risk_return_chart`)
5. **CLI Entry Point** (`main` with `argparse`)

## Project Structure

```text
tech-crypto-volatility-analyzer/
├── volatility_analyzer.py         # Main Python pipeline with type hints & section comments
├── historical_prices.csv          # Verified 1-year Google Finance snapshot (Dec 2025 – Dec 2026)
├── market_volatility_summary.csv  # Computed summary metrics table
├── risk_vs_return_chart.png       # 220-DPI 2-panel risk/return & drawdown visualization
├── volatility_report.pdf          # Executive quantitative PDF report
├── README.md                      # English documentation
└── README_TH.md                   # Thai documentation
```

## Getting Started (Windows / VS Code)

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install pandas numpy matplotlib yfinance

# 3. Run using the included verified CSV snapshot (offline reproducible)
python volatility_analyzer.py --source csv

# 4. Or fetch fresh live daily data from Yahoo Finance
python volatility_analyzer.py --source yfinance
```
