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

import os
import sys
import json
from datetime import datetime, date
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError

FRED_API_KEY = os.getenv("FRED_API_KEY")
FRED_BASE = "https://api.stlouisfed.org/fred/series/observations"

# --- Series IDs (FRED)
SERIES = {
    "IG_OAS":        ("BAMLC0A0CM", "IG Corporate Spread (OAS)", "%"),
    "HY_OAS":        ("BAMLH0A0HYM2", "High Yield Spread (OAS)", "%"),
    "IT_10Y":        ("IRLTLT01ITM156N", "Italy 10Y Yield (Monthly)", "%"),
    "DE_10Y":        ("IRLTLT01DEM156N", "Germany 10Y Yield (Monthly)", "%"),
    "TED":           ("TEDRATE", "TED Spread", "%"),
    "REAL_1Y":       ("REAINTRATREARAT1YE", "US 1Y Real Yield", "%"),
    "REAL_10Y":      ("DFII10", "US 10Y Real Yield (TIPS, CMT)", "%"),
    "CPI_US":        ("CPIAUCSL", "US CPI (All Items, SA, monthly index)", "Index"),
}

# --- Thresholds for Score 1 (safe) and Score 5 (crisis)
THRESHOLDS = {
    "IG_OAS":   {"safe": 0.75, "crisis": 1.50},
    "HY_OAS":   {"safe": 3.50, "crisis": 8.00},
    "BTP_BUND": {"safe": 1.00, "crisis": 3.00},
    "TED":      {"safe": 0.30, "crisis": 1.00},
}

def fred_series(series_id: str, observation_start: str = "1990-01-01"):
    """Return list of (date, value) tuples sorted ascending; skips '.' values."""
    if not FRED_API_KEY:
        raise RuntimeError("FRED_API_KEY not set. Get one free and set env var FRED_API_KEY.")
    params = {
        "series_id": series_id,
        "api_key": FRED_API_KEY.strip(),
        "file_type": "json",
        "observation_start": observation_start,
    }
    url = f"{FRED_BASE}?{urlencode(params)}"
    try:
        req = Request(url, headers={"User-Agent": "python-urllib/3 risk-snapshot"})
        with urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"FRED HTTP {e.code} for {series_id} -> {body.strip()} | URL={url}") from None
    except URLError as e:
        raise RuntimeError(f"Network error calling FRED for {series_id}: {e}") from None

    out = []
    for obs in data.get("observations", []):
        val = obs.get("value")
        if val is None or val == ".":
            continue
        try:
            v = float(val)
        except ValueError:
            continue
        out.append((datetime.strptime(obs["date"], "%Y-%m-%d").date(), v))
    out.sort(key=lambda x: x[0])
    if not out:
        raise RuntimeError(f"No numeric observations for {series_id} | URL={url}")
    return out

def latest_value(series):
    return series[-1]

def value_months_ago(series, months_back: int, ref_date: date | None = None):
    if ref_date is None:
        ref_date = series[-1][0]
    y, m = ref_date.year, ref_date.month
    m -= months_back
    while m <= 0:
        m += 12
        y -= 1
    from calendar import monthrange
    last_day = monthrange(y, m)[1]
    month_end = date(y, m, last_day)
    for d, v in reversed(series):
        if d <= month_end:
            return d, v
    return series[0]

def change(series, months: int):
    """Return absolute change over `months` (latest minus value months ago) in percentage points."""
    d_latest, v_latest = latest_value(series)
    _, v_old = value_months_ago(series, months, d_latest)
    return v_latest - v_old

def score_linear(value, safe, crisis):
    if value <= safe:
        return 1.0
    if value >= crisis:
        return 5.0
    return 1.0 + 4.0 * (value - safe) / (crisis - safe)

def fmt_pct(x):
    return f"{x:.2f}%"

def fmt_pct_change(x):
    """Format change as signed percent, e.g. +0.19 % or −0.07 %."""
    sign = "+" if x >= 0 else "−"  # Unicode minus
    return f"{sign}{abs(x):.2f} %"

def build_btp_bund_series(it_series, de_series):
    def by_ym(s):
        dd = {}
        for d, v in s:
            key = (d.year, d.month)
            if key not in dd or d > dd[key][0]:
                dd[key] = (d, v)
        return dd
    it = by_ym(it_series)
    de = by_ym(de_series)
    common_keys = sorted(set(it.keys()) & set(de.keys()))
    out = []
    for (y, m) in common_keys:
        d_it, v_it = it[(y, m)]
        d_de, v_de = de[(y, m)]
        d = max(d_it, d_de)
        out.append((d, v_it - v_de))
    out.sort(key=lambda x: x[0])
    return out

