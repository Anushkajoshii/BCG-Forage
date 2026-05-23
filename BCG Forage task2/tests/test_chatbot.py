"""
Test Suite for GFC Financial Chatbot v2.0
==========================================
Real data: Microsoft, Tesla, Apple — FY2023 to FY2025
"""

import sys, os, json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from chatbot import financial_chatbot

TEST_CASES = [
    # ── Revenue ──────────────────────────────────────────────────────────
    ("Microsoft Revenue 2025",       "What is Microsoft revenue?",                      "281,724"),
    ("Tesla Revenue 2024",           "Tesla revenue 2024",                              "97,690"),
    ("Apple Revenue 2023",           "Apple revenue 2023",                              "383,285"),
    ("Microsoft Revenue Trend",      "Revenue trend for Microsoft",                     "CAGR"),
    ("Tesla Revenue Trend",          "Revenue trend for Tesla",                         "FY2023"),
    ("All Companies Revenue 2025",   "Compare revenue across all companies",            "Microsoft"),

    # ── Net income ────────────────────────────────────────────────────────
    ("Microsoft Net Income 2025",    "What is Microsoft net income?",                   "101,832"),
    ("Tesla Net Income 2024",        "Tesla net income 2024",                           "7,153"),
    ("Apple Net Income 2023",        "What is Apple net income 2023?",                  "96,995"),
    ("Tesla Net Income Trend",       "Net income trend for Tesla",                      "CAGR"),
    ("All Net Income 2025",          "Compare net income all companies",                "Microsoft"),
    ("Tesla Net Income Change",      "How has net income changed for Tesla",            "46"),

    # ── Profit margin ─────────────────────────────────────────────────────
    ("Microsoft Margin 2025",        "What is the profit margin for Microsoft?",        "36.15"),
    ("Apple Margin Trend",           "Profit margin trend for Apple",                   "FY2023"),
    ("All Margins 2025",             "Compare margins across all companies",            "Tesla"),

    # ── Balance sheet ─────────────────────────────────────────────────────
    ("Microsoft Balance Sheet 2025", "Balance sheet for Microsoft",                     "619,003"),
    ("Tesla Assets 2024",            "What are Tesla total assets 2024?",               "122,070"),
    ("Apple Liabilities 2025",       "Apple total liabilities 2025",                   "285,508"),

    # ── Debt-to-equity ────────────────────────────────────────────────────
    ("Apple D/E 2025",               "Debt to equity ratio for Apple",                 "3.873"),
    ("Tesla D/E 2024",               "Apple D/E is high right?",                       "buyback"),
    ("All D/E 2025",                 "Compare D/E across all companies",               "Apple"),

    # ── Operating cash flow ───────────────────────────────────────────────
    ("Microsoft OCF 2025",           "Operating cash flow for Microsoft",               "136,162"),
    ("Apple OCF All",                "Compare cash flow all companies",                 "Apple"),
    ("Tesla OCF 2024",               "Tesla operating cash flow 2024",                  "14,923"),

    # ── Full company summary ──────────────────────────────────────────────
    ("Microsoft Full Summary",       "Full financial summary for Microsoft",            "CAGR"),
    ("Tesla Full Summary",       "Full summary for Tesla",                          "earnings deterioration"),
    ("Apple Full Summary",           "Everything for Apple",                            "FY2023"),

    # ── Snapshot / comparison ─────────────────────────────────────────────
    ("FY2025 Snapshot",              "FY2025 snapshot",                                 "Strong"),
    ("All Metrics Comparison",       "Compare all metrics for 2025",                    "Microsoft"),

    # ── Analyst notes ─────────────────────────────────────────────────────
    ("Tesla Analyst Notes",          "Analyst notes on Tesla",                          "margin"),
    ("Apple Analyst Notes",          "Tell me about Apple",                             "buyback"),

    # ── Edge cases ────────────────────────────────────────────────────────
    ("Help",                         "help",                                            "Microsoft"),
    ("Unknown Query",                "What is the weather today?",                      "couldn't identify"),
    ("Empty Query",                  "",                                                "Please enter"),
]


def run_tests():
    results, passed, failed = [], 0, 0
    print("=" * 70)
    print("  GFC Financial Chatbot v2.0 — Test Suite")
    print(f"  Run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    for name, query, expected in TEST_CASES:
        response = financial_chatbot(query)
        ok = expected.lower() in response.lower()
        status = "✅ PASS" if ok else "❌ FAIL"
        passed += ok; failed += (not ok)

        print(f"  {status}  [{name}]")
        if not ok:
            print(f"         Query   : {query!r}")
            print(f"         Expected: {expected!r} not in response")
            print(f"         Got     : {response[:120]!r}...")

        results.append({"test": name, "query": query, "expected": expected,
                        "passed": ok, "response": response})

    total = passed + failed
    print("=" * 70)
    print(f"  Results: {passed}/{total} passed  |  {failed}/{total} failed")
    print("=" * 70)

    out_path = os.path.join(os.path.dirname(__file__), "test_results.json")
    with open(out_path, "w") as f:
        json.dump({"passed": passed, "failed": failed, "total": total, "results": results}, f, indent=2)
    print(f"\n  Full results → {out_path}")
    return failed


if __name__ == "__main__":
    sys.exit(run_tests())
