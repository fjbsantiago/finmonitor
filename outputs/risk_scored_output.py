"""Output plugin for indicators with risk scoring."""

from typing import Dict, Any, List, Tuple
from datetime import date

from .base import OutputPlugin
from .utils import latest_value, change, score_linear, fmt_pct, fmt_pct_change


class RiskScoredOutput(OutputPlugin):
    """Output plugin for indicators that have risk scores based on thresholds."""
    
    def process(self, name: str, series: List[Tuple[date, float]], 
                safe_threshold: float, crisis_threshold: float, **kwargs) -> Dict[str, Any]:
        """
        Process timeseries with risk scoring.
        
        Args:
            name: Display name
            series: Timeseries data
            safe_threshold: Value at which risk score = 1.0
            crisis_threshold: Value at which risk score = 5.0
        """
        d, val = latest_value(series)
        risk_score = score_linear(val, safe_threshold, crisis_threshold)
        
        return {
            "Indicator": name,
            "Current": fmt_pct(val),
            "Risk": f"{risk_score:.1f}",
            "Score=1 at": fmt_pct(safe_threshold),
            "Score=5 at": fmt_pct(crisis_threshold),
            "12m Δ": fmt_pct_change(change(series, 12)),
            "6m Δ":  fmt_pct_change(change(series, 6)),
            "3m Δ":  fmt_pct_change(change(series, 3)),
            "As of": d.isoformat(),
        }

