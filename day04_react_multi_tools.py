import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

from datetime import datetime


# 工具 1：计算器
def calculate(num1: float, num2: float, operator: str) -> str:
    if operator == "+": return str(num1 + num2)
    if operator == "-": return str(num1 - num2)
    if operator == "*": return str(num1 * num2)
    if operator == "/":
        if num2 == 0: raise ValueError("除数不能为 0")
        return str(num1 / num2)
    return "不支持的运算符"


# 工具 2：查天气
def get_weather(city: str) -> str:
    if city == "北京": return "晴，25度"
    return "多云，20度"


# 工具 3：看时间
def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# 工具 4：搜笔记（模拟本地文件）
def search_notes(keyword: str) -> str:
    notes = [
        "Day 1: FastAPI 路由",
        "Day 2: Pydantic 与 Pytest",
        "Day 3: Agent 原生循环与 Tool Calling",
        "Day 4: ReAct 与多工具协作"
    ]
    results = [n for n in notes if keyword in n]
    return str(results) if results else "未找到相关笔记"


tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "当用户计算两个数字时候调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "num1": {
                        "type": "number",
                        "description": "需要计算的第一个数字"
                    },
                    "num2": {
                        "type": "number",
                        "description": "需要计算的第二个数字"
                    },
                    "operator": {
                        "type": "string",
                        "description": "两个数需要进行计算的运算符号"
                    }
                },
                "required": ["num1", "num2", "operator"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "当用户查询天气时候调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "用户查询的天气城市地点信息"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "用户获得目前的时间时调用",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_notes",
            "description": "当用户搜索笔记时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "查询笔记的关键词"
                    }
                },
                "required": ["keyword"]
            }
        }
    }
]

# 花名册
tools_map = {
    "calculate": calculate,
    "get_weather": get_weather,
    "get_current_time": get_current_time,
    "search_notes": search_notes,
}

# 系统提示词
system_prompt = """
你是一个严谨的学习助理。你现在处于 ReAct 模式（Reasoning + Acting）。
遇到复杂任务，你必须遵守以下规则：
1. 先思考（Reasoning）：分析用户需要什么。
2. 如果需要多个数据，请先调用获取基础数据的工具（比如先查时间）。
3. 拿到结果后，如果需要计算，再调用计算工具。
4. 如果工具报错，请自己调整参数重试，或者向用户报告错误。
"""

user_task = "帮我搜索关于 Agent 的笔记，并计算从现在开始，到今晚 22:00 我还能学习多少个小时？"

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_task}
]

print("🤖 学习助理已上线，开始分析任务...\n")

max_turns = 5
turn = 0

while turn < max_turns:
    turn += 1

    response = client.chat.completions.create(
        model="deepseek-flash",
        tools=tools_schema,
        messages=messages,
    )

    msg = response.choices[0].message
    messages.append(msg.model_dump())

    if not msg.tool_calls:
        print(f"最终的回答是：{msg.content}")
        break

    print(f"🧠 大模型决定调用 {len(msg.tool_calls)} 个工具！")

    for tool_call in msg.tool_calls:
        tool_name = tool_call.function.name
        tool_args = json.loads(tool_call.function.arguments)

        try:
            result = tools_map[tool_name](**tool_args)
        except Exception as e:
            result = f"错误的信息是{e}"

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": result
            }
        )
else:
    print("已到达最大循环次数")
