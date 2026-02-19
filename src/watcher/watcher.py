import time
from datetime import datetime, date
from typing import Optional
import pandas as pd
from stockdex import Ticker
from rich.console import Console
from rich.table import Table
from rich.live import Live
from watcher.schemas import PriceData, PriceRow

console = Console()

class Watcher():
    def __init__(self, tickers: list[str]) -> None:
        """
        Initialize the Returns class with a list of stock symbols.
        """
        self.tickers: list[str] = tickers
        self.ticker_today_data: dict[str, pd.DataFrame] = {}
        self.ticker_history_data: dict[str, pd.DataFrame] = {}
        self.last_history_update: Optional[date] = None

    @staticmethod
    def get_pct(now_price: float, past_price: float) -> str:
        pct = ((now_price - past_price) / past_price) * 100
        color = "green" if pct >= 0 else "red"
        return f"[{color}]{pct:+.2f}%[/]"

    @staticmethod
    def get_historical(df: pd.DataFrame, days: int) -> Optional[float]:
        return df['close'].iloc[-days] if len(df) >= days else None

    @staticmethod
    def validate_price_data(symbol: str, df: pd.DataFrame) -> PriceData:
        """
        Validate a price DataFrame against the PriceData schema.
        Raises ValidationError if the data does not conform.
        """
        rows = [
            PriceRow(
                timestamp=row.Index,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                volume=None if pd.isna(row.volume) else int(row.volume),
            )
            for row in df.itertuples()
        ]
        return PriceData(symbol=symbol, rows=rows)

    def update_history(self) -> None:
        """
        Fetch 1-year historical data once per day or upon initialization.
        """
        current_date = date.today()
        if self.last_history_update != current_date:
            for symbol in self.tickers:
                ticker_obj = Ticker(ticker=symbol)
                df = ticker_obj.yahoo_api_price(range='1y', dataGranularity='1d')
                self.validate_price_data(symbol, df)
                self.ticker_history_data[symbol] = df
            self.last_history_update = current_date

    def update_today(self) -> None:
        """
        Fetch intraday 1-minute data for the current day.
        """
        for symbol in self.tickers:
            ticker_obj = Ticker(ticker=symbol)
            df = ticker_obj.yahoo_api_price(range='1d', dataGranularity='1m')
            self.validate_price_data(symbol, df)
            self.ticker_today_data[symbol] = df

    def generate_table(self) -> Table:
        """
        Generate a Rich Table object comparing current prices to historical benchmarks.
        """
        table = Table(
            title=f"Market Monitor [dim]{datetime.now().strftime('%H:%M:%S')}[/dim]",
            show_header=True,
            header_style="bold white",
            border_style="blue",
            box=None
        )

        table.add_column("Ticker", style="cyan")
        table.add_column("Price", justify="right")
        table.add_column("Today", justify="right")
        table.add_column("7D", justify="right")
        table.add_column("30D", justify="right")
        table.add_column("90D", justify="right")
        table.add_column("1Y", justify="right")

        for symbol in self.tickers:
            t_df = self.ticker_today_data.get(symbol)
            h_df = self.ticker_history_data.get(symbol)

            if t_df is None or h_df is None or t_df.empty or h_df.empty:
                continue

            now_price = t_df['close'].iloc[-1]
            day_open = t_df['open'].iloc[0]
            year_ago = h_df['close'].iloc[0]

            p7d, p30d, p90d = (
                self.get_historical(h_df, 7),
                self.get_historical(h_df, 30),
                self.get_historical(h_df, 90),
            )

            table.add_row(
                symbol,
                f"${now_price:,.2f}",
                self.get_pct(now_price, day_open),
                self.get_pct(now_price, p7d) if p7d else "-",
                self.get_pct(now_price, p30d) if p30d else "-",
                self.get_pct(now_price, p90d) if p90d else "-",
                self.get_pct(now_price, year_ago)
            )

        return table

if __name__ == '__main__':
    tracker = Watcher(tickers=['AMZN', 'AAPL', 'GOOGL', 'NVDA'])
    
    with console.status("[bold yellow]Initializing..."):
        tracker.update_history()

    with Live(tracker.generate_table(), console=console, refresh_per_second=60) as live:
        while True:
            tracker.update_today()
            tracker.update_history()
            live.update(tracker.generate_table())
            time.sleep(60)
