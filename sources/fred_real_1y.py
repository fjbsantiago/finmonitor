"""FRED US 1Y Real Yield source plugin."""

from .fred_base import FredSourcePlugin


class FredReal1Y(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="REAINTRATREARAT1YE",
            name="US 1Y Real Yield",
            unit="%"
        )



