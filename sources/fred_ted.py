"""FRED TED Spread source plugin."""

from .fred_base import FredSourcePlugin


class FredTED(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="TEDRATE",
            name="TED Spread",
            unit="%"
        )



