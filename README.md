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

太棒了！把每天的学习成果沉淀成 Markdown 文档，是打造个人技术品牌最有效的方式。

我已经为你整理了一份**结构清晰、专业感拉满**的 `README.md` 模板。你只需要在 GitHub 仓库里新建一个 `Day04-ReAct-Multi-Tools.md`（或者直接覆盖主 README），把下面的内容全部复制进去即可。

---

```markdown
# 🤖 Day 04: 原生 Agent 进阶 —— ReAct 模式与多工具协作

> **学习核心**：脱离 LangChain 框架，纯手写原生 Python 代码，实现 Agent 的任务规划（Planning）与多工具协同调用。

## 🎯 1. 核心概念解析

### 什么是 ReAct 模式？
**ReAct = Reasoning（推理） + Acting（行动）**。
传统的 AI 是一问一答，而 ReAct 模式让大模型像一个真正的打工人，进入 **“思考 -> 行动 -> 观察结果 -> 继续思考”** 的闭环。它会先输出思考过程（Thought），再决定调用哪个外部工具（Action），拿到结果后再决定下一步。

### 任务拆解 (Task Decomposition)
当面对复杂指令（如：“查笔记并计算剩余学习时间”）时，Agent 能够：
1. **并行拆解**：同时调用多个不相关的工具（如：查时间 + 搜笔记）。
2. **串行拆解**：将上一个工具的输出，作为下一个工具的输入（如：查到当前时间后，再调用计算器算时间差）。

---

## 🛠️ 2. 纯原生 Python 架构实现

本次实战彻底抛弃了框架封装，手写了 Agent 的四大核心模块：

1. **Python 原生函数**：定义了 `calculate`、`get_weather`、`get_current_time`、`search_notes` 四个工具。
2. **手写 JSON Schema**：为每个工具编写 `tools_schema`，清晰定义了 `name`、`description` 以及 `parameters`（类型与必填项）。
3. **字典映射分发 (Tool Dispatch)**：使用 `tools_map = {"name": func}`，利用哈希表实现 \(O(1)\) 极速查找与执行。
4. **死循环与异常兜底**：通过 `while turn < max_turns` 控制循环次数，并使用 `try...except` 捕获工具报错，将错误信息作为 `ToolMessage` 返回给大模型自我修复。

```python
# 核心工具注册表（字典映射）
tools_map = {
    "calculate": calculate,
    "get_weather": get_weather,
    "get_current_time": get_current_time,
    "search_notes": search_notes,
}
```

---

## 🚨 3. 踩坑与避坑指南（血泪史）

今天在纯手写代码时，踩中了几个极其致命的坑，特此记录：
- ❌ **拼写错误**：把 `user` 拼成 `uesr`，把 `tool_calls` 漏掉 `s` 写成 `tools_call`，把 `description` 写成 `decriptions`。导致大模型完全不响应或找不到工具。
- ❌ **模型名称错误**：填错模型名（`deepseek-flash`），导致请求报 404。
- ❌ **缩进致命伤**：`try...except` 以及 `messages.append` 没有缩进在 `for tool_call in msg.tool_calls:` 循环内部，导致多工具执行时逻辑全乱。
- ✅ **避坑心法**：多看终端的红字报错（Python 会提示 `Did you mean...`），多利用 PyCharm 的自动补全，多打印日志看程序执行到哪一步。

---

## 🚀 4. 终极运行效果展示

**用户输入**：
> “帮我搜索关于 Agent 的笔记，并计算从现在开始，到今晚 22:00 我还能学习多少个小时？”

**Agent 执行过程（ReAct 推理）**：
1. **第一轮**：大模型决定并行调用 `2` 个工具（查时间、搜笔记）。
2. **第二轮**：拿到当前时间 `16:57` 后，主动调用 `1` 个工具（计算器），算出距离 22:00 的时间差。
3. **第三轮**：发现时间充裕，又结合笔记内容调用 `1` 个工具，帮你分配了“1小时梳理+2小时动手”的详细课表。
4. **最终输出**：给出了一份极其贴心、排版优美的学习建议。

---
