"""
BCG x GFC Financial Chatbot
============================
AI-powered rule-based chatbot providing financial insights on
Microsoft (MSFT), Tesla (TSLA), and Apple (AAPL)
based on 10-K filings for FY2023–FY2025.

Data Source : SEC EDGAR 10-K filings (extracted in Task 1)
Author      : BCG GenAI Consulting Team
Client      : Global Finance Corp. (GFC)
Version     : 2.0.0
"""

import json
import os
import re
from datetime import datetime

# ─────────────────────────────────────────────
#  Load financial data
# ─────────────────────────────────────────────
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "financial_data.json")

with open(DATA_PATH, "r") as f:
    FINANCIAL_DATA = json.load(f)

COMPANIES   = FINANCIAL_DATA["companies"]
YEARS       = ["2023", "2024", "2025"]
LATEST_YEAR = "2025"
COMPANY_KEYS = {"microsoft": "Microsoft", "msft": "Microsoft",
                "tesla": "Tesla", "tsla": "Tesla",
                "apple": "Apple", "aapl": "Apple"}

# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────
def fmt_m(v: float) -> str:
    """Format USD millions with commas."""
    return f"${v:,.0f}M"

def fmt_b(v: float) -> str:
    """Display millions as billions for readability."""
    return f"${v/1000:.2f}B"

def pct(v: float) -> str:
    return f"{v:+.2f}%"

def _contains(text: str, *keywords) -> bool:
    t = text.lower()
    return any(k in t for k in keywords)

def _detect_company(text: str):
    """Return canonical company name or None."""
    t = text.lower()
    for alias, name in COMPANY_KEYS.items():
        if alias in t:
            return name
    return None

def _detect_year(text: str) -> str:
    match = re.search(r"\b(2023|2024|2025)\b", text)
    return match.group(1) if match else LATEST_YEAR

def _all_companies_row(metric_key: str, year: str, label: str, formatter=fmt_m) -> str:
    parts = []
    for co in ["Microsoft", "Tesla", "Apple"]:
        val = COMPANIES[co]["annual"][year].get(metric_key)
        parts.append(f"  {co:<12}: {formatter(val)}")
    return f"\n{label} — FY{year}\n" + "\n".join(parts)


# ─────────────────────────────────────────────
#  Single-company, single-year response helpers
# ─────────────────────────────────────────────
def _company_year_summary(company: str, year: str) -> str:
    d   = COMPANIES[company]["annual"][year]
    yoy = COMPANIES[company]["yoy"].get(year, {})
    rev_change = f"  • Revenue YoY       : {pct(yoy['revenue_growth_pct'])}" if yoy else ""
    ni_change  = f"  • Net Income YoY    : {pct(yoy['net_income_growth_pct'])}" if yoy else ""
    ticker = COMPANIES[company]["ticker"]
    risk = COMPANIES[company].get("risk_flag")
    risk_block = f"\n\n  ⚠️  Risk Note: {risk}" if risk else ""
    return (
        f"📊  {company} ({ticker}) — FY{year} Financial Summary\n"
        f"  {'─'*50}\n"
        f"  • Total Revenue     : {fmt_m(d['total_revenue'])}  ({fmt_b(d['total_revenue'])})\n"
        f"  • Net Income        : {fmt_m(d['net_income'])}  ({fmt_b(d['net_income'])})\n"
        f"  • Total Assets      : {fmt_m(d['total_assets'])}  ({fmt_b(d['total_assets'])})\n"
        f"  • Total Liabilities : {fmt_m(d['total_liabilities'])}\n"
        f"  • Equity            : {fmt_m(d['equity'])}\n"
        f"  • Operating CF      : {fmt_m(d['operating_cash_flow'])}\n"
        f"  • Net Profit Margin : {d['net_profit_margin_pct']:.2f}%\n"
        f"  • Debt-to-Equity    : {d['debt_to_equity']:.3f}x\n"
        f"{rev_change}\n{ni_change}"
        f"{risk_block}"
    )


