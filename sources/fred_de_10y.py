"""FRED Germany 10Y Yield source plugin."""

from .fred_base import FredSourcePlugin


class FredDE10Y(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="IRLTLT01DEM156N",
            name="Germany 10Y Yield (Monthly)",
            unit="%"
        )



