"""FRED US 10Y Real Yield source plugin."""

from .fred_base import FredSourcePlugin


class FredReal10Y(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="DFII10",
            name="US 10Y Real Yield (TIPS, CMT)",
            unit="%"
        )



