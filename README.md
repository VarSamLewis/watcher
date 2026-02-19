# watcher

A CLI tool for monitoring stock prices in real time. Displays current price and percentage change over multiple timeframes (today, 7d, 30d, 90d, 1y) in a live-updating terminal table, refreshed every 60 seconds.

Data is sourced from Yahoo Finance via [stockdex](https://github.com/javadnoorb/stockdex).

## Requirements

- Python >= 3.12

## Installation

### Using uv

```bash
uv sync
```

Or install directly:

```bash
uv pip install .
```

### Using Poetry

```bash
poetry install
```

## Usage

Pass one or more Yahoo Finance ticker symbols as arguments:

```bash
watcher AAPL MSFT GOOGL
```

The display updates every 60 seconds. Press `Ctrl+C` to exit.

## Dependencies

- `stockdex` - Yahoo Finance data fetching
- `pandas` - Data handling
- `rich` - Terminal table rendering
