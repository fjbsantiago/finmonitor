"""FRED Italy 10Y Yield source plugin."""

from .fred_base import FredSourcePlugin


class FredIT10Y(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="IRLTLT01ITM156N",
            name="Italy 10Y Yield (Monthly)",
            unit="%"
        )



