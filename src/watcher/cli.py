import argparse
import sys
import time
from rich.live import Live
from rich.console import Console
from watcher.watcher import Watcher 

def run_tool() -> None:
    parser = argparse.ArgumentParser(description="CLI Market Watcher")
    parser.add_argument("tickers", nargs="+", help="Enter one or more Yahoo Finance Tickers")
    args = parser.parse_args()

    try:
        prices = Watcher(tickers=args.tickers)
        prices.update_history() 
        prices.update_today()
        
        console = Console()
        with Live(prices.generate_table(), console=console, refresh_per_second=1) as live:
            while True:
                prices.update_today()
                prices.update_history()
                live.update(prices.generate_table())
                time.sleep(60)
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_tool()
