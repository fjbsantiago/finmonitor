"""Source plugins for fetching financial data from various APIs."""

from .base import SourcePlugin
from .fred_ig_oas import FredIGOAS
from .fred_hy_oas import FredHYOAS
from .fred_it_10y import FredIT10Y
from .fred_de_10y import FredDE10Y
from .fred_ted import FredTED
from .fred_real_1y import FredReal1Y
from .fred_real_10y import FredReal10Y
from .fred_cpi_us import FredCPIUS
from .fred_credit_card_balances import FredCreditCardBalances
from .fred_credit_card_delinquency import FredCreditCardDelinquency

__all__ = [
    "SourcePlugin",
    "FredIGOAS",
    "FredHYOAS",
    "FredIT10Y",
    "FredDE10Y",
    "FredTED",
    "FredReal1Y",
    "FredReal10Y",
    "FredCPIUS",
    "FredCreditCardBalances",
    "FredCreditCardDelinquency",
]


