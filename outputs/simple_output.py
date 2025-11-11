"""Output plugin for indicators without risk scoring."""

from typing import Dict, Any, List, Tuple
from datetime import date

from .base import OutputPlugin
from .utils import latest_value, value_at_date, change, fmt_pct, fmt_pct_change


class SimpleOutput(OutputPlugin):
    """Output plugin for indicators without risk scoring."""
    
    def process(self, name: str, series: List[Tuple[date, float]], 
                ref_date: date | None = None, **kwargs) -> Dict[str, Any]:
        """
        Process timeseries without risk scoring.
        
        Args:
            name: Display name
            series: Timeseries data
            ref_date: Reference date for historical view (None = latest)
        """
        if ref_date is None:
            d, val = latest_value(series)
        else:
            d, val = value_at_date(series, ref_date)
        
        return {
            "Indicator": name,
            "Current": fmt_pct(val),
            "Risk": "",
            "Score=1 at": "",
            "Score=5 at": "",
            "12m Δ": fmt_pct_change(change(series, 12, ref_date)),
            "6m Δ":  fmt_pct_change(change(series, 6, ref_date)),
            "3m Δ":  fmt_pct_change(change(series, 3, ref_date)),
            "As of": d.isoformat(),
        }

