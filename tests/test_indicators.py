from pathlib import Path

from mimo_stock_replay_agent.data_loader import load_ohlcv_csv
from mimo_stock_replay_agent.indicators import enrich_indicators, summarize_market
from mimo_stock_replay_agent.risk import build_risk_flags


SAMPLE = Path(__file__).resolve().parents[1] / "sample_data" / "ping_an_bank_sample.csv"


def test_enrich_indicators_contains_expected_columns():
    df = load_ohlcv_csv(SAMPLE)
    enriched = enrich_indicators(df)
    for column in ["return_pct", "sma5", "sma10", "sma20", "rsi14", "macd", "macd_signal"]:
        assert column in enriched.columns
    assert len(enriched) == len(df)


def test_summary_and_risk_flags():
    df = load_ohlcv_csv(SAMPLE)
    summary = summarize_market(df, symbol="000001.SZ", horizon="weekly")
    assert summary.symbol == "000001.SZ"
    assert summary.rows >= 30
    assert summary.last_close > 0
    flags = build_risk_flags(summary)
    assert len(flags) >= 1
