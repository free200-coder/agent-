# 🤖 我的 AI Agent 学习之旅

这是我学习大模型应用与 Agent 开发的第一站。

## 📚 当前进度
- [x] Python 环境搭建 (uv)
- [x] FastAPI 基础接口开发与 Pytest 测试
- [x] 大模型基础调用
- [x] **Tool Calling (工具调用) 底层手写实现**

## 🛠️ 核心技术栈
- Python 3.13
- uv (包管理)
- LangChain / DeepSeek API


# Day 3: 原生 Agent 循环与 Tool Calling 实战

## 🎯 今日目标
脱离 LangChain 等框架，纯手写底层 `while` 循环，实现具备多工具分发、异常处理、循环上限的原生 Agent（`raw_agent.py`）。

---

## 🧠 核心认知：Agent 是什么？

大模型（LLM）本身是**无状态**的，且**无法直接执行代码**。
Agent 的本质就是一段**“搬运代码”**，核心逻辑如下：
1. **LLM 决策**：把用户问题和工具说明书（`tools_schema`）发给模型。模型决定“我要调用哪个函数、传什么参数”，并返回一个 `tool_calls` 的 JSON。
2. **本地执行**：我们的代码拦截这个 JSON，解析出函数名和参数，在本地执行真正的 Python 函数。
3. **结果回传**：把函数的执行结果封装成特定格式的消息，重新塞回对话历史（`messages`），再次发给模型。
4. **循环**：直到模型不再返回 `tool_calls`，而是直接输出文字回答，循环结束。

---

## 🗂️ 核心数据结构：messages（对象数组）

`messages` 是 Agent 的“记忆载体”，本质上是一个**对象数组（List[Dict]）**，用中括号 `[]` 保序，用大括号 `{}` 描述细节。

```markdown
# Chat Completion Tool Call 示例

以下是一个包含工具调用（Tool Call）的 Chat Completions 响应示例，可用于记录模型请求调用 `get_current_weather` 函数的返回结构。

```json
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1699896916,
  "model": "gpt-5.6-terra",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": null,
        "tool_calls": [
          {
            "id": "call_abc123",
            "type": "function",
            "function": {
              "name": "get_current_weather",
              "arguments": "{\n\"location\": \"Boston, MA\"\n}"
            }
          }
        ]
      },
      "logprobs": null,
      "finish_reason": "tool_calls"
    }
  ],
  "usage": {
    "prompt_tokens": 82,
    "completion_tokens": 17,
    "total_tokens": 99,
    "completion_tokens_details": {
      "reasoning_tokens": 0,
      "accepted_prediction_tokens": 0,
      "rejected_prediction_tokens": 0
    }
  }
}
```
```

### 四种角色（Role）
- **`system`**：定人设、全局规则。
- **`user`**：用户输入。
- **`assistant`**：模型的回复。**注意：如果模型决定调用工具，它的 `content` 通常为空，而 `tool_calls` 有值。**
- **`tool`**：本地工具执行完的结果回传。

### ⚠️ 顺序铁律（写错必报错）
> `assistant(含tool_calls)` → 紧跟 N 条 `tool` 消息 → 再次请求模型
> **N 必须等于 tool_calls 的数量，且 `tool_call_id` 必须一一对应。**

---

## 💻 核心代码解析（raw_agent.py）

### 1. 主循环五步骨架
```python
while turn < max_turns:
    turn += 1
    
    # ① 请求模型（传入历史 + 工具说明书）
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        tools=tools_schema,
    )
    msg = resp.choices[0].message
    
    # ② 原样回存（将 Pydantic 对象转成字典，保留 tool_calls 信息）
    messages.append(msg.model_dump())
    
    # ③ 终止条件（模型不调工具了，直接输出最终答案）
    if not msg.tool_calls:
        print(msg.content)
        break
        
    # ④ 遍历执行工具调用（支持并行调用）
    for tc in msg.tool_calls:
        name = tc.function.name
        # 解析字符串参数，or "{}" 用于防止无参函数返回空字符串报错
        args = json.loads(tc.function.arguments or "{}") 
        
        # ⑤ 查表执行 & 异常自愈
        try:
            # **args 为字典解包，等价于 calculate(num1=128, num2=256)
            result = TOOL_MAP[name](**args) 
        except Exception as e:
            result = f"工具执行失败：{e}" # 把错误当成字符串返回给模型，让它自己处理
            
        # ⑥ 结果回填
        messages.append({
            "role": "tool",
            "tool_call_id": tc.id,
            "name": name,
            "content": result
        })
