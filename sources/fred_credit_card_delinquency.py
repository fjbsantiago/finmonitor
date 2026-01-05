"""FRED Delinquency Rate on Credit Card Loans source plugin."""

from .fred_base import FredSourcePlugin


class FredCreditCardDelinquency(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="DRCCLACBS",
            name="Delinquency Rate on Credit Card Loans, All Commercial Banks",
            unit="%"
        )