# ─────────────────────────────────────────────
#  Revenue responses
# ─────────────────────────────────────────────
def _revenue(company: str, year: str) -> str:
    d   = COMPANIES[company]["annual"][year]
    yoy = COMPANIES[company]["yoy"].get(year, {})
    rev = d["total_revenue"]
    change_txt = f"\n  • YoY Change : {pct(yoy['revenue_growth_pct'])}" if yoy else ""
    return (
        f"📈  {company} — Total Revenue FY{year}\n"
        f"  • Revenue : {fmt_m(rev)}  ({fmt_b(rev)})\n"
        f"  • Fiscal year ends: {FINANCIAL_DATA['meta']['fiscal_year_notes'][company]}"
        f"{change_txt}\n"
        f"\n  💡 Ask 'revenue trend for {company}' for a 3-year view."
    )

def _revenue_trend(company: str) -> str:
    rows = []
    for yr in YEARS:
        d   = COMPANIES[company]["annual"][yr]
        yoy = COMPANIES[company]["yoy"].get(yr, {})
        chg = f"  ({pct(yoy['revenue_growth_pct'])} YoY)" if yoy else "  (base year)"
        rows.append(f"  FY{yr}: {fmt_m(d['total_revenue']):>12}  {fmt_b(d['total_revenue'])}{chg}")
    cagr = COMPANIES[company]["cagr_2023_2025"]["revenue"]
    return (
        f"📈  {company} — Revenue Trend FY2023–FY2025\n"
        + "\n".join(rows)
        + f"\n\n  • 2-Year CAGR: {cagr:+.2f}%"
        + f"\n  • {COMPANIES[company]['narrative'].split('.')[0]}."
    )

def _revenue_all(year: str) -> str:
    lines = ["📈  Total Revenue — All Companies"]
    lines.append(f"  FY{year} | All figures in USD Millions\n  {'─'*46}")
    for co in ["Microsoft", "Apple", "Tesla"]:
        d = COMPANIES[co]["annual"][year]
        lines.append(f"  {co:<12}: {fmt_m(d['total_revenue']):>12}  ({fmt_b(d['total_revenue'])})")
    lines.append("\n  📌 Apple leads in absolute revenue, Microsoft leads in revenue growth rate.")
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Net income responses
# ─────────────────────────────────────────────
def _net_income(company: str, year: str) -> str:
    d   = COMPANIES[company]["annual"][year]
    yoy = COMPANIES[company]["yoy"].get(year, {})
    ni  = d["net_income"]
    margin = d["net_profit_margin_pct"]
    change_txt = f"\n  • YoY Change   : {pct(yoy['net_income_growth_pct'])}" if yoy else ""
    risk = COMPANIES[company].get("risk_flag")
    risk_block = f"\n\n  ⚠️  {risk}" if risk and company == "Tesla" else ""
    return (
        f"💰  {company} — Net Income FY{year}\n"
        f"  • Net Income   : {fmt_m(ni)}  ({fmt_b(ni)})\n"
        f"  • Profit Margin: {margin:.2f}%"
        f"{change_txt}"
        f"{risk_block}"
    )

def _net_income_trend(company: str) -> str:
    rows = []
    for yr in YEARS:
        d   = COMPANIES[company]["annual"][yr]
        yoy = COMPANIES[company]["yoy"].get(yr, {})
        chg = f"  ({pct(yoy['net_income_growth_pct'])} YoY)" if yoy else "  (base year)"
        rows.append(f"  FY{yr}: {fmt_m(d['net_income']):>12}  Margin: {d['net_profit_margin_pct']:.2f}%{chg}")
    cagr = COMPANIES[company]["cagr_2023_2025"]["net_income"]
    risk = COMPANIES[company].get("risk_flag")
    risk_block = f"\n\n  ⚠️  Risk Note: {risk}" if risk else ""
    return (
        f"💰  {company} — Net Income Trend FY2023–FY2025\n"
        + "\n".join(rows)
        + f"\n\n  • 2-Year CAGR: {cagr:+.2f}%"
        + risk_block
    )

