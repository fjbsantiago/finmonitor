"""FRED Consumer Loans: Credit Cards and Other Revolving Plans source plugin."""

from .fred_base import FredSourcePlugin


class FredCreditCardBalances(FredSourcePlugin):
    def __init__(self):
        super().__init__(
            series_id="CCLACBW027SBOG",
            name="Consumer Loans: Credit Cards and Other Revolving Plans, All Commercial Banks",
            unit="Billions of U.S. Dollars"
        )


