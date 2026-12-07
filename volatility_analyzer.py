#!/usr/bin/env python3
"""Tech Stock & Crypto Volatility Analyzer.

Analyzes 1-year total return, annualized volatility, maximum drawdown,
and Sharpe ratio across 5 major tech stocks (AAPL, MSFT, NVDA, GOOGL, AMZN)
and 2 major cryptocurrencies (BTC, ETH).

Supports:
  - Offline reproducible CSV mode (`--source csv`, default)
  - Live Yahoo Finance mode (`--source yfinance`, requires internet & yfinance)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# =============================================================================
# [1] CONFIGURATION & DATA STRUCTURES
# การตั้งค่าหลักของสินทรัพย์ อัตราดอกเบี้ยปราศจากความเสี่ยง และโครงสร้างผลลัพธ์
# =============================================================================
RISK_FREE_RATE: float = 0.04  # สมมติฐานอัตราดอกเบี้ยปราศจากความเสี่ยง 4.0% ต่อปี

YFINANCE_TICKERS: Dict[str, Tuple[str, str]] = {
    "AAPL": ("AAPL", "Tech Stock"),
    "MSFT": ("MSFT", "Tech Stock"),
    "NVDA": ("NVDA", "Tech Stock"),
    "GOOGL": ("GOOGL", "Tech Stock"),
    "AMZN": ("AMZN", "Tech Stock"),
    "BTC": ("BTC-USD", "Crypto"),
    "ETH": ("ETH-USD", "Crypto"),
}


@dataclass(frozen=True)
class AssetRiskMetrics:
    """เก็บค่าสถิติความเสี่ยงและผลตอบแทนของสินทรัพย์แต่ละตัว"""

    symbol: str
    asset_class: str
    observations: int
    start_price_usd: float
    latest_price_usd: float
    total_return_pct: float
    annualized_volatility_pct: float
    max_drawdown_pct: float
    sharpe_ratio: float


# =============================================================================
# [2] DATA LOADING LAYER (CSV & LIVE YFINANCE)
# ส่วนดึงข้อมูลราคาย้อนหลัง รองรับทั้งการอ่านจากไฟล์ CSV และดึงสดจาก yfinance
# =============================================================================
def load_prices_from_csv(csv_path: Path) -> pd.DataFrame:
    """โหลดข้อมูลราคาย้อนหลังจากไฟล์ CSV และแปลงคอลัมน์เวลาเป็น UTC Datetime"""
    df = pd.read_csv(csv_path)
    df["snapshot_datetime"] = pd.to_datetime(df["snapshot_datetime"], utc=True)
    df = df.sort_values(["symbol", "snapshot_datetime"]).reset_index(drop=True)
    return df


def load_prices_from_yfinance(period: str = "1y") -> pd.DataFrame:
    """ดึงข้อมูลราคาปิดรายวันย้อนหลังแบบสดจาก Yahoo Finance (ต้องต่ออินเทอร์เน็ต)"""
    try:
        import yfinance as yf  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "Please install yfinance (`pip install yfinance`) to use --source yfinance."
        ) from exc

    rows: List[Dict[str, object]] = []
    for symbol, (yf_ticker, asset_class) in YFINANCE_TICKERS.items():
        hist = yf.Ticker(yf_ticker).history(period=period)
        for ts, row in hist.iterrows():
            rows.append(
                {
                    "symbol": symbol,
                    "asset_class": asset_class,
                    "snapshot_datetime": pd.to_datetime(ts, utc=True),
                    "close_price": float(row["Close"]),
                }
            )
    return pd.DataFrame(rows).sort_values(["symbol", "snapshot_datetime"]).reset_index(drop=True)


# =============================================================================
# [3] QUANTITATIVE RISK & RETURN ENGINE
# ส่วนคำนวณอัตราผลตอบแทน ความผันผวนรายปี Maximum Drawdown และ Sharpe Ratio
# =============================================================================
def compute_asset_metrics(
    symbol: str,
    asset_class: str,
    dates: pd.Series,
    prices: pd.Series,
    risk_free_rate: float = RISK_FREE_RATE,
) -> AssetRiskMetrics:
    """คำนวณตัวชี้วัดทางการเงินหลักจากชุดข้อมูลราคาของสินทรัพย์ 1 ตัว"""
    clean_prices = prices.astype(float).reset_index(drop=True)
    clean_dates = pd.to_datetime(dates, utc=True).reset_index(drop=True)

    # 3.1 อัตราผลตอบแทนรวมตลอดช่วงเวลา (Total Return)
    start_price = float(clean_prices.iloc[0])
    latest_price = float(clean_prices.iloc[-1])
    total_return = (latest_price / start_price) - 1.0

    # 3.2 คำนวณ Log Returns และปรับความผันผวนให้เป็นฐานรายปี (Annualized Volatility)
    # ใช้วิธีคำนวณจำนวนคาบต่อปีจริงจากช่วงเวลา เพื่อให้เทียบหุ้นกับคริปโตได้อย่างยุติธรรม
    log_returns = np.log(clean_prices / clean_prices.shift(1)).dropna()
    elapsed_days = max((clean_dates.iloc[-1] - clean_dates.iloc[0]).total_seconds() / 86400.0, 1.0)
    elapsed_years = elapsed_days / 365.25
    periods_per_year = len(log_returns) / elapsed_years

    annualized_volatility = float(log_returns.std(ddof=1) * np.sqrt(periods_per_year))

    # 3.3 คำนวณจุดร่วงหนักสุดจากยอดดอยก่อนหน้า (Maximum Drawdown)
    running_peak = clean_prices.cummax()
    drawdown_series = (clean_prices / running_peak) - 1.0
    max_drawdown = float(drawdown_series.min())

    # 3.4 คำนวณ Sharpe Ratio (ผลตอบแทนส่วนเกินต่อหนึ่งหน่วยความเสี่ยง)
    annualized_return = (1.0 + total_return) ** (1.0 / elapsed_years) - 1.0
    sharpe_ratio = (
        (annualized_return - risk_free_rate) / annualized_volatility
        if annualized_volatility > 0
        else 0.0
    )

    return AssetRiskMetrics(
        symbol=symbol,
        asset_class=asset_class,
        observations=len(clean_prices),
        start_price_usd=round(start_price, 2),
        latest_price_usd=round(latest_price, 2),
        total_return_pct=round(total_return * 100.0, 2),
        annualized_volatility_pct=round(annualized_volatility * 100.0, 2),
        max_drawdown_pct=round(max_drawdown * 100.0, 2),
        sharpe_ratio=round(sharpe_ratio, 2),
    )


def analyze_portfolio(df: pd.DataFrame) -> pd.DataFrame:
    """วนลูปคำนวณค่าสถิติครบทุกสินทรัพย์และเรียงลำดับตามอัตราผลตอบแทนจากมากไปน้อย"""
    results: List[Dict[str, object]] = []
    for symbol, group in df.groupby("symbol", sort=False):
        asset_class = str(group["asset_class"].iloc[0])
        metrics = compute_asset_metrics(
            symbol=str(symbol),
            asset_class=asset_class,
            dates=group["snapshot_datetime"],
            prices=group["close_price"],
        )
        results.append(asdict(metrics))

    summary_df = pd.DataFrame(results).sort_values(
        by="total_return_pct", ascending=False
    ).reset_index(drop=True)
    return summary_df


# =============================================================================
# [4] DATA VISUALIZATION ENGINE
# ส่วนสร้างกราฟเปรียบเทียบ 2 มุมมอง: Risk vs. Return และ Maximum Drawdown
# =============================================================================
def generate_risk_return_chart(summary_df: pd.DataFrame, output_png: Path) -> None:
    """สร้างภาพกราฟความละเอียดสูง (220 DPI) เปรียบเทียบความเสี่ยง ผลตอบแทน และ Drawdown"""
    plt.rcParams["font.size"] = 10
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.8), dpi=220, constrained_layout=True)
    fig.patch.set_facecolor("#ffffff")

    colors = {"Tech Stock": "#1d4ed8", "Crypto": "#d97706"}

    # --- กราฟซ้าย: Risk vs. Return Scatter Plot ---
    ax1.set_facecolor("#f8fafc")
    ax1.axhline(0, color="#94a3b8", linestyle="--", linewidth=1.0, zorder=1)
    ax1.grid(True, linestyle=":", alpha=0.5, color="#cbd5e1", zorder=0)

    for asset_class, grp in summary_df.groupby("asset_class"):
        ax1.scatter(
            grp["annualized_volatility_pct"],
            grp["total_return_pct"],
            s=110,
            color=colors.get(str(asset_class), "#334155"),
            edgecolor="#ffffff",
            linewidth=1.5,
            label=str(asset_class),
            zorder=3,
        )

    # จัดตำแหน่งป้ายชื่อไม่ให้ซ้อนทับกัน
    offsets: Dict[str, Tuple[int, int]] = {
        "AAPL": (8, 4),
        "AMZN": (8, -4),
        "MSFT": (8, 6),
        "GOOGL": (8, -12),
        "NVDA": (8, 4),
        "BTC": (-34, 8),
        "ETH": (-34, -14),
    }
    for _, row in summary_df.iterrows():
        sym = str(row["symbol"])
        dx, dy = offsets.get(sym, (8, 4))
        ax1.annotate(
            sym,
            xy=(float(row["annualized_volatility_pct"]), float(row["total_return_pct"])),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )

    ax1.set_title("1-Year Risk vs. Return Profile", fontsize=11.5, fontweight="bold", color="#0f172a", pad=10)
    ax1.set_xlabel("Annualized Volatility (%)", fontsize=10, color="#334155")
    ax1.set_ylabel("1-Year Total Return (%)", fontsize=10, color="#334155")
    ax1.legend(loc="upper right", frameon=True, facecolor="#ffffff", edgecolor="#e2e8f0")

    # --- กราฟขวา: Maximum Drawdown Horizontal Bar Chart ---
    ax2.set_facecolor("#f8fafc")
    dd_sorted = summary_df.sort_values("max_drawdown_pct", ascending=True)
    bar_colors = [colors.get(str(ac), "#334155") for ac in dd_sorted["asset_class"]]
    bars = ax2.barh(
        dd_sorted["symbol"],
        dd_sorted["max_drawdown_pct"],
        color=bar_colors,
        height=0.58,
        zorder=3,
    )
    ax2.grid(True, axis="x", linestyle=":", alpha=0.5, color="#cbd5e1", zorder=0)
    ax2.set_xlim(min(dd_sorted["max_drawdown_pct"].min() * 1.25, -65), 0)

    for bar, val in zip(bars, dd_sorted["max_drawdown_pct"]):
        ax2.text(
            float(val) - 1.2,
            bar.get_y() + bar.get_height() / 2.0,
            f"{val:.1f}%",
            va="center",
            ha="right",
            fontsize=9,
            fontweight="bold",
            color="#0f172a",
        )

    ax2.set_title("Maximum Peak-to-Trough Drawdown", fontsize=11.5, fontweight="bold", color="#0f172a", pad=10)
    ax2.set_xlabel("Maximum Drawdown (%)", fontsize=10, color="#334155")

    fig.savefig(output_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


# =============================================================================
# [5] CLI ENTRY POINT
# ส่วนรับคำสั่งจาก Terminal และควบคุมลำดับการทำงานทั้งหมด (Load -> Analyze -> Export)
# =============================================================================
def main() -> None:
    parser = argparse.ArgumentParser(description="Tech Stock & Crypto Volatility Analyzer")
    parser.add_argument(
        "--source",
        choices=["csv", "yfinance"],
        default="csv",
        help="Data source: 'csv' (offline snapshot) or 'yfinance' (live fetch).",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("historical_prices.csv"),
        help="Path to historical prices CSV when using --source csv.",
    )
    parser.add_argument(
        "--out-csv",
        type=Path,
        default=Path("market_volatility_summary.csv"),
        help="Output path for computed metrics CSV.",
    )
    parser.add_argument(
        "--out-chart",
        type=Path,
        default=Path("risk_vs_return_chart.png"),
        help="Output path for the Risk vs. Return chart PNG.",
    )
    args = parser.parse_args()

    # 1. โหลดข้อมูลราคา
    df_prices = (
        load_prices_from_csv(args.input)
        if args.source == "csv"
        else load_prices_from_yfinance()
    )

    # 2. คำนวณตัวชี้วัดความเสี่ยงและผลตอบแทน
    summary_df = analyze_portfolio(df_prices)

    # 3. บันทึกตาราง CSV และสร้างกราฟ PNG
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.out_chart.parent.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(args.out_csv, index=False)
    generate_risk_return_chart(summary_df, args.out_chart)

    print("=== Tech Stock & Crypto Volatility Summary (Dec 2025 - Dec 2026) ===")
    print(summary_df.to_string(index=False))
    print(f"\nSaved summary CSV -> {args.out_csv}")
    print(f"Saved chart PNG   -> {args.out_chart}")


if __name__ == "__main__":
    main()