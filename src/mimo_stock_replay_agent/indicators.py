from __future__ import annotations

from dataclasses import dataclass, asdict

import pandas as pd


@dataclass(frozen=True)
class MarketSummary:
    symbol: str
    horizon: str
    start_date: str
    end_date: str
    rows: int
    last_close: float
    previous_close: float
    change_1d_pct: float
    change_period_pct: float
    high_period: float
    low_period: float
    max_drawdown_pct: float
    volatility_pct: float
    avg_volume: float
    latest_volume: float
    volume_ratio: float
    sma5: float
    sma10: float
    sma20: float
    rsi14: float
    macd: float
    macd_signal: float
    close_vs_sma20_pct: float

    def to_dict(self) -> dict[str, float | str | int]:
        return asdict(self)


def _rsi(close: pd.Series, window: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=window, min_periods=window).mean()
    avg_loss = loss.rolling(window=window, min_periods=window).mean()
    rs = avg_gain / avg_loss.replace(0, pd.NA)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)


def enrich_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add deterministic technical indicators used by the report agent."""

    out = df.copy()
    out["return_pct"] = out["close"].pct_change() * 100
    out["sma5"] = out["close"].rolling(window=5, min_periods=1).mean()
    out["sma10"] = out["close"].rolling(window=10, min_periods=1).mean()
    out["sma20"] = out["close"].rolling(window=20, min_periods=1).mean()
    out["rsi14"] = _rsi(out["close"], window=14)
    ema12 = out["close"].ewm(span=12, adjust=False).mean()
    ema26 = out["close"].ewm(span=26, adjust=False).mean()
    out["macd"] = ema12 - ema26
    out["macd_signal"] = out["macd"].ewm(span=9, adjust=False).mean()
    return out


def max_drawdown_pct(close: pd.Series) -> float:
    running_max = close.cummax()
    drawdown = close / running_max - 1
    return float(drawdown.min() * 100)


def summarize_market(df: pd.DataFrame, symbol: str, horizon: str = "daily") -> MarketSummary:
    """Create a compact metric package for the LLM report writer."""

    enriched = enrich_indicators(df)
    window = 5 if horizon == "weekly" else 1
    period = enriched.tail(max(window + 1, 2)).copy()
    latest = enriched.iloc[-1]
    previous = enriched.iloc[-2]
    base = period.iloc[0]

    returns = enriched["return_pct"].dropna().tail(20)
    volatility_pct = float(returns.std() if len(returns) > 1 else 0.0)
    avg_volume = float(enriched["volume"].tail(20).mean())
    latest_volume = float(latest["volume"])
    volume_ratio = latest_volume / avg_volume if avg_volume else 0.0

    summary = MarketSummary(
        symbol=symbol,
        horizon=horizon,
        start_date=str(period.iloc[0]["date"].date()),
        end_date=str(latest["date"].date()),
        rows=int(len(enriched)),
        last_close=round(float(latest["close"]), 4),
        previous_close=round(float(previous["close"]), 4),
        change_1d_pct=round(float((latest["close"] / previous["close"] - 1) * 100), 3),
        change_period_pct=round(float((latest["close"] / base["close"] - 1) * 100), 3),
        high_period=round(float(period["high"].max()), 4),
        low_period=round(float(period["low"].min()), 4),
        max_drawdown_pct=round(max_drawdown_pct(period["close"]), 3),
        volatility_pct=round(volatility_pct, 3),
        avg_volume=round(avg_volume, 2),
        latest_volume=round(latest_volume, 2),
        volume_ratio=round(volume_ratio, 3),
        sma5=round(float(latest["sma5"]), 4),
        sma10=round(float(latest["sma10"]), 4),
        sma20=round(float(latest["sma20"]), 4),
        rsi14=round(float(latest["rsi14"]), 3),
        macd=round(float(latest["macd"]), 4),
        macd_signal=round(float(latest["macd_signal"]), 4),
        close_vs_sma20_pct=round(float((latest["close"] / latest["sma20"] - 1) * 100), 3),
    )
    return summary
