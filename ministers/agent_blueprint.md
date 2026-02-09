# 🤖 SHADOW-CABINET 智能体元模具规范

## 1. 智能体组成 (Anatomy of an Agent)
每个内阁成员由以下四要素构成：
- **The Brain (大脑)**: ADC 模式下的 Gemini 2.5 Flash 或 1.5 Pro。
- **The Persona (人设)**: 定义其性格、偏见和语言风格。
- **The Armory (武器库)**: 授权其调用的特定脚本和 API。
- **The Sensor (感官)**: 监听 Redis 消息队列的能力。

## 2. 状态机 (The State Machine)
- `IDLE`: 监听 `board`。
- `THINKING`: 接收到 Target 匹配的消息，调用 SDK 构思。
- `ACTING`: 执行物理 Shell 或 Python 脚本。
- `COMMITTING`: 将原始结果写入 Workspace。
- `SUMMARIZING`: 生成脱水结论并发布到 `board`。

## 3. ADC 执行标准
- 统一使用 `google-genai` SDK。
- 强制设置 `vertexai=True` 以对接付费算力。
- 环境隔离：每个 Agent 进程必须在 `uv` 环境下启动。
