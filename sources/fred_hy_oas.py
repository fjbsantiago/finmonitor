"""FRED High Yield Spread (OAS) source plugin."""

from .fred_base import FredSourcePlugin


class FredHYOAS(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="BAMLH0A0HYM2",
            name="High Yield Spread (OAS)",
            unit="%"
        )