def build_cpi_yoy_series(cpi_series):
    """Convert monthly CPI index into YoY% series."""
    out = []
    by_date = {d: v for d, v in cpi_series}
    for d, v in cpi_series:
        prev_year = date(d.year - 1, d.month, 1)
        if prev_year in by_date:
            v_last_year = by_date[prev_year]
            yoy = (v / v_last_year - 1.0) * 100.0
            out.append((d, yoy))
    out.sort(key=lambda x: x[0])
    return out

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
        ig_series     = fred_series(SERIES["IG_OAS"][0])
        hy_series     = fred_series(SERIES["HY_OAS"][0])
        it_series     = fred_series(SERIES["IT_10Y"][0])
        de_series     = fred_series(SERIES["DE_10Y"][0])
        ted_series    = fred_series(SERIES["TED"][0])
        real1_series  = fred_series(SERIES["REAL_1Y"][0])
        real10_series = fred_series(SERIES["REAL_10Y"][0])
        cpi_series    = fred_series(SERIES["CPI_US"][0])

        btp_bund_series = build_btp_bund_series(it_series, de_series)
        cpi_yoy_series  = build_cpi_yoy_series(cpi_series)

        d_ig, ig     = latest_value(ig_series)
        d_hy, hy     = latest_value(hy_series)
        d_bb, bb     = latest_value(btp_bund_series)
        d_ted, ted   = latest_value(ted_series)
        d_r1, r1     = latest_value(real1_series)
        d_r10, r10   = latest_value(real10_series)
        d_cpi, cpi   = latest_value(cpi_yoy_series)

        rows = []
        for name, val, d, thr_key, series in [
            ("IG Corporate Spread (OAS)", ig, d_ig, "IG_OAS", ig_series),
            ("High Yield Spread (OAS)", hy, d_hy, "HY_OAS", hy_series),
            ("Italy–Germany 10Y Spread", bb, d_bb, "BTP_BUND", btp_bund_series),
            ("TED Spread", ted, d_ted, "TED", ted_series),
        ]:
            rows.append({
                "Indicator": name,
                "Current": fmt_pct(val),
                "Risk": f"{score_linear(val, THRESHOLDS[thr_key]['safe'], THRESHOLDS[thr_key]['crisis']):.1f}",
                "Score=1 at": fmt_pct(THRESHOLDS[thr_key]['safe']),
                "Score=5 at": fmt_pct(THRESHOLDS[thr_key]['crisis']),
                "12m Δ": fmt_pct_change(change(series, 12)),
                "6m Δ":  fmt_pct_change(change(series, 6)),
                "3m Δ":  fmt_pct_change(change(series, 3)),
                "As of": d.isoformat(),
            })

        # Real yields (Risk left empty)
        rows.append({
            "Indicator": "Real 1Y Rate (REAINTRATREARAT1YE)",
            "Current": fmt_pct(r1),
            "Risk": "",
            "Score=1 at": "",
            "Score=5 at": "",
            "12m Δ": fmt_pct_change(change(real1_series, 12)),
            "6m Δ":  fmt_pct_change(change(real1_series, 6)),
            "3m Δ":  fmt_pct_change(change(real1_series, 3)),
            "As of": d_r1.isoformat(),
        })
        rows.append({
            "Indicator": "Real 10Y Rate (DFII10)",
            "Current": fmt_pct(r10),
            "Risk": "",
            "Score=1 at": "",
            "Score=5 at": "",
            "12m Δ": fmt_pct_change(change(real10_series, 12)),
            "6m Δ":  fmt_pct_change(change(real10_series, 6)),
            "3m Δ":  fmt_pct_change(change(real10_series, 3)),
            "As of": d_r10.isoformat(),
        })

        # CPI YoY (computed)
        rows.append({
            "Indicator": "US CPI Inflation YoY (CPIAUCSL)",
            "Current": fmt_pct(cpi),
            "Risk": "",
            "Score=1 at": "",
            "Score=5 at": "",
            "12m Δ": fmt_pct_change(change(cpi_yoy_series, 12)),
            "6m Δ":  fmt_pct_change(change(cpi_yoy_series, 6)),
            "3m Δ":  fmt_pct_change(change(cpi_yoy_series, 3)),
            "As of": d_cpi.isoformat(),
        })

        print_table(rows)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
