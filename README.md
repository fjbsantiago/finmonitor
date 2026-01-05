# Financial Risk Monitor

A plugin-based system for monitoring financial risk indicators from FRED (Federal Reserve Economic Data).

## Features

- **Plugin Architecture**: Modular source and output plugins for easy extensibility
- **CLI Interface**: Terminal-based table view of financial indicators
- **Web Interface**: Modern web dashboard with real-time data visualization

## Installation

1. Install the project (and dependencies) using `pip`:
```bash
pip install .
```

   For editable development installs:
```bash
pip install -e .
```

2. Set your FRED API key:
```bash
export FRED_API_KEY="your_api_key_here"
```

Get a free API key from: https://fred.stlouisfed.org/docs/api/api_key.html

## Usage

### CLI Mode

Run the terminal interface:
```bash
python cli.py
```

### Web Interface

Start the FastAPI server:
```bash
python server.py
```

Or using uvicorn directly:
```bash
uvicorn server:app --reload
```

Then open your browser to:
```
http://localhost:8000
```

The web interface will automatically refresh data every 5 minutes, or you can click the refresh button.

## Architecture

### Source Plugins (`sources/`)
Each financial indicator has its own source module that implements the `SourcePlugin` interface:
- `fred_ig_oas.py` - IG Corporate Spread
- `fred_hy_oas.py` - High Yield Spread
- `fred_it_10y.py` - Italy 10Y Yield
- `fred_de_10y.py` - Germany 10Y Yield
- `fred_ted.py` - TED Spread
- `fred_real_1y.py` - US 1Y Real Yield
- `fred_real_10y.py` - US 10Y Real Yield
- `fred_cpi_us.py` - US CPI

### Output Plugins (`outputs/`)
Process timeseries data into table rows:
- `RiskScoredOutput` - For indicators with risk scoring (1-5 scale)
- `SimpleOutput` - For indicators without risk scoring

## API Endpoints

- `GET /` - Main web interface
- `GET /api/table` - JSON API for table data (latest view or specific date via `date_str`)
- `GET /api/monthly-snapshots` - JSON API with precomputed monthly snapshots for the last 5 years
- `GET /api/health` - Health check endpoint

