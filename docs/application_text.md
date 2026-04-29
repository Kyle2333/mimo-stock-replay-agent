# MiMo Token 申请材料草稿

## Q4 项目成果描述

我构建了一个名为 MiMo Stock Replay Agent 的股票行情复盘智能体，目标是用 MiMo 将前一交易日或最近一周的股票 OHLCV 数据、技术指标和风险信号自动整理成可追溯的中文研究报告。项目不是自动交易系统，也不提供买卖建议，而是面向个人投资研究、投研学习和量化复盘的辅助工具。

核心流程分为四个 Agent：DataIngestionAgent 负责读取并校验本地 CSV 或后续接入的数据源；QuantIndicatorAgent 计算涨跌幅、均线、RSI、MACD、成交量倍数、最大回撤等指标；RiskGuardAgent 根据波动、量能、均线偏离和超买超卖阈值生成风险旗标；ReportWriterAgent 调用 MiMo OpenAI-compatible API，把结构化指标、最近行情片段和风险反证生成 Markdown 复盘报告。输出包含核心结论、行情回顾、技术指标解读、风险与反证、下一交易日/下周观察清单、数据与免责声明。

MiMo 在该项目中的价值主要体现在三点：第一，中文金融复盘表达更自然，能把指标转化为清晰的研究语言；第二，长上下文能力适合后续加入公告、新闻标题、财报片段和多标的历史数据，完成跨信息源归因；第三，Agent/Coding 适配能力便于我持续迭代数据适配器、批量复盘、报告模板和 Token 统计模块。目前项目已完成 MVP 代码、样例数据、dry-run 报告生成、pytest 测试和 GitHub Actions 工作流。

预计 Token 使用量：MVP 阶段每天复盘 20 个自选标的，每个标的约 4k-8k 输入 tokens、1k-2k 输出 tokens；每周增加组合级复盘和 Prompt A/B 测试，30 天预计消耗 30M-80M tokens。申请免费 Token 主要用于验证多标的批量复盘、报告质量评估和长上下文公告/新闻归因能力。若通过，我会在 GitHub 持续提交调用记录、示例报告和迭代计划，形成可复用的 MiMo 金融复盘 Agent 示例。

## Q5 使用证明与影响力证明

建议提交：

1. GitHub 项目链接：
   https://github.com/<your-github-name>/mimo-stock-replay-agent

2. 上传截图或录屏：
   - GitHub README 首页截图，展示项目名称、Multi-Agent 工作流、快速开始命令。
   - 终端运行截图：`mimo-stock-replay --csv sample_data/ping_an_bank_sample.csv --symbol 000001.SZ --horizon weekly --output reports/demo_weekly_report.md --dry-run`。
   - `reports/demo_weekly_report.md` 预览截图，展示复盘报告结构。
   - 如果已接入 MiMo API，再上传一次真实调用后的报告截图，并保留 token usage 输出。

3. 在线演示地址（可选）：
   后续可部署到 Streamlit/Hugging Face Spaces/Vercel，仅展示样例数据和研究报告，不展示 API Key。
