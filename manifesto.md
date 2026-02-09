# 🎩 SHADOW-CABINET: 影子内阁元协议 (v1.0)

## 1. 愿景 (The Vision)
Shadow-Cabinet 是一个通用的多智能体协作框架。它允许用户（Sovereign）在数秒内针对任何特定任务（法律、金融、工程）组建一支具备“思考-执行-审计”能力的虚拟专家团队。

## 2. 角色元定义 (Role Metaclasses)
所有内阁成员由以下元属性构成：
- **Identity (身份)**: 唯一标识符（如 `Lawyer_Alpha`）。
- **Class (阶层)**: 
    - `STRATEGIST` (决策层): 负责任务编排。
    - `SPECIALIST` (执行层): 负责物理干活。
    - `AUDITOR` (审计层): 负责纠错和风险控。
- **Capabilities (能力集)**: 该角色获准使用的“神兵”列表（API、脚本、库）。
- **Stove_ID (所属项目)**: 绑定的 Redis 命名空间。

## 3. 协作协议 (The Interaction Protocol)
1. **起灶 (Ignition)**: Sovereign 输入指令 -> 系统开辟 Redis 空间。
2. **集结 (Recruitment)**: Strategist 分析需求，决定调用哪些角色。
3. **闭环工作 (The Loop)**:
    - **Step A**: Specialist 发起 Action。
    - **Step B**: 物理输出存入个人 Workspace。
    - **Step C**: Auditor 读取 Workspace 并发表审计意见。
    - **Step D**: Strategist 根据反馈决定任务完成或被打回重做。

## 4. 观测镜规范 (The Speculum)
- 实时展示 `stove:{id}:board` 消息。
- 支持点击角色查看其 Redis Workspace 详情。
- 统计各角色的 Token 消耗与成功率。
