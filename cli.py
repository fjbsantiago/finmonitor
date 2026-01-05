#!/usr/bin/env python3
"""
Credit, Sovereign & Liquidity Risk Snapshot (terminal)
- Pulls latest values from FRED
- Computes 1–5 risk scores (linear between safe and crisis thresholds)
- Shows absolute changes over 12m / 6m / 3m (in percentage points, e.g., +0.19 %)
- Prints a compact summary table
- Added:
    • US 1Y and 10Y real yields (REAINTRATREARAT1YE, DFII10)
    • US CPI Inflation YoY computed from monthly CPIAUCSL
"""

import sys

from sources import (
    FredIGOAS, FredHYOAS, FredIT10Y, FredDE10Y, FredTED,
    FredReal1Y, FredReal10Y, FredCPIUS,
    FredCreditCardBalances, FredCreditCardDelinquency
)
from outputs import RiskScoredOutput, SimpleOutput
from outputs.utils import build_btp_bund_series, build_cpi_yoy_series

# --- Thresholds for Score 1 (safe) and Score 5 (crisis)
THRESHOLDS = {
    "IG_OAS":   {"safe": 0.75, "crisis": 1.50},
    "HY_OAS":   {"safe": 3.50, "crisis": 8.00},
    "BTP_BUND": {"safe": 1.00, "crisis": 3.00},
    "TED":      {"safe": 0.30, "crisis": 1.00},
}

def print_table(rows):
    headers = ["Indicator", "Current", "Risk", "Score=1 at", "Score=5 at",
               "12m Δ", "6m Δ", "3m Δ", "As of"]
    widths = {h: max(len(h), *(len(str(r[h])) for r in rows)) for h in headers}
    line = " | ".join(h.ljust(widths[h]) for h in headers)
    sep = "-+-".join("-" * widths[h] for h in headers)
    print(line)
    print(sep)
    for r in rows:
        print(" | ".join(str(r[h]).ljust(widths[h]) for h in headers))

def main():
    try:
        # Initialize source plugins
        ig_source = FredIGOAS()
        hy_source = FredHYOAS()
        it_source = FredIT10Y()
        de_source = FredDE10Y()
        ted_source = FredTED()
        real1_source = FredReal1Y()
        real10_source = FredReal10Y()
        cpi_source = FredCPIUS()
        credit_card_balances_source = FredCreditCardBalances()
        credit_card_delinquency_source = FredCreditCardDelinquency()

        # Fetch timeseries data
        ig_series = ig_source.fetch_timeseries()
        hy_series = hy_source.fetch_timeseries()
        it_series = it_source.fetch_timeseries()
        de_series = de_source.fetch_timeseries()
        ted_series = ted_source.fetch_timeseries()
        real1_series = real1_source.fetch_timeseries()
        real10_series = real10_source.fetch_timeseries()
        cpi_series = cpi_source.fetch_timeseries()
        credit_card_balances_series = credit_card_balances_source.fetch_timeseries()
        credit_card_delinquency_series = credit_card_delinquency_source.fetch_timeseries()

        # Build derived series
        btp_bund_series = build_btp_bund_series(it_series, de_series)
        cpi_yoy_series = build_cpi_yoy_series(cpi_series)

        # Initialize output plugins
        risk_output = RiskScoredOutput()
        simple_output = SimpleOutput()

        # Process indicators with risk scoring
        rows = []
        rows.append(risk_output.process(
            "IG Corporate Spread (OAS)",
            ig_series,
            safe_threshold=THRESHOLDS["IG_OAS"]["safe"],
            crisis_threshold=THRESHOLDS["IG_OAS"]["crisis"]
        ))
        rows.append(risk_output.process(
            "High Yield Spread (OAS)",
            hy_series,
            safe_threshold=THRESHOLDS["HY_OAS"]["safe"],
            crisis_threshold=THRESHOLDS["HY_OAS"]["crisis"]
        ))
        rows.append(risk_output.process(
            "Italy–Germany 10Y Spread",
            btp_bund_series,
            safe_threshold=THRESHOLDS["BTP_BUND"]["safe"],
            crisis_threshold=THRESHOLDS["BTP_BUND"]["crisis"]
        ))
        rows.append(risk_output.process(
            "TED Spread",
            ted_series,
            safe_threshold=THRESHOLDS["TED"]["safe"],
            crisis_threshold=THRESHOLDS["TED"]["crisis"]
        ))

        # Process indicators without risk scoring
        rows.append(simple_output.process(
            "Real 1Y Rate (REAINTRATREARAT1YE)",
            real1_series
        ))
        rows.append(simple_output.process(
            "Real 10Y Rate (DFII10)",
            real10_series
        ))
        rows.append(simple_output.process(
            "US CPI Inflation YoY (CPIAUCSL)",
            cpi_yoy_series
        ))
        rows.append(simple_output.process(
            "Credit Card Balances, All Commercial Banks (CCLACBW027SBOG)",
            credit_card_balances_series,
            unit="billions"
        ))
        rows.append(simple_output.process(
            "Credit Card Delinquency Rate, All Commercial Banks (DRCCLACBS)",
            credit_card_delinquency_series
        ))

        print_table(rows)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