def _net_income_all(year: str) -> str:
    lines = ["💰  Net Income — All Companies"]
    lines.append(f"  FY{year} | USD Millions\n  {'─'*46}")
    for co in ["Microsoft", "Apple", "Tesla"]:
        d = COMPANIES[co]["annual"][year]
        lines.append(f"  {co:<12}: {fmt_m(d['net_income']):>12}  Margin: {d['net_profit_margin_pct']:.2f}%")
    lines.append("\n  📌 Microsoft leads on net income growth; Tesla shows severe margin compression.")
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Balance sheet / assets / liabilities
# ─────────────────────────────────────────────
def _balance_sheet(company: str, year: str) -> str:
    d = COMPANIES[company]["annual"][year]
    return (
        f"🏦  {company} — Balance Sheet FY{year}\n"
        f"  • Total Assets      : {fmt_m(d['total_assets'])}\n"
        f"  • Total Liabilities : {fmt_m(d['total_liabilities'])}\n"
        f"  • Equity            : {fmt_m(d['equity'])}\n"
        f"  • Debt-to-Equity    : {d['debt_to_equity']:.3f}x"
    )


# ─────────────────────────────────────────────
#  Debt-to-equity
# ─────────────────────────────────────────────
def _dte(company: str, year: str) -> str:
    d   = COMPANIES[company]["annual"][year]
    dte = d["debt_to_equity"]
    risk = COMPANIES[company].get("risk_flag")
    note = f"\n\n  ⚠️  Context: {risk}" if risk and company == "Apple" else ""
    return (
        f"📐  {company} — Debt-to-Equity Ratio FY{year}\n"
        f"  • D/E Ratio  : {dte:.3f}x\n"
        f"  • Total Liabilities : {fmt_m(d['total_liabilities'])}\n"
        f"  • Equity            : {fmt_m(d['equity'])}"
        f"{note}"
    )

def _dte_all(year: str) -> str:
    lines = ["📐  Debt-to-Equity — All Companies"]
    lines.append(f"  FY{year}\n  {'─'*40}")
    for co in ["Microsoft", "Tesla", "Apple"]:
        d = COMPANIES[co]["annual"][year]
        lines.append(f"  {co:<12}: {d['debt_to_equity']:.3f}x")
    lines.append(
        "\n  ⚠️  Apple's high D/E reflects a deliberate share buyback strategy, not financial distress.\n"
        "  Tesla maintains the cleanest balance sheet (<0.7x D/E)."
    )
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Operating cash flow
# ─────────────────────────────────────────────
def _ocf(company: str, year: str) -> str:
    d   = COMPANIES[company]["annual"][year]
    yoy = COMPANIES[company]["yoy"].get(year, {})
    ocf = d["operating_cash_flow"]
    cc  = d["cash_conversion_pct"]
    change_txt = f"\n  • YoY Change         : {pct(yoy['ocf_growth_pct'])}" if yoy else ""
    return (
        f"💳  {company} — Operating Cash Flow FY{year}\n"
        f"  • Operating Cash Flow: {fmt_m(ocf)}  ({fmt_b(ocf)})\n"
        f"  • Cash Conversion %  : {cc:.1f}%  (OCF / Net Income)"
        f"{change_txt}\n"
        f"\n  💡 Cash conversion >100% means the company collects more cash than its reported earnings."
    )

def _ocf_all(year: str) -> str:
    lines = ["💳  Operating Cash Flow — All Companies"]
    lines.append(f"  FY{year} | USD Millions\n  {'─'*46}")
    for co in ["Microsoft", "Apple", "Tesla"]:
        d = COMPANIES[co]["annual"][year]
        lines.append(f"  {co:<12}: {fmt_m(d['operating_cash_flow']):>12}  Cash Conversion: {d['cash_conversion_pct']:.1f}%")
    lines.append("\n  📌 Apple generates the highest absolute operating cash flow (>$110B/year).")
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Profit margin
# ─────────────────────────────────────────────
def _margin(company: str, year: str) -> str:
    d = COMPANIES[company]["annual"][year]
    return (
        f"📉  {company} — Net Profit Margin FY{year}\n"
        f"  • Net Profit Margin : {d['net_profit_margin_pct']:.2f}%\n"
        f"  • Revenue           : {fmt_m(d['total_revenue'])}\n"
        f"  • Net Income        : {fmt_m(d['net_income'])}"
    )

def _margin_trend(company: str) -> str:
    rows = []
    for yr in YEARS:
        d = COMPANIES[company]["annual"][yr]
        rows.append(f"  FY{yr}: {d['net_profit_margin_pct']:.2f}%")
    return (
        f"📉  {company} — Net Profit Margin Trend FY2023–FY2025\n"
        + "\n".join(rows)
        + f"\n\n  • {COMPANIES[company]['narrative'].split('.')[1].strip() if '.' in COMPANIES[company]['narrative'] else ''}"
    )

