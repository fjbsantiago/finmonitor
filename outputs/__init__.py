"""Output modules for aggregating timeseries data into table rows."""

from .base import OutputPlugin
from .risk_scored_output import RiskScoredOutput
from .simple_output import SimpleOutput

__all__ = [
    "OutputPlugin",
    "RiskScoredOutput",
    "SimpleOutput",
]



