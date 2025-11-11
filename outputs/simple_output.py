"""Output plugin for indicators without risk scoring."""

from typing import Dict, Any, List, Tuple
from datetime import date

from .base import OutputPlugin
from .utils import latest_value, change, fmt_pct, fmt_pct_change


class SimpleOutput(OutputPlugin):
    """Output plugin for indicators without risk scoring."""
    
    def process(self, name: str, series: List[Tuple[date, float]], **kwargs) -> Dict[str, Any]:
        """
        Process timeseries without risk scoring.
        
        Args:
            name: Display name
            series: Timeseries data
        """
        d, val = latest_value(series)
        
        return {
            "Indicator": name,
            "Current": fmt_pct(val),
            "Risk": "",
            "Score=1 at": "",
            "Score=5 at": "",
            "12m Δ": fmt_pct_change(change(series, 12)),
            "6m Δ":  fmt_pct_change(change(series, 6)),
            "3m Δ":  fmt_pct_change(change(series, 3)),
            "As of": d.isoformat(),
        }

