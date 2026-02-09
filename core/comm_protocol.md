# 📡 SHADOW-CABINET 通信与记忆协议 (v1.0)

## 1. 消息总线 (The Bus)
- **物理载体**: Redis List (后期可升级为 Stream)。
- **命名空间**: `stove:{project_id}:board`
- **消息约束**: 
    - 必须为合法的 JSON。
    - 必须包含 `thought` 字段，实现思维透明。
    - `type` 分为: `directive` (指令), `report` (汇报), `audit` (审计), `system` (系统广播)。

## 2. 个人空间 (Workspace)
- **物理载体**: Redis Hash。
- **命名空间**: `stove:{project_id}:workspace:{agent_id}`
- **关键槽位**:
    - `current_task`: 当前处理的任务 ID。
    - `internal_logs`: 完整的、未经脱水的 AI 思考全过程。
    - `raw_outputs`: 物理工具（Shell/Python）生成的原始字节。
    - `artifact_path`: 指向本地磁盘的成果路径。

## 3. 藏经阁 (Vault)
- **物理载体**: Redis Set。
- **命名空间**: `stove:{project_id}:vault`
- **用途**: 存放项目级共享文件的元数据（文件名、Hash、创建者）。

## 4. 协作次序 (The Handshake)
1. **广播任务**: 发言者在 `board` 发布 `target: all` 的消息。
2. **认领任务**: 执行者修改个人空间 `status` 为 `Busy`。
3. **交付数据**: 执行者将原始数据存入 Workspace。
4. **触发审计**: 审计者（Skeptic）检测到 Workspace 更新，在 `board` 发表审计意见。
