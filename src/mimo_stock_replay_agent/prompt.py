from __future__ import annotations

import json
from dataclasses import asdict

import pandas as pd

from .indicators import MarketSummary
from .risk import RiskFlag


SYSTEM_PROMPT = """
你是一个严谨的股票市场复盘 Agent，任务是把结构化行情指标整理为研究复盘报告。
要求：
1. 只做历史行情复盘、风险提醒和观察清单，不给出买入、卖出、持有等投资指令。
2. 不承诺收益，不预测确定性涨跌，不使用“稳赚”“必涨”等表述。
3. 结论必须可追溯到输入数据；数据不足时明确说明。
4. 输出中文 Markdown，语言专业但适合个人投资研究者阅读。
""".strip()


def recent_rows_payload(df: pd.DataFrame, rows: int = 8) -> list[dict[str, object]]:
    keep = ["date", "open", "high", "low", "close", "volume", "return_pct", "sma5", "sma10", "sma20", "rsi14"]
    sample = df.tail(rows)[keep].copy()
    sample["date"] = sample["date"].dt.strftime("%Y-%m-%d")
    return json.loads(sample.round(4).to_json(orient="records", force_ascii=False))


def build_report_prompt(
    summary: MarketSummary,
    risk_flags: list[RiskFlag],
    enriched_df: pd.DataFrame,
) -> str:
    payload = {
        "task": "生成股票日度/周度复盘报告",
        "summary": summary.to_dict(),
        "risk_flags": [asdict(flag) for flag in risk_flags],
        "recent_rows": recent_rows_payload(enriched_df),
        "report_format": [
            "# {symbol} {horizon} 复盘报告",
            "## 1. 核心结论",
            "## 2. 行情回顾",
            "## 3. 技术指标解读",
            "## 4. 风险与反证",
            "## 5. 下一交易日/下周观察清单",
            "## 6. 数据与免责声明",
        ],
    }
    return "请基于下面 JSON 数据生成复盘报告：\n" + json.dumps(payload, ensure_ascii=False, indent=2)
