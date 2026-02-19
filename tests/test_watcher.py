import pandas as pd
import pytest
from watcher.watcher import Watcher


class TestGetPct:
    def test_gain_is_green(self):
        result = Watcher.get_pct(110.0, 100.0)
        assert "[green]" in result
        assert "+10.00%" in result

    def test_loss_is_red(self):
        result = Watcher.get_pct(90.0, 100.0)
        assert "[red]" in result
        assert "-10.00%" in result

    def test_no_change(self):
        result = Watcher.get_pct(100.0, 100.0)
        assert "[green]" in result
        assert "+0.00%" in result

    def test_format_two_decimal_places(self):
        result = Watcher.get_pct(101.0, 300.0)
        assert "%" in result
        pct_str = result.split("]")[1].split("%")[0]
        assert len(pct_str.split(".")[-1]) == 2


class TestGetHistorical:
    def setup_method(self):
        self.df = pd.DataFrame({"close": [float(i) for i in range(1, 101)]})

    def test_returns_value_when_enough_rows(self):
        result = Watcher.get_historical(self.df, 7)
        assert result == self.df["close"].iloc[-7]

    def test_returns_none_when_not_enough_rows(self):
        small_df = pd.DataFrame({"close": [100.0, 200.0]})
        assert Watcher.get_historical(small_df, 7) is None

    def test_exact_boundary(self):
        # df has exactly 7 rows — should return a value
        df = pd.DataFrame({"close": [float(i) for i in range(7)]})
        assert Watcher.get_historical(df, 7) is not None

    def test_one_below_boundary(self):
        df = pd.DataFrame({"close": [float(i) for i in range(6)]})
        assert Watcher.get_historical(df, 7) is None
