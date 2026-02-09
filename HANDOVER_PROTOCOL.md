# 🎩 SHADOW-CABINET: 继任者移交备忘录 (v1.0)

> "致后任：你接手的是一套具备‘自主锻造’能力的智能体组织架构。请务必维持其‘极端透明’的协作原则。"

## 1. 核心架构 (The Architecture)
系统采用 **“管控分离”** 架构：
- **Speculum (Server)**: 负责 50002 端口的 UI 渲染及 Agent 进程的物理孵化。
- **Architect (Brain)**: 负责战略拆解，通过 API 调用 Server 招募部下。
- **Agent Entry (Specialist)**: 统一的进程入口，根据 `--role` 切换性格与模型策略。
- **STOVE Bus (Storage)**: 基于 Redis，实现了 `board` (公共交流) 与 `workspace` (私密底稿) 的隔离。

## 2. 关键能力 (Top Capabilities)
- **ADC 原生驱动**: 彻底抛弃 API Key，通过 `google-genai` SDK 继承系统凭证，直通 1000 RPM 算力。
- **二段式炼丹**: Agent 遵循‘先物理抓取，再脱水分析’的次序，杜绝逻辑幻觉。
- **紧箍咒审计**: 调度器会自动检查物理输出，若代码报错则强行拦截 AI 的脑补报告。

## 3. 操作秘籍 (Command Shortcuts)
- **启动**: `python3 shadow_cabinet/cmc.py start`
- **下令**: `python3 shadow_cabinet/cmc.py whisper "指令内容"`
- **巡视**: `python3 shadow_cabinet/cmc.py status`
- **归位**: `python3 shadow_cabinet/cmc.py stop`

## 4. 待办事项 (The Road Ahead)
- [ ] **神兵库 (Armory)**: 完善 `web_scout_pro.py`，加入更强的 Cookie 模拟以突破顶级反爬。
- [ ] **八戒 (Auditor)**: 激活八戒的‘反调’逻辑，强制他在悟空交工后进行代码审计。
- [ ] **项目台账**: 在 Redis 中建立 Persistent Ledger，记录项目的阶段性成果。

## 5. 调试贴士
- 若大屏文字模糊：请检查 `index.html` 的样式定义，当前已采用 18px 强对比度版本。
- 若进程不听使唤：查看 `logs/` 目录下的 `.log` 文件，重点检查 `PYTHONUNBUFFERED` 状态。
