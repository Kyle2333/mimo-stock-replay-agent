# MiMo Stock Replay Agent

一个基于 **Xiaomi MiMo OpenAI-compatible API** 的股票日度/周度复盘 Agent。项目目标不是预测股价或自动交易，而是把前一交易日或最近一周的 OHLCV 数据、技术指标、成交量异常和风险反证整理成可追溯的中文 Markdown 研究报告。

> 合规说明：本项目仅用于行情复盘、学习研究和 Agent 能力展示，不构成任何买入、卖出、持有建议，也不承诺收益。

## 为什么适合申请 MiMo Token

- **Agent 场景明确**：从本地/数据源读取行情，计算指标，调用 MiMo 生成结构化复盘报告。
- **有真实 Token 消耗场景**：日度复盘、周度复盘、Prompt A/B 测试、多标的批量报告都需要稳定额度。
- **能展示 MiMo 长上下文与中文报告能力**：后续可以把公告、研报摘要、新闻标题、财报片段加入上下文，让 MiMo 做跨信息源归因。
- **风险边界清晰**：不做自动下单，不生成确定性投资指令，所有结论均带数据来源与免责声明。

## Multi-Agent 工作流

```text
CSV/行情数据
   │
   ▼
DataIngestionAgent       读取并校验 OHLCV 数据
   │
   ▼
QuantIndicatorAgent      计算收益率、均线、RSI、MACD、成交量、回撤
   │
   ▼
RiskGuardAgent           生成波动、量能、均线偏离、RSI 等风险旗标
   │
   ▼
ReportWriterAgent        调用 MiMo 生成中文 Markdown 复盘报告
   │
   ▼
reports/latest_report.md 可提交、可截图、可持续迭代
```

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
cp .env.example .env
```

编辑 `.env`，填入从 MiMo 控制台获得的参数：

```bash
MIMO_API_KEY=your_mimo_api_key_here
MIMO_BASE_URL=https://api.mimo-v2.com/v1
MIMO_MODEL=mimo-v2-pro
```

Token Plan 或控制台页面展示的 Base URL/模型名可能不同，请以控制台为准。

## 运行 Demo

不调用 MiMo API 的演示模式：

```bash
mimo-stock-replay \
  --csv sample_data/ping_an_bank_sample.csv \
  --symbol 000001.SZ \
  --horizon weekly \
  --output reports/demo_weekly_report.md \
  --dry-run
```

调用 MiMo API：

```bash
mimo-stock-replay \
  --csv sample_data/ping_an_bank_sample.csv \
  --symbol 000001.SZ \
  --horizon daily \
  --output reports/mimo_daily_report.md
```

运行测试：

```bash
pytest -q
```

## 输入数据格式

CSV 至少需要以下列：

| column | meaning |
| --- | --- |
| date | 交易日期，例如 2026-04-24 |
| open | 开盘价 |
| high | 最高价 |
| low | 最低价 |
| close | 收盘价 |
| volume | 成交量 |

## 计划中的迭代

1. 接入 AkShare/Tushare/YFinance 等数据适配器，保留本地缓存用于审计。
2. 增加公告/新闻摘要工具，把事件文本与行情指标放入 MiMo 长上下文。
3. 增加 Streamlit 可视化页面和报告截图导出。
4. 增加批量复盘任务：指数、行业 ETF、自选股组合。
5. 记录每次调用的 prompt_tokens/completion_tokens，优化 Token 消耗。

## License

MIT
