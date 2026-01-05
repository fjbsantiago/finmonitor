"""FRED IG Corporate Spread (OAS) source plugin."""

from .fred_base import FredSourcePlugin


class FredIGOAS(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="BAMLC0A0CM",
            name="IG Corporate Spread (OAS)",
            unit="%"
        )



