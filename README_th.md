# Tech Stock & Crypto Volatility Analyzer (ระบบวิเคราะห์ความเสี่ยงและผลตอบแทนหุ้นเทคและคริปโต)

**ภาษา:** [English](https://www.google.com/search?q=README_Project2.md) | ภาษาไทย

โปรเจกต์ Data Pipeline ภาษา Python สำหรับวิเคราะห์และเปรียบเทียบ **อัตราผลตอบแทนรวม 1 ปี (Total Return)**, **ความผันผวนรายปี (Annualized Volatility)**, **จุดร่วงหนักสุดจากยอดดอย (Maximum Drawdown)** และ **Sharpe Ratio** ของหุ้นเทคโนโลยีสหรัฐฯ ชั้นนำ 5 ตัว (`AAPL`, `MSFT`, `NVDA`, `GOOGL`, `AMZN`) เทียบกับคริปโตเคอร์เรนซี 2 เหรียญหลัก (`BTC`, `ETH`)

## สรุปผลการวิเคราะห์ (8 ธ.ค. 2025 – 7 ธ.ค. 2026)

| สินทรัพย์ | ประเภท | ราคาเริ่มต้น (USD) | ราคาล่าสุด (USD) | ผลตอบแทน 1 ปี | ความผันผวน/ปี | Max Drawdown | Sharpe Ratio |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **AAPL** | Tech Stock | $277.89 | $345.60 | +24.37% | 24.96% | -11.32% | 0.82 |
| **AMZN** | Tech Stock | $226.89 | $254.29 | +12.08% | 37.36% | -19.35% | 0.22 |
| **MSFT** | Tech Stock | $491.02 | $452.18 | -7.91% | 35.10% | -26.90% | -0.34 |
| **GOOGL** | Tech Stock | $313.72 | $288.77 | -7.95% | 36.63% | -31.86% | -0.33 |
| **NVDA** | Tech Stock | $185.55 | $136.99 | -26.17% | 41.08% | -42.31% | -0.74 |
| **BTC** | Crypto | $91,282.38 | $48,567.17 | -46.79% | 48.42% | -48.23% | -1.05 |
| **ETH** | Crypto | $3,061.86 | $1,510.97 | -50.65% | 70.99% | -54.53% | -0.77 |

*สมมติฐานอัตราดอกเบี้ยปราศจากความเสี่ยง (Risk-free rate): $R_f = 4.0\%$ ต่อปี*



## ระเบียบวิธีคำนวณ (Methodology)

1. **Logarithmic Returns:** คำนวณอัตราการเปลี่ยนแปลงแบบลอการิทึม $r_t = \ln(P_t / P_{t-1})$ เพื่อความแม่นยำทางสถิติ
2. **Annualized Volatility:** ปรับส่วนเบี่ยงเบนมาตรฐานให้อยู่ในฐานรายปีด้วยสูตร $\sigma_{\text{annual}} = \sigma_{\text{period}} \times \sqrt{N_{\text{yr}}}$ โดยคำนวณจำนวนคาบต่อปีจริงจากช่วงเวลา ทำให้เทียบข้อมูลหุ้นและคริปโตได้ยุติธรรม
3. **Maximum Drawdown (MDD):** วัดเปอร์เซ็นต์การร่วงลงหนักที่สุดจากจุดสูงสุดก่อนหน้า (`cummax`) เพื่อสะท้อนความเสี่ยงขาลงจริง
4. **Sharpe Ratio:** วัดความคุ้มค่าของผลตอบแทนส่วนเกินต่อหนึ่งหน่วยความผันผวน

## โครงสร้างการทำงานของโค้ด (`volatility_analyzer.py`)

โค้ดถูกแบ่งออกเป็น 5 ส่วนชัดเจนพร้อม Type Hints และคอมเมนต์อธิบายทุกขั้นตอน:
1. **Configuration & Data Structures** — ตั้งค่าสินทรัพย์และสร้าง Dataclass `AssetRiskMetrics`
2. **Data Loading Layer** — โหลดข้อมูลจากไฟล์ CSV (`--source csv`) หรือดึงสดผ่าน Yahoo Finance (`--source yfinance`)
3. **Quantitative Risk & Return Engine** — ฟังก์ชันคำนวณ Return, Volatility, Max Drawdown และ Sharpe Ratio
4. **Data Visualization Engine** — สร้างกราฟ 2 ช่องความละเอียดสูง (220 DPI)
5. **CLI Entry Point** — รับพารามิเตอร์จาก Terminal และสั่งบันทึกไฟล์ CSV/PNG อัตโนมัติ

## โครงสร้างไฟล์ในโปรเจกต์

```text
tech-crypto-volatility-analyzer/
├── volatility_analyzer.py         # สคริปต์หลักภาษา Python พร้อม Type Hints และคอมเมนต์
├── historical_prices.csv          # ข้อมูลราคาย้อนหลัง 1 ปีจาก Google Finance
├── market_volatility_summary.csv  # ตารางผลลัพธ์ค่าสถิติที่คำนวณแล้ว
├── risk_vs_return_chart.png       # กราฟเปรียบเทียบความเสี่ยง-ผลตอบแทน และ Drawdown
├── volatility_report.pdf          # รายงานสรุปผลการวิเคราะห์ฉบับ PDF
├── README.md                      # เอกสารประกอบภาษาอังกฤษ
└── README_TH.md                   # เอกสารประกอบภาษาไทย
```

## วิธีติดตั้งและรันบนเครื่อง (Windows / VS Code)

```bash
# 1. สร้างและเปิดใช้งาน Virtual Environment
python -m venv .venv
.venv\Scripts\activate

# 2. ติดตั้งไลบรารีที่จำเป็น
pip install pandas numpy matplotlib yfinance

# 3. รันด้วยชุดข้อมูล CSV ที่แนบมา (ใช้งานได้ทันทีแม้ไม่ต่อเน็ต)
python volatility_analyzer.py --source csv

# 4. หรือดึงข้อมูลราคาล่าสุดแบบสดจาก Yahoo Finance
python volatility_analyzer.py --source yfinance
```
