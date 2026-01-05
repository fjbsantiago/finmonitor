"""Base plugin class for all output/aggregation modules."""

from abc import ABC, abstractmethod
from datetime import date
from typing import List, Tuple, Dict, Any


class OutputPlugin(ABC):
    """Base class for output plugins that aggregate timeseries into table rows."""
    
    @abstractmethod
    def process(self, name: str, series: List[Tuple[date, float]], **kwargs) -> Dict[str, Any]:
        """
        Process timeseries data and return a dictionary representing a table row.
        
        Args:
            name: Display name for the indicator
            series: List of (date, value) tuples sorted ascending
            **kwargs: Additional parameters specific to the output type
        
        Returns:
            Dictionary with keys matching table column headers
        """
        pass



