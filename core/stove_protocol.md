# 🏯 Project STOVE: 炼丹炉团队协作协议 (v1.0)

> "工欲善其事，必先利其器。" —— 炼丹炉是为 ROSI 异步协作设计的“神经中枢”。

## 1. 设计哲学 (Philosophy)
- **极简主义**: 只有两个核心动作：`Post` (发言) 和 `Peek` (看版)。LLM 可以在 3 秒内理解用法。
- **极端透明**: 所有的沟通、思绪、文件路径都在 Redis 中公开，外界（指挥官）拥有上帝视角。
- **角色解耦**: 角色不绑定模型。唐僧可以是 Gemini Pro，也可以是你。
- **异步动力**: 孙悟空在打怪时，唐僧可以继续在版上写下一阶段的计划。

## 2. 核心规约 (The Protocol)

### Redis 命名空间
每个项目一个独立炉灶：`stove:{project_id}`
- `stove:{id}:board`: (List) 存放所有 JSON 格式的消息流。
- `stove:{id}:presence`: (Hash) 存放当前在线角色、心跳、当前任务。
- `stove:{id}:vault`: (Set) 存放项目产生的文件路径摘要。

### 消息结构 (Message Schema)
```json
{
  "id": "msg_1706850000",
  "sender": "Wukong",
  "target": "all",
  "content": "代码已生成，存放在 forge_weapon_0.py",
  "thought": "我担心 WSJ 的反爬策略又变了...",
  "type": "text/code/alert",
  "ts": 1706850000
}
```

## 3. 极简 API (For Agents)
为了不让 LLM 分心，我们只给他们提供三个简单的 Shell 指令：
1. `python stove_board.py post --sender "Wukong" --content "..." --thought "..."`
2. `python stove_board.py peek --lines 10`
3. `python stove_board.py join --role "Seng"`

## 4. 协作逻辑: "西天取经" 模式
1. **唐僧**：Post 指令到 Board。
2. **众徒弟**：Peek Board，认领属于自己的任务（Target == MyRole）。
3. **八戒**：Peek Board，对 Wukong 发出的 Code 类型消息进行 Audit Post。
4. **沙僧**：将执行结果的文件路径 Post 到 Vault。