def _margin_all(year: str) -> str:
    lines = ["📉  Net Profit Margin — All Companies"]
    lines.append(f"  FY{year}\n  {'─'*40}")
    for co in ["Microsoft", "Apple", "Tesla"]:
        d = COMPANIES[co]["annual"][year]
        lines.append(f"  {co:<12}: {d['net_profit_margin_pct']:.2f}%")
    lines.append("\n  📌 Microsoft leads on margin growth; Tesla's margin has collapsed below 5%.")
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Cross-company comparison table
# ─────────────────────────────────────────────
def _compare_all(year: str) -> str:
    ms = COMPANIES["Microsoft"]["annual"][year]
    ts = COMPANIES["Tesla"]["annual"][year]
    ap = COMPANIES["Apple"]["annual"][year]
    header = f"{'Metric':<26} {'Microsoft':>14} {'Tesla':>12} {'Apple':>14}"
    sep    = "─" * 68
    def row(label, key, fmt=fmt_m):
        return f"  {label:<26} {fmt(ms[key]):>14} {fmt(ts[key]):>12} {fmt(ap[key]):>14}"
    def row_pct(label, key):
        return f"  {label:<26} {ms[key]:>13.2f}% {ts[key]:>11.2f}% {ap[key]:>13.2f}%"
    def row_raw(label, key, suffix="x"):
        return f"  {label:<26} {ms[key]:>13.3f}{suffix} {ts[key]:>11.3f}{suffix} {ap[key]:>13.3f}{suffix}"
    return (
        f"📋  Cross-Company Comparison — FY{year}\n"
        f"  {header}\n  {sep}\n"
        + row("Total Revenue", "total_revenue") + "\n"
        + row("Net Income", "net_income") + "\n"
        + row("Total Assets", "total_assets") + "\n"
        + row("Operating Cash Flow", "operating_cash_flow") + "\n"
        + row_pct("Net Profit Margin", "net_profit_margin_pct") + "\n"
        + row_raw("Debt-to-Equity", "debt_to_equity") + "\n"
        + "\n  🟢 Microsoft: strong growth  |  🟡 Apple: stable/mature  |  🔴 Tesla: margin crisis"
    )


# ─────────────────────────────────────────────
#  3-year trend table (all companies)
# ─────────────────────────────────────────────
def _full_trend(company: str) -> str:
    lines = [f"📊  {company} — Full 3-Year Financial Trend\n"]
    hdr = f"  {'Metric':<28} {'FY2023':>12} {'FY2024':>12} {'FY2025':>12}"
    sep = "  " + "─" * 64
    lines.append(hdr)
    lines.append(sep)
    metrics = [
        ("Total Revenue", "total_revenue", fmt_m),
        ("Net Income", "net_income", fmt_m),
        ("Total Assets", "total_assets", fmt_m),
        ("Total Liabilities", "total_liabilities", fmt_m),
        ("Equity", "equity", fmt_m),
        ("Operating Cash Flow", "operating_cash_flow", fmt_m),
    ]
    for label, key, fmtfn in metrics:
        vals = [fmtfn(COMPANIES[company]["annual"][yr][key]) for yr in YEARS]
        lines.append(f"  {label:<28} {vals[0]:>12} {vals[1]:>12} {vals[2]:>12}")
    lines.append(sep)
    pct_metrics = [
        ("Net Profit Margin %", "net_profit_margin_pct"),
        ("Debt-to-Equity (x)", "debt_to_equity"),
    ]
    for label, key in pct_metrics:
        vals = [f"{COMPANIES[company]['annual'][yr][key]:.2f}" for yr in YEARS]
        lines.append(f"  {label:<28} {vals[0]:>12} {vals[1]:>12} {vals[2]:>12}")
    cagr_rev = COMPANIES[company]["cagr_2023_2025"]["revenue"]
    cagr_ni  = COMPANIES[company]["cagr_2023_2025"]["net_income"]
    lines.append(f"\n  • Revenue CAGR (2023–2025)    : {cagr_rev:+.2f}%")
    lines.append(f"  • Net Income CAGR (2023–2025) : {cagr_ni:+.2f}%")
    risk = COMPANIES[company].get("risk_flag")
    if risk:
        lines.append(f"\n  ⚠️  {risk}")
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  FY2025 Snapshot (executive summary)
# ─────────────────────────────────────────────
def _snapshot() -> str:
    lines = [
        "🏆  FY2025 Executive Snapshot — Microsoft vs Apple vs Tesla\n",
        f"  {'Company':<12} {'Revenue':>10} {'Net Income':>12} {'Margin':>8} {'D/E':>8} {'OCF':>12}",
        "  " + "─" * 64,
    ]
    ratings = {"Microsoft": "🟢 Strong", "Apple": "🟡 Stable", "Tesla": "🔴 Decline"}
    for co in ["Microsoft", "Apple", "Tesla"]:
        d = COMPANIES[co]["annual"]["2025"]
        lines.append(
            f"  {co:<12} {fmt_b(d['total_revenue']):>10} {fmt_b(d['net_income']):>12}"
            f" {d['net_profit_margin_pct']:>7.1f}% {d['debt_to_equity']:>7.2f}x"
            f" {fmt_b(d['operating_cash_flow']):>12}  {ratings[co]}"
        )
    lines.append(
        "\n  📌 Key Takeaways:"
        "\n  • Microsoft: Strongest revenue growth (CAGR +15.3%), expanding margins, best earnings quality."
        "\n  • Apple: Highest absolute revenue ($416B) and cash flow, stable margins, high D/E (buybacks)."
        "\n  • Tesla: Revenue stagnation, net income down ~74% FY2023→FY2025, margin crisis."
    )
    return "\n".join(lines)


