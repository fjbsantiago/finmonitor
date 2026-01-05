"""Utility functions for processing timeseries data."""

from datetime import date
from typing import List, Tuple
from calendar import monthrange


def latest_value(series: List[Tuple[date, float]]) -> Tuple[date, float]:
    """Return the latest (date, value) tuple from the series."""
    return series[-1]


def value_months_ago(series: List[Tuple[date, float]], months_back: int, ref_date: date | None = None) -> Tuple[date, float]:
    """Return the value from months_back months ago."""
    if ref_date is None:
        ref_date = series[-1][0]
    y, m = ref_date.year, ref_date.month
    m -= months_back
    while m <= 0:
        m += 12
        y -= 1
    last_day = monthrange(y, m)[1]
    month_end = date(y, m, last_day)
    for d, v in reversed(series):
        if d <= month_end:
            return d, v
    return series[0]


def value_at_date(series: List[Tuple[date, float]], target_date: date) -> Tuple[date, float]:
    """Find the value at or before the target date."""
    for d, v in reversed(series):
        if d <= target_date:
            return d, v
    return series[0]  # Return earliest value if target_date is before all data


def change(series: List[Tuple[date, float]], months: int, ref_date: date | None = None) -> float:
    """Return absolute change over `months` (latest minus value months ago) in percentage points."""
    if ref_date is None:
        d_latest, v_latest = latest_value(series)
    else:
        d_latest, v_latest = value_at_date(series, ref_date)
    _, v_old = value_months_ago(series, months, d_latest)
    return v_latest - v_old


def score_linear(value: float, safe: float, crisis: float) -> float:
    """Calculate risk score (1.0 to 5.0) using linear interpolation between safe and crisis thresholds."""
    if value <= safe:
        return 1.0
    if value >= crisis:
        return 5.0
    return 1.0 + 4.0 * (value - safe) / (crisis - safe)


def fmt_pct(x: float) -> str:
    """Format value as percentage."""
    return f"{x:.2f}%"


def fmt_billions(x: float) -> str:
    """Format value in billions of dollars."""
    return f"${x:.2f}B"


def fmt_pct_change(x: float) -> str:
    """Format change as signed percent, e.g. +0.19 % or −0.07 %."""
    sign = "+" if x >= 0 else "−"  # Unicode minus
    return f"{sign}{abs(x):.2f} %"


def build_btp_bund_series(it_series: List[Tuple[date, float]], de_series: List[Tuple[date, float]]) -> List[Tuple[date, float]]:
    """Build Italy-Germany spread series from two yield series."""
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


def build_cpi_yoy_series(cpi_series: List[Tuple[date, float]]) -> List[Tuple[date, float]]:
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


def get_monthly_snapshots(series: List[Tuple[date, float]]) -> List[Tuple[date, float]]:
    """Get one data point per month from a timeseries."""
    monthly = {}
    for d, v in series:
        key = (d.year, d.month)
        if key not in monthly or d > monthly[key][0]:
            monthly[key] = (d, v)
    return sorted(monthly.values(), key=lambda x: x[0])

