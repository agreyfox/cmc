# 🎩 SHADOW-CABINET | 影子内阁程序白皮书 (v3.0 - Final)

> "智力先行，物理落地，全透明协作。"

## 1. 系统架构说明 (Architecture)
系统采用 **“管控分离 (Control/Data Decoupling)”** 的双层拓扑架构：
- **控制平面 (CMC)**：负责物理资源的调度。包含 `monitor_server`（提供 UI 与孵化接口）和 `cmc.py`（一键控制器）。它拥有 OS 级别的权限，负责物理进程的创建与销毁。
- **数据平面 (STOVE)**：基于 Redis 的项目级命名空间。每个项目拥有独立的“炉灶”，存储消息总线 (Board)、密室 (Whisper)、全息档案 (Workspace) 和藏经阁 (Vault)。
- **认知层 (ADC)**：基于 Google Vertex AI 的 1000 RPM 高频算力。

## 2. 运行环境要求 (Environment)
- **OS**: macOS/Linux。
- **Runtime**: Python 3.12+ via `uv`。
- **Infrastructure**: Redis (`localhost:6379`, db=0), Proxy (`127.0.0.1:51809`).
- **Credentials**: Google ADC (`gcloud auth application-default login`).

## 3. 安装与部署 (Installation)
1. **初始化**: `uv venv`
2. **依赖安装**:
   ```bash
   uv pip install google-genai google-auth redis flask requests pytz
   uv run playwright install chromium
   ```

## 4. 架构师职责与状态机 (Architect Spec)
- **职责**: 愿景解析 -> 团队锻造 -> 灵魂灌顶 -> 全息监考。
- **状态流**: `IDLE` -> `PLANNING` -> `SUMMONING` -> `SUPERVISING` -> `REVIEWING` -> `DONE`。

## 5. 角色定义 (Role Definitions)
- **Base Roles**: `Striker` (执行), `Auditor` (审计), `Skeptic` (记录), `Architect` (决策).
- **Persona**: 项目内动态昵称 (e.g., "VisionWeaver").
- **Soul**: 包含 Context, Objective, Roster 的 Prompt 包。

## 6. 业务流程 (Business Process)
1. **起灶**: `cmc.py start` -> 初始化 Project ID。
2. **传音**: 发送 Whisper 密令。
3. **蓝图**: 架构师生成全案计划，填入 Dossier。
4. **点将**: 架构师调用 `spawn API`。
5. **显影**: Agent 领命，自动拆解 Plan Ledger，实时更新状态。
6. **交付**: Agent 存入 Vault，架构师验收。

## 7. 神兵库图谱 (The Armory Registry)
*Agent 可调用的标准物理工具列表。*

| 工具名称 | 调用路径 | 功能描述 | 典型指令 |
| :--- | :--- | :--- | :--- |
| **Web Scout Pro** | `turing_cortex/web_scout_pro.py` | 抗反爬网页抓取，支持截图与Markdown提取 | `uv run python3 turing_cortex/web_scout_pro.py <URL>` |
| **ROSI Inspector** | `turing_cortex/rosi_inspector.py` | 获取系统账户、持仓与核心指标 | `uv run python3 turing_cortex/rosi_inspector.py` |
| **SC Cipher** | `shadow_cabinet/armory/sc_cipher.py` | 敏感数据加解密 | `python3 shadow_cabinet/armory/sc_cipher.py encrypt "<text>"` |

## 8. 数据契约 (Data Schema Protocols)
*Redis 中存储的标准 JSON 结构。*

### 8.1 计划账本 (`plan_ledger`)
```json
[
  {"id": 1, "task": "抓取配色方案", "status": "done"},
  {"id": 2, "task": "编写 CSS", "status": "todo"}
]
```

### 8.2 交付物索引 (`artifacts`)
```json
[
  {
    "name": "home_ui_draft.md",
    "path": "stove:SNEAKER_PRO:vault:VisionWeaver:artifact:ui_v1",
    "tag": "UI_DESIGN",
    "ts": 1770478888
  }
]
```

## 9. 枢密院接口 (Speculum API)
*Monitor Server (Port 50002) 提供的 HTTP 接口。*

- `GET /api/<pid>/metadata`: 获取项目名、口号、总里程碑。
- `GET /api/<pid>/board`: 获取主议事厅消息流。
- `GET /api/<pid>/workspace/<agent>`: 获取指定角色的全息档案 (Objective, Plan, Current Task)。
- `POST /api/spawn`: **[核心]** 物理孵化新 Agent (Payload: `{"role": "...", "soul": "..."}`).

## 10. 目录拓扑 (Directory Map)
```text
shadow_cabinet/
├── cmc.py                  # [控制] 命令行总管
├── core/
│   ├── bus.py              # [数据] Redis 总线驱动
│   ├── definitions.py      # [规则] 基础职能定义
│   └── vault.py            # [存储] 藏经阁管理
├── ministers/
│   ├── architect.py        # [大脑] 首席架构师 Agent
│   └── agent_entry.py      # [肉身] 通用 Agent 容器
├── speculum/
│   ├── monitor_server.py   # [视觉] Web 服务器 & 孵化器
│   └── templates/index.html # [界面] v5.1 全息大屏
└── armory/                 # [武器] 工具库
```
