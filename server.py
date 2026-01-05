#!/usr/bin/env python3
"""
FastAPI backend for Financial Risk Monitor
Serves the latest financial indicators table data via API
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
from datetime import date, datetime, timedelta

from sources import (
    FredIGOAS, FredHYOAS, FredIT10Y, FredDE10Y, FredTED,
    FredReal1Y, FredReal10Y, FredCPIUS,
    FredCreditCardBalances, FredCreditCardDelinquency
)
from outputs import RiskScoredOutput, SimpleOutput
from outputs.utils import build_btp_bund_series, build_cpi_yoy_series, get_monthly_snapshots

app = FastAPI(title="Financial Risk Monitor API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (HTML, CSS, JS)
# Note: We'll serve index.html from root, but other static assets can go in /static

# --- Thresholds for Score 1 (safe) and Score 5 (crisis)
THRESHOLDS = {
    "IG_OAS":   {"safe": 0.75, "crisis": 1.50},
    "HY_OAS":   {"safe": 3.50, "crisis": 8.00},
    "BTP_BUND": {"safe": 1.00, "crisis": 3.00},
    "TED":      {"safe": 0.30, "crisis": 1.00},
}


def fetch_table_data(ref_date: Optional[date] = None) -> List[Dict[str, Any]]:
    """Fetch and process all financial indicators, returning table rows.
    
    Args:
        ref_date: Reference date for historical view (None = latest data)
    """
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
            crisis_threshold=THRESHOLDS["IG_OAS"]["crisis"],
            ref_date=ref_date
        ))
        rows.append(risk_output.process(
            "High Yield Spread (OAS)",
            hy_series,
            safe_threshold=THRESHOLDS["HY_OAS"]["safe"],
            crisis_threshold=THRESHOLDS["HY_OAS"]["crisis"],
            ref_date=ref_date
        ))
        rows.append(risk_output.process(
            "Italy–Germany 10Y Spread",
            btp_bund_series,
            safe_threshold=THRESHOLDS["BTP_BUND"]["safe"],
            crisis_threshold=THRESHOLDS["BTP_BUND"]["crisis"],
            ref_date=ref_date
        ))
        rows.append(risk_output.process(
            "TED Spread",
            ted_series,
            safe_threshold=THRESHOLDS["TED"]["safe"],
            crisis_threshold=THRESHOLDS["TED"]["crisis"],
            ref_date=ref_date
        ))

        # Process indicators without risk scoring
        rows.append(simple_output.process(
            "Real 1Y Rate (REAINTRATREARAT1YE)",
            real1_series,
            ref_date=ref_date
        ))
        rows.append(simple_output.process(
            "Real 10Y Rate (DFII10)",
            real10_series,
            ref_date=ref_date
        ))
        rows.append(simple_output.process(
            "US CPI Inflation YoY (CPIAUCSL)",
            cpi_yoy_series,
            ref_date=ref_date
        ))
        rows.append(simple_output.process(
            "Credit Card Balances, All Commercial Banks (CCLACBW027SBOG)",
            credit_card_balances_series,
            ref_date=ref_date,
            unit="billions"
        ))
        rows.append(simple_output.process(
            "Credit Card Delinquency Rate, All Commercial Banks (DRCCLACBS)",
            credit_card_delinquency_series,
            ref_date=ref_date
        ))

        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching data: {str(e)}")


@app.get("/")
async def read_root():
    """Serve the main HTML page."""
    return FileResponse("static/index.html", media_type="text/html")


@app.get("/api/table")
async def get_table(date_str: Optional[str] = None):
    """API endpoint to get the latest financial indicators table data.
    
    Args:
        date_str: Optional date string in YYYY-MM-DD format for historical view
    """
    ref_date = None
    if date_str:
        try:
            ref_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    rows = fetch_table_data(ref_date=ref_date)
    return {"rows": rows}


@app.get("/api/monthly-snapshots")
async def get_monthly_snapshots_endpoint():
    """API endpoint to get all monthly snapshots for the past 5 years.
    Returns data for each month (0-60 months ago, where 60 = 5 years ago, 0 = current month).
    """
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

        # Get monthly snapshots
        ig_monthly = get_monthly_snapshots(ig_series)
        hy_monthly = get_monthly_snapshots(hy_series)
        btp_bund_monthly = get_monthly_snapshots(btp_bund_series)
        ted_monthly = get_monthly_snapshots(ted_series)
        real1_monthly = get_monthly_snapshots(real1_series)
        real10_monthly = get_monthly_snapshots(real10_series)
        cpi_yoy_monthly = get_monthly_snapshots(cpi_yoy_series)
        credit_card_balances_monthly = get_monthly_snapshots(credit_card_balances_series)
        credit_card_delinquency_monthly = get_monthly_snapshots(credit_card_delinquency_series)

        # Initialize output plugins
        risk_output = RiskScoredOutput()
        simple_output = SimpleOutput()

        # Get all available months (use the series with most data points)
        all_months = sorted(set(
            [d for d, _ in ig_monthly] +
            [d for d, _ in hy_monthly] +
            [d for d, _ in btp_bund_monthly] +
            [d for d, _ in ted_monthly] +
            [d for d, _ in real1_monthly] +
            [d for d, _ in real10_monthly] +
            [d for d, _ in cpi_yoy_monthly] +
            [d for d, _ in credit_card_balances_monthly] +
            [d for d, _ in credit_card_delinquency_monthly]
        ))

        # Limit to last 60 months (5 years)
        today = date.today()
        five_years_ago = today - timedelta(days=5*365)
        all_months = [d for d in all_months if d >= five_years_ago]
        all_months = sorted(all_months)[-60:]  # Take last 60 months

        # Build snapshots for each month
        # Index 0 = most recent month, higher index = older months
        snapshots = {}
        for month_idx, month_date in enumerate(reversed(all_months)):
            rows = []
            
            # Process indicators with risk scoring
            rows.append(risk_output.process(
                "IG Corporate Spread (OAS)",
                ig_monthly,
                safe_threshold=THRESHOLDS["IG_OAS"]["safe"],
                crisis_threshold=THRESHOLDS["IG_OAS"]["crisis"],
                ref_date=month_date
            ))
            rows.append(risk_output.process(
                "High Yield Spread (OAS)",
                hy_monthly,
                safe_threshold=THRESHOLDS["HY_OAS"]["safe"],
                crisis_threshold=THRESHOLDS["HY_OAS"]["crisis"],
                ref_date=month_date
            ))
            rows.append(risk_output.process(
                "Italy–Germany 10Y Spread",
                btp_bund_monthly,
                safe_threshold=THRESHOLDS["BTP_BUND"]["safe"],
                crisis_threshold=THRESHOLDS["BTP_BUND"]["crisis"],
                ref_date=month_date
            ))
            rows.append(risk_output.process(
                "TED Spread",
                ted_monthly,
                safe_threshold=THRESHOLDS["TED"]["safe"],
                crisis_threshold=THRESHOLDS["TED"]["crisis"],
                ref_date=month_date
            ))

            # Process indicators without risk scoring
            rows.append(simple_output.process(
                "Real 1Y Rate (REAINTRATREARAT1YE)",
                real1_monthly,
                ref_date=month_date
            ))
            rows.append(simple_output.process(
                "Real 10Y Rate (DFII10)",
                real10_monthly,
                ref_date=month_date
            ))
            rows.append(simple_output.process(
                "US CPI Inflation YoY (CPIAUCSL)",
                cpi_yoy_monthly,
                ref_date=month_date
            ))
            rows.append(simple_output.process(
                "Credit Card Balances, All Commercial Banks (CCLACBW027SBOG)",
                credit_card_balances_monthly,
                ref_date=month_date,
                unit="billions"
            ))
            rows.append(simple_output.process(
                "Credit Card Delinquency Rate, All Commercial Banks (DRCCLACBS)",
                credit_card_delinquency_monthly,
                ref_date=month_date
            ))

            # Store by month index (0 = most recent, higher = older)
            snapshots[month_idx] = {
                "date": month_date.isoformat(),
                "rows": rows
            }

        return {
            "snapshots": snapshots,
            "total_months": len(all_months),
            "oldest_date": all_months[0].isoformat() if all_months else None,
            "newest_date": all_months[-1].isoformat() if all_months else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching monthly snapshots: {str(e)}")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

