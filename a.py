import os
import json
from openai import OpenAI
from dotenv import load_dotenv


def get_weather(city: str) -> str:
    if city == "上海":
        return "上海的天气是晴天"
    else:
        return "北京的天气是多云"


tool_MAP = {
    "get_weather": get_weather
}

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")
client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "当用户查询天气时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "天气的地点信息"
                    }
                },
                "required": ["city"]
            }
        }
    }
]


def run_agent(user_input: str, Maxs_turn: int = 5):
    messages = [{"role": "user", "content": user_input}]
    for turn in range(1, Maxs_turn + 1):
        response = client.chat.completions.create(
            model="deepseek-flash",
            messages=messages,
            tools=tools_schema,
        )

        msg = response.choices[0].message
        messages.append(msg.model_dump())

        if not msg.tool_calls:
            print(f"最终回答是:{msg.content}")
            return

        for tool_call in msg.tool_calls:
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments or "{}")

            try:
                result = tool_MAP[name](**args)
            except Exception as e:
                result = f"错误的信息是{e}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": name,
                "content": result, })


run_agent("shanghai")
