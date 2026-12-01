# import os
# import json
# from openai import OpenAI
# from dotenv import load_dotenv
#
# # ---------------------
# # tools
# def get_weather(city: str) -> str:
#     if city == "上海":
#         return "多云 26°"
#     return "下雨 17°"
#
#
# # tool_schema
# tools_scheme = [
#     {
#         "type": "function",
#         "function": {
#             "name": "get_weather",
#             "description": "当用户查询天气有关信息调用",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "city": {
#                         "type": "string",
#                         "description": "天气地点的信息"
#                     }
#                 },
#                 "required": ["city"]
#             }
#         }
#     }
# ]
# # 接入大模型
# load_dotenv()
# api_key = os.getenv("DEEPSEEK_API_KEY")
# client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
#
# # 函数映射表
# tool_MAP = {
#     "get_weather": get_weather
# }
#
#
# def run_agent(user_input: str, maxs_turn: int = 5):
#     messages = [{"role": "user", "content": user_input}]
#
#     for turn in range(1, maxs_turn + 1):
#         print(f"--------这是第{turn}轮---------")
#
#         res = client.chat.completions.create(
#             model="deepseek-flash",
#             messages=messages,
#             tools=tools_scheme,
#         )
#         msg = res.choices[0].message
#
#         messages.append(msg.model_dump())
#
#         if not msg.tool_calls:
#             print(f"最终回答:{msg.content}")
#             return
#
#         for tc in msg.tool_calls:
#             name = tc.function.name
#             args = json.loads(tc.function.arguments or "{}")
#             print(f"调用{name}工具，参数{args}")
#
#             try:
#                 result = tool_MAP[name](**args)
#             except Exception as e:
#                 result = f"错误的信息是: {e}"
#
#             messages.append({
#                 "role": "tool",
#                 "tool_call_id": tc.id,
#                 "name": name,
#                 "content": result
#             })
# run_agent("北京天气怎么样")


import os
import json
from openai import OpenAI
from dotenv import load_dotenv


# 函数定义
def get_weather(city: str) -> str:
    if city == "上海":
        return "上海的天气是晴天，非常舒服"
    return "北京的天气是雨天，有些寒冷"


def send_email(to: str, subject: str, body: str, cc: str | None = None) -> str:
    return f"{cc} :给{to}发了一份主题为: {subject}，内容为：{body}的邮件"


load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")
client = OpenAI(api_key=api_key, base_url="https/:/api.deepseek.com")

tool_MAP = {"get_weather": get_weather, "send_email": send_email}

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "当用户查询城市天气时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "天气查询的地点信息"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "当用户给别人发邮件时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": "收件人的姓名"
                    },
                    "subject": {
                        "type": "string",
                        "description": "邮件的主题"
                    },
                    "body": {
                        "type": "string",
                        "description": "邮件的内容"
                    },
                    "cc": {
                        "type": "string",
                        "description": "发件人的姓名"
                    }
                },
                "required": ["to", "subject", "body"]
            }
        }
    }
]


def run_agent(user_input: str, maxs_turn: int = 5):
    messages = [{"role": "user", "content": user_input}]

    for turn in range(1, maxs_turn + 1):
        print(f"----------这是第{turn}轮----------")

        res = client.chat.completions.create(
            model="deepseek-flash",
            messages=messages,
            tools=tools_schema,
        )

        msg = res.choice[0].message

        messages.append(msg.model_dump())

        if not msg.tool_calls:
            print(f"最终回答是{msg.content}")
            return

        for tool_call in msg.tool_calls:
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments or "{}")
            print(f"调用{name}工具,参数{args}")

            try:
                result = tool_MAP[name](**args)
            except Exception as e:
                result = f"错误的信息是:{e}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": name,
                "content": result})