# ─────────────────────────────────────────────
#  Narrative / analyst notes
# ─────────────────────────────────────────────
def _narrative(company: str) -> str:
    narr = COMPANIES[company]["narrative"]
    risk = COMPANIES[company].get("risk_flag")
    risk_block = f"\n\n  ⚠️  Risk Flag: {risk}" if risk else ""
    return (
        f"📝  {company} — Analyst Notes\n\n"
        f"  {narr}"
        f"{risk_block}"
    )


# ─────────────────────────────────────────────
#  Help
# ─────────────────────────────────────────────
def _help() -> str:
    return (
        "🤖  GFC Financial Chatbot — Supported Queries\n"
        "─────────────────────────────────────────────\n"
        "  Companies covered : Microsoft (MSFT), Tesla (TSLA), Apple (AAPL)\n"
        "  Years covered     : FY2023, FY2024, FY2025\n\n"
        "  REVENUE\n"
        "  • 'What is Microsoft revenue?'  / 'Apple revenue 2024'\n"
        "  • 'Revenue trend for Tesla'\n"
        "  • 'Compare revenue across all companies'\n\n"
        "  NET INCOME / PROFIT\n"
        "  • 'What is Tesla net income?'  / 'Net income 2023 for Apple'\n"
        "  • 'Net income trend for Microsoft'\n"
        "  • 'Compare net income all companies 2025'\n\n"
        "  MARGINS\n"
        "  • 'What is the profit margin for Apple?'\n"
        "  • 'Profit margin trend for Microsoft'\n"
        "  • 'Compare margins across all companies'\n\n"
        "  BALANCE SHEET\n"
        "  • 'Balance sheet for Tesla 2024'\n"
        "  • 'What are Microsoft total assets?'\n\n"
        "  DEBT-TO-EQUITY\n"
        "  • 'Debt to equity ratio for Apple'\n"
        "  • 'Compare D/E across all companies'\n\n"
        "  CASH FLOW\n"
        "  • 'Operating cash flow for Microsoft'\n"
        "  • 'Compare cash flow all companies 2025'\n\n"
        "  SUMMARIES & COMPARISONS\n"
        "  • 'Full financial summary for Tesla'\n"
        "  • 'Compare all metrics for 2025'\n"
        "  • 'FY2025 snapshot'\n"
        "  • 'Analyst notes on Apple'\n\n"
        "  Type 'exit' or 'quit' to leave."
    )


