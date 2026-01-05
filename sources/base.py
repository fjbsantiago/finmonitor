"""Base plugin class for all source modules."""

from abc import ABC, abstractmethod
from datetime import date
from typing import List, Tuple


class SourcePlugin(ABC):
    """Base class for all source plugins that fetch timeseries data."""
    
    @abstractmethod
    def get_name(self) -> str:
        """Return the human-readable name of this data source."""
        pass
    
    @abstractmethod
    def get_series_id(self) -> str:
        """Return the series identifier (e.g., FRED series ID)."""
        pass
    
    @abstractmethod
    def fetch_timeseries(self, observation_start: str = "1990-01-01") -> List[Tuple[date, float]]:
        """
        Fetch and return timeseries data as a list of (date, value) tuples.
        Should be sorted ascending by date.
        """
        pass
    
    @abstractmethod
    def get_unit(self) -> str:
        """Return the unit of measurement (e.g., '%', 'Index')."""
        pass



