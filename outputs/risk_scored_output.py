"""Output plugin for indicators with risk scoring."""

from typing import Dict, Any, List, Tuple
from datetime import date

from .base import OutputPlugin
from .utils import latest_value, value_at_date, change, score_linear, fmt_pct, fmt_pct_change


class RiskScoredOutput(OutputPlugin):
    """Output plugin for indicators that have risk scores based on thresholds."""
    
    def process(self, name: str, series: List[Tuple[date, float]], 
                safe_threshold: float, crisis_threshold: float, 
                ref_date: date | None = None, **kwargs) -> Dict[str, Any]:
        """
        Process timeseries with risk scoring.
        
        Args:
            name: Display name
            series: Timeseries data
            safe_threshold: Value at which risk score = 1.0
            crisis_threshold: Value at which risk score = 5.0
            ref_date: Reference date for historical view (None = latest)
        """
        if ref_date is None:
            d, val = latest_value(series)
        else:
            d, val = value_at_date(series, ref_date)
        risk_score = score_linear(val, safe_threshold, crisis_threshold)
        
        return {
            "Indicator": name,
            "Current": fmt_pct(val),
            "Risk": f"{risk_score:.1f}",
            "Score=1 at": fmt_pct(safe_threshold),
            "Score=5 at": fmt_pct(crisis_threshold),
            "12m Δ": fmt_pct_change(change(series, 12, ref_date)),
            "6m Δ":  fmt_pct_change(change(series, 6, ref_date)),
            "3m Δ":  fmt_pct_change(change(series, 3, ref_date)),
            "As of": d.isoformat(),
        }

