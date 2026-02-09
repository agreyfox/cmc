# 👁️ SHADOW-CABINET 观测镜 (Speculum) 规范

## 1. 核心目标
提供一个极端透明的、实时刷新的 Web 界面，让指挥官（Sovereign）无需查阅日志即可掌握内阁动态。

## 2. 界面功能模块
- **The War Room (主议事厅)**: 
    - 垂直的时间轴布局。
    - 不同角色的发言使用不同侧色。
    - 点击消息可展开 `thought` (思绪) 折叠块。
- **Agent Roster (点将台)**:
    - 侧边栏显示所有 Agent 的在线状态和当前 CPU/Token 负载。
- **Deep Dive (透视模式)**:
    - 点击 Agent 名字，进入其 Workspace 的实时视图，显示最近的 `raw_outputs`。

## 3. 技术栈
- **后端**: Flask (uv 环境)。
- **前端**: 原生 JS + Tailwind CSS (用于高密度信息展示)。
- **实时性**: 长轮询 (Long Polling) 或 Server-Sent Events (SSE)。
