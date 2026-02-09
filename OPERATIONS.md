# 🎩 SHADOW-CABINET 操作秘籍 (v1.0)

> "智力先行，物理落地，全透明协作。"

## 1. 角色体系 (The Roster)
- **🧘 架构师 (Architect)**: 使用 Gemini 2.5 Flash，负责全案推演与任务编排。
- **🐒 突击手 (Striker)**: 负责物理 Shell 执行、Playwright 网页抓取、现场代码编写。
- **🐷 审计员 (Auditor)**: 负责逻辑纠错与风险评估。
- **👁️ 观测镜 (Speculum)**: 50002 端口实时大屏，全系统透明化的上帝视角。

## 2. 运行环境 (The Physics)
- **Runtime**: `uv` 虚拟环境。
- **算力**: 原生 ADC (Application Default Credentials)，支持付费级 1000 RPM。
- **通信**: Project STOVE (基于 Redis 的持久化总线)。
- **代理**: 强制使用 `127.0.0.1:51809` 通向全球，`NO_PROXY` 保障本地 API 访问。

## 3. 战略工作流 (Workflow)
1. **起灶**: 启动 `monitor_server.py` (50002端口)。
2. **定禅**: 启动 `architect.py` 坐镇中枢。
3. **垂帘**: 佛祖发送 `whisper` 类型消息到 Redis 队列。
4. **推演**: 架构师展示 5 步思维链（脱水、风险、规划、点将、验收）。
5. **分身**: 服务器物理孵化 Agent 进程。
6. **炼丹**: Agent 现场写码 -> 执行 -> 数据脱水 -> 结果回传。
7. **收纳**: 原始数据锁入个人空间（Workspace），结论上报看板。

## 4. 维护与清理
- **日志查询**: 查看 `logs/` 目录下的 `speculum.log`, `architect.log`, `agent_*.log`。
- **空间审计**: 使用 `redis-cli hgetall stove:ROSI_MAIN:workspace:{Role}` 查阅底稿。
- **全员归位**: 运行 `pkill -9 -f` 相关脚本名以释放资源。

## 5. 今日记录 (2026-02-09)
- 修复交付落盘：角色交付解析 `FILE:` 段落并写入 `deliverables/<角色名>/`，同时登记 artifacts。
- 补齐武器库：新增 `armory/web_scout_pro.py`、`armory/data_miner.py`、`armory/code_runner.py`。
- 武器可用性测试：
	- `web_scout_pro` 抓取验证通过。
	- `data_miner` 安装 `duckdb` 后查询验证通过。
	- `code_runner` 增加 `sum` 白名单后通过。
- 架构师验收升级：新增审美/留存/技术选型/一键运行要求，前后端验收更严格。
- 前端美术增强：新增本地 SVG 资产并替换占位图，更新列表/详情页样式。
- 运行验证：前端静态服务预览，后端 Flask API 运行验证（/api/health、/api/products）。
