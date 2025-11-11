"""Base class for FRED API source plugins."""

import os
import json
from datetime import datetime, date
from typing import List, Tuple
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError

from .base import SourcePlugin


class FredSourcePlugin(SourcePlugin):
    """Base class for FRED API data sources."""
    
    FRED_BASE = "https://api.stlouisfed.org/fred/series/observations"
    
    def __init__(self, series_id: str, name: str, unit: str):
        self._series_id = series_id
        self._name = name
        self._unit = unit
        self._api_key = os.getenv("FRED_API_KEY")
        if not self._api_key:
            raise RuntimeError("FRED_API_KEY not set. Get one free and set env var FRED_API_KEY.")
    
    def get_name(self) -> str:
        return self._name
    
    def get_series_id(self) -> str:
        return self._series_id
    
    def get_unit(self) -> str:
        return self._unit
    
    def fetch_timeseries(self, observation_start: str | None = None) -> List[Tuple[date, float]]:
        """Fetch timeseries data from FRED API.
        
        Args:
            observation_start: Start date in YYYY-MM-DD format. If None, defaults to 5 years ago.
        """
        if observation_start is None:
            from datetime import date, timedelta
            five_years_ago = date.today() - timedelta(days=5*365)
            observation_start = five_years_ago.strftime("%Y-%m-%d")
        params = {
            "series_id": self._series_id,
            "api_key": self._api_key.strip(),
            "file_type": "json",
            "observation_start": observation_start,
        }
        url = f"{self.FRED_BASE}?{urlencode(params)}"
        try:
            req = Request(url, headers={"User-Agent": "python-urllib/3 risk-snapshot"})
            with urlopen(req, timeout=30) as resp:
                data = json.load(resp)
        except HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"FRED HTTP {e.code} for {self._series_id} -> {body.strip()} | URL={url}") from None
        except URLError as e:
            raise RuntimeError(f"Network error calling FRED for {self._series_id}: {e}") from None

        out = []
        for obs in data.get("observations", []):
            val = obs.get("value")
            if val is None or val == ".":
                continue
            try:
                v = float(val)
            except ValueError:
                continue
            out.append((datetime.strptime(obs["date"], "%Y-%m-%d").date(), v))
        out.sort(key=lambda x: x[0])
        if not out:
            raise RuntimeError(f"No numeric observations for {self._series_id} | URL={url}")
        return out

