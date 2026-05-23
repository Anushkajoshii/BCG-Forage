# 🏦 GFC AI-Powered Financial Chatbot
### BCG GenAI Consulting · Task 2 Submission

---

## Overview

This chatbot was built as part of **Task 2** of the BCG GenAI job simulation. It is directly powered by the financial data extracted and analysed in **Task 1**, where 10-K SEC EDGAR filings for **Microsoft (MSFT)**, **Tesla (TSLA)**, and **Apple (AAPL)** were processed for fiscal years **FY2023 to FY2025**.

The chatbot transforms that static analytical output into an interactive, conversational interface through which users can query any financial metric, trend, or cross-company comparison in plain English.

---

## Project Structure

```
bcg_financial_chatbot/
├── chatbot.py                   ← Core rule-based chatbot engine
├── app.py                       ← Flask web application (optional GUI)
├── requirements.txt             ← Python dependencies
├── data/
│   └── financial_data.json      ← Real GFC financial data (Task 1 output)
├── tests/
│   ├── test_chatbot.py          ← Automated test suite (34 test cases)
│   └── test_results.json        ← Pre-generated test results
└── docs/
    └── README.md                ← This document
```

---

## Data Foundation (from Task 1)

All figures are sourced from SEC EDGAR 10-K filings and match the `BCG_GenAI_Financial_Data_Extraction_Example.xlsx` workbook produced in Task 1.

| Company | Ticker | Fiscal Year End | Data Range |
|---|---|---|---|
| Microsoft | MSFT | June 30 | FY2023–FY2025 |
| Tesla | TSLA | December 31 | FY2023–FY2025 |
| Apple | AAPL | Late September | FY2023–FY2025 |

**Metrics available per company per year:**
Total Revenue · Net Income · Total Assets · Total Liabilities · Equity · Operating Cash Flow · Net Profit Margin % · Debt-to-Equity Ratio · Asset Turnover · Cash Conversion % · YoY Growth Rates · 2-Year CAGR

---

## How to Run

### Option A — Command-Line (no dependencies)

```bash
python chatbot.py
```

### Option B — Web Application

```bash
pip install flask
python app.py    # → http://localhost:5000
```

### Option C — Run Tests

```bash
python tests/test_chatbot.py
```

---

## Supported Queries

The chatbot understands natural-language variations of:

| Category | Example |
|---|---|
| Revenue | `"What is Microsoft revenue?"` / `"Apple revenue 2023"` |
| Revenue trend | `"Revenue trend for Tesla"` |
| Net income | `"Tesla net income 2024"` / `"How has Apple net income changed?"` |
| Profit margin | `"What is the profit margin for Microsoft?"` / `"Margin trend for Apple"` |
| Balance sheet | `"Balance sheet for Tesla"` / `"Apple total assets 2025"` |
| Debt-to-equity | `"Debt to equity for Apple"` / `"Compare D/E all companies"` |
| Cash flow | `"Operating cash flow for Microsoft"` |
| Full summary | `"Full financial summary for Tesla"` |
| Cross-company | `"Compare all metrics for 2025"` |
| FY2025 snapshot | `"FY2025 snapshot"` |
| Analyst notes | `"Analyst notes on Apple"` / `"Tell me about Tesla"` |

All queries support optional year specification: append `"2023"`, `"2024"`, or `"2025"`.

---

## How It Works

### 1. Data Layer (`data/financial_data.json`)
Financial data extracted in Task 1 is stored in structured JSON with:
- Annual data per company and year
- Pre-computed YoY growth rates and CAGRs
- Derived ratios (margins, D/E, asset turnover, cash conversion)
- Analyst risk flags (e.g., Tesla's margin collapse; Apple's buyback-driven D/E)

### 2. Chatbot Engine (`chatbot.py`)
The chatbot uses **intent detection** via keyword matching:
- `_detect_company()` identifies which company the user is asking about
- `_detect_year()` extracts a 4-digit year from the query (defaults to FY2025)
- `_contains()` routes to the correct metric handler
- Each handler fetches data from the JSON, computes display values, and returns a formatted string

### 3. Response Generation
Each handler:
1. Retrieves the correct company/year data slice
2. Formats figures in both USD millions and USD billions
3. Appends YoY percentage changes and analyst risk notes where relevant
4. Suggests follow-up queries to guide the user

### 4. Web Interface (`app.py`)
A Flask app exposes a `/chat` REST endpoint consumed by a browser-based dark-themed chat UI with quick-access chips aligned to the most common financial queries.

---

## Test Results

**34 / 34 test cases passed (100%)** — verified on 2026-05-23.

| Category | Tests | Passed |
|---|---|---|
| Revenue queries | 6 | 6 ✅ |
| Net income queries | 6 | 6 ✅ |
| Profit margin queries | 3 | 3 ✅ |
| Balance sheet queries | 3 | 3 ✅ |
| Debt-to-equity queries | 3 | 3 ✅ |
| Operating cash flow queries | 3 | 3 ✅ |
| Full company summaries | 3 | 3 ✅ |
| Snapshots & comparisons | 2 | 2 ✅ |
| Analyst notes | 2 | 2 ✅ |
| Edge cases (help, unknown, empty) | 3 | 3 ✅ |
| **Total** | **34** | **34 ✅** |

---

## Key Financial Insights Embedded

The chatbot surfaces the four analyst recommendations from Task 1:

1. **Contextual D/E** — Apple's high D/E (>3.9x) is flagged as a strategic share buyback choice, not distress.
2. **Trend-first responses** — YoY % changes and 2-year CAGRs accompany every point-in-time figure.
3. **Cash flow quality** — Cash Conversion % (OCF / Net Income) is reported alongside net income.
4. **Tesla risk flag** — Net income decline of ~74% over FY2023–FY2025 triggers an automatic risk caveat.

---

## Limitations

1. **Rule-based only** — Cannot handle arbitrary or ambiguous phrasing outside its keyword vocabulary.
2. **Static data** — Reflects FY2023–FY2025 10-K data only; no live market or quarterly feeds.
3. **Three companies only** — Scoped to Microsoft, Tesla, and Apple per Task 1 scope.
4. **No conversation memory** — Each query is processed independently (stateless).
5. **Text output only** — Charts from Task 1 (revenue trends, radar) are referenced verbally but not rendered inline in the CLI mode.

---

## Author

Anushka Joshi · GFC Financial Chatbot Project  
Task 2: Developing an AI-powered Financial Chatbot  
Data Source: SEC EDGAR 10-K filings (Microsoft, Tesla, Apple — FY2023–FY2025)
