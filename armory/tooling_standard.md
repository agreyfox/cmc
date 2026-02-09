# 🗡️ SHADOW-CABINET 神兵库接入标准

## 1. 宏定义 (Macros)
工具必须能通过一行 Shell 命令执行。
格式: `uv run python3 armory/{tool_name}.py [args...]`

## 2. 输出标准
- 工具必须在 `stdout` 中打印出最终结果。
- 如果发生错误，必须在 `stderr` 中打印具体的 `❌ ErrorCode`。
- 严禁交互式输入（必须 non-interactive）。

## 3. 核心神兵配置
- `web_scout_pro`: 针对金融、法律、政经网站的深度脱水抓取。
- `data_miner`: 基于 DuckDB 的结构化数据查询。
- `code_runner`: 安全的 Python 代码沙箱。

## 4. 当前可用实现
- `armory/web_scout_pro.py`
- `armory/data_miner.py`
- `armory/code_runner.py`
