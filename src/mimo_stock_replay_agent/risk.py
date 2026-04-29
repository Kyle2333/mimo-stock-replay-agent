from __future__ import annotations

from dataclasses import dataclass

from .indicators import MarketSummary


@dataclass(frozen=True)
class RiskFlag:
    level: str
    title: str
    detail: str


def build_risk_flags(summary: MarketSummary) -> list[RiskFlag]:
    """Create transparent risk flags before the LLM writes the report."""

    flags: list[RiskFlag] = []

    if abs(summary.change_1d_pct) >= 4:
        flags.append(
            RiskFlag(
                "high",
                "单日波动放大",
                f"最近一个交易日涨跌幅为 {summary.change_1d_pct:.2f}%，需要核查公告、板块消息与市场情绪。",
            )
        )

    if summary.volume_ratio >= 1.8:
        flags.append(
            RiskFlag(
                "medium",
                "成交量显著放大",
                f"最新成交量约为近 20 日均量的 {summary.volume_ratio:.2f} 倍，可能存在资金分歧或事件驱动。",
            )
        )

    if summary.rsi14 >= 75:
        flags.append(RiskFlag("medium", "RSI偏热", f"RSI14 为 {summary.rsi14:.1f}，短线过热概率上升。"))
    elif summary.rsi14 <= 25:
        flags.append(RiskFlag("medium", "RSI偏冷", f"RSI14 为 {summary.rsi14:.1f}，短线弱势或超跌特征明显。"))

    if summary.close_vs_sma20_pct <= -5:
        flags.append(
            RiskFlag(
                "medium",
                "弱于20日均线",
                f"收盘价低于 20 日均线 {abs(summary.close_vs_sma20_pct):.2f}%，趋势修复仍需观察。",
            )
        )
    elif summary.close_vs_sma20_pct >= 5:
        flags.append(
            RiskFlag(
                "low",
                "强于20日均线",
                f"收盘价高于 20 日均线 {summary.close_vs_sma20_pct:.2f}%，但需防止追高。",
            )
        )

    if summary.max_drawdown_pct <= -5:
        flags.append(
            RiskFlag(
                "medium",
                "阶段回撤明显",
                f"复盘窗口内最大回撤约 {summary.max_drawdown_pct:.2f}%，仓位管理应更保守。",
            )
        )

    if not flags:
        flags.append(RiskFlag("low", "未触发显著异常", "价格、成交量与常用指标未触发预设异常阈值。"))

    return flags