# ─────────────────────────────────────────────
#  Core dispatcher
# ─────────────────────────────────────────────
def financial_chatbot(user_query: str) -> str:
    """Route a user query to the correct response generator."""
    q = user_query.strip()

    if not q:
        return "Please enter a financial question. Type 'help' to see available queries."

    if _contains(q, "help", "what can you", "commands", "options", "what do you"):
        return _help()

    company = _detect_company(q)
    year    = _detect_year(q)
    all_co  = _contains(q, "all companies", "all three", "compare all", "across all", "all company")

    # ── Snapshot / executive summary ────────────────────────────────────────
    if _contains(q, "snapshot", "executive summary", "fy2025 snapshot", "overview all"):
        return _snapshot()

    # ── Full 3-year trend for one company ──────────────────────────────────
    if company and _contains(q, "full", "all metrics", "full summary", "complete", "everything"):
        return _full_trend(company)

    # ── Full comparison table ──────────────────────────────────────────────
    if all_co and _contains(q, "compare", "comparison"):
        return _compare_all(year)

    # ── Revenue ───────────────────────────────────────────────────────────
    if _contains(q, "revenue", "sales", "top line", "top-line"):
        if company and _contains(q, "trend", "over the year", "3 year", "three year", "history"):
            return _revenue_trend(company)
        if company:
            return _revenue(company, year)
        return _revenue_all(year)

    # ── Net income ────────────────────────────────────────────────────────
    if _contains(q, "net income", "net profit", "bottom line", "earnings"):
        if company and _contains(q, "trend", "over the year", "3 year", "history", "change"):
            return _net_income_trend(company)
        if company:
            return _net_income(company, year)
        return _net_income_all(year)

    # ── Profit margin ─────────────────────────────────────────────────────
    if _contains(q, "margin", "profit margin", "net margin"):
        if company and _contains(q, "trend", "over the year", "3 year", "history"):
            return _margin_trend(company)
        if company:
            return _margin(company, year)
        return _margin_all(year)

    # ── Balance sheet / assets / liabilities ─────────────────────────────
    if _contains(q, "balance sheet", "total assets", "total liabilities", "assets", "liabilities"):
        if company:
            return _balance_sheet(company, year)
        return _all_companies_row("total_assets", year, "📊  Total Assets")

    # ── Debt-to-equity ────────────────────────────────────────────────────
    if _contains(q, "debt to equity", "d/e", "debt-to-equity", "leverage"):
        if company:
            return _dte(company, year)
        return _dte_all(year)

    # ── Operating cash flow ───────────────────────────────────────────────
    if _contains(q, "cash flow", "operating cash", "ocf", "cash from operations"):
        if company:
            return _ocf(company, year)
        return _ocf_all(year)

    # ── Narrative / analyst notes ─────────────────────────────────────────
    if _contains(q, "analyst", "narrative", "insight", "note", "summary", "about"):
        if company:
            return _narrative(company)
        return _snapshot()

    # ── Per-company summary without specific metric ───────────────────────
    if company:
        return _company_year_summary(company, year)

    # ── Fallback ──────────────────────────────────────────────────────────
    return (
        "❓  I couldn't identify a company or metric in your question.\n"
        "   I cover Microsoft, Tesla, and Apple for FY2023–FY2025.\n"
        "   Type 'help' to see the full list of supported queries."
    )


# ─────────────────────────────────────────────
#  CLI entry point
# ─────────────────────────────────────────────
def main():
    print("=" * 65)
    print("  🏦  GFC AI Financial Chatbot  |  BCG GenAI Consulting")
    print("=" * 65)
    print("  Companies : Microsoft (MSFT) | Tesla (TSLA) | Apple (AAPL)")
    print("  Data      : FY2023 – FY2025  (SEC EDGAR 10-K filings)")
    print(f"  Session   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 65)
    print("  Type 'help' to see available queries, or 'exit' to quit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nChatbot: Goodbye! 👋")
            break

        if user_input.lower() in {"exit", "quit", "bye", "goodbye"}:
            print("Chatbot: Thank you for using the GFC Financial Chatbot. Goodbye! 👋")
            break

        response = financial_chatbot(user_input)
        print(f"\nChatbot:\n{response}\n")
        print("-" * 65)


if __name__ == "__main__":
    main()
