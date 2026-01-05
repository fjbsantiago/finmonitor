"""FRED US CPI source plugin."""

from .fred_base import FredSourcePlugin


class FredCPIUS(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="CPIAUCSL",
            name="US CPI (All Items, SA, monthly index)",
            unit="Index"
        )



