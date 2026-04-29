from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import load_settings
from .data_loader import load_ohlcv_csv
from .indicators import enrich_indicators, summarize_market
from .llm_client import LLMResult, MiMoReportClient
from .prompt import build_report_prompt
from .risk import build_risk_flags


@dataclass(frozen=True)
class AgentRunResult:
    report_path: Path
    used_llm: bool
    llm_result: LLMResult | None


class DataIngestionAgent:
    """Loads and validates historical OHLCV data."""

    def run(self, csv_path: str | Path):
        return load_ohlcv_csv(csv_path)


class QuantIndicatorAgent:
    """Computes deterministic metrics before any LLM call."""

    def run(self, df, symbol: str, horizon: str):
        enriched = enrich_indicators(df)
        summary = summarize_market(enriched, symbol=symbol, horizon=horizon)
        return enriched, summary


class RiskGuardAgent:
    """Adds rule-based risk labels and keeps the output compliance-oriented."""

    def run(self, summary):
        return build_risk_flags(summary)


class ReportWriterAgent:
    """Writes a Markdown report with MiMo, or a deterministic report in dry-run mode."""

    def run(self, summary, risk_flags, enriched_df, dry_run: bool = False) -> tuple[str, LLMResult | None]:
        if dry_run:
            return self._offline_report(summary, risk_flags), None

        settings = load_settings()
        prompt = build_report_prompt(summary, risk_flags, enriched_df)
        llm = MiMoReportClient(settings)
        result = llm.generate_report(prompt)
        return result.content, result

    @staticmethod
    def _offline_report(summary, risk_flags) -> str:
        direction = "上涨" if summary.change_period_pct >= 0 else "下跌"
        risk_lines = "\n".join([f"- **{flag.title}**（{flag.level}）：{flag.detail}" for flag in risk_flags])
        return f"""# {summary.symbol} {summary.horizon} 复盘报告

## 1. 核心结论
{summary.symbol} 在 {summary.start_date} 至 {summary.end_date} 的复盘窗口内累计{direction} {abs(summary.change_period_pct):.2f}%。最新收盘价为 {summary.last_close:.2f}，单日涨跌幅为 {summary.change_1d_pct:.2f}%。本报告由 dry-run 模式生成，用于展示 Agent 工作流；接入 MiMo API 后会输出更完整的自然语言分析。

## 2. 行情回顾
- 区间最高价：{summary.high_period:.2f}
- 区间最低价：{summary.low_period:.2f}
- 区间最大回撤：{summary.max_drawdown_pct:.2f}%
- 最新成交量/20日均量：{summary.volume_ratio:.2f} 倍

## 3. 技术指标解读
最新收盘价相对 20 日均线偏离 {summary.close_vs_sma20_pct:.2f}%。SMA5/SMA10/SMA20 分别为 {summary.sma5:.2f}/{summary.sma10:.2f}/{summary.sma20:.2f}，RSI14 为 {summary.rsi14:.1f}，MACD 为 {summary.macd:.3f}，信号线为 {summary.macd_signal:.3f}。

## 4. 风险与反证
{risk_lines}

## 5. 下一交易日/下周观察清单
1. 观察收盘价能否继续站稳 20 日均线附近。
2. 观察成交量是否持续高于近 20 日均量，避免单日放量后回落。
3. 对照指数、行业板块和公司公告，确认行情是否由系统性因素驱动。

## 6. 数据与免责声明
数据来自本地 CSV，仅用于历史复盘、学习和研究展示，不构成任何投资建议，也不代表收益承诺。真实投资需结合风险承受能力、公告信息和专业意见独立决策。
""".strip()


class StockReplayAgent:
    """Coordinator for a simple multi-agent stock replay pipeline."""

    def __init__(self):
        self.data_agent = DataIngestionAgent()
        self.indicator_agent = QuantIndicatorAgent()
        self.risk_agent = RiskGuardAgent()
        self.writer_agent = ReportWriterAgent()

    def run(
        self,
        csv_path: str | Path,
        symbol: str,
        horizon: str,
        output_path: str | Path,
        dry_run: bool = False,
    ) -> AgentRunResult:
        df = self.data_agent.run(csv_path)
        enriched, summary = self.indicator_agent.run(df, symbol=symbol, horizon=horizon)
        risk_flags = self.risk_agent.run(summary)
        report, llm_result = self.writer_agent.run(summary, risk_flags, enriched, dry_run=dry_run)

        report_path = Path(output_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report + "\n", encoding="utf-8")
        return AgentRunResult(report_path=report_path, used_llm=not dry_run, llm_result=llm_result)
