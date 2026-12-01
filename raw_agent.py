import os
import json

from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime

# load_dotenv()
#
# # 初始化原生 OpenAI 客户端，指向 DeepSeek
# client = OpenAI(
#     api_key=os.getenv("DEEPSEEK_API_KEY"),
#     base_url="https://api.deepseek.com/v1"
# )
#
# # ==========================================
# # 1. 定义纯原生工具（就是普通函数）
# # ==========================================
# def calculate(num1: float, num2: float, operator: str) -> str:
#     if operator == "+": return str(num1 + num2)
#     if operator == "-": return str(num1 - num2)
#     if operator == "*": return str(num1 * num2)
#     if operator == "/":
#         if num2 == 0: raise ValueError("老板，这题太难了，我的CPU烧了") # 故意抛错，测试异常处理
#         return str(num1 / num2)
#     return "不支持的运算符"
#
# def get_weather(city: str) -> str:
#     if city == "北京": return "晴，25度"
#     return "多云，20度"
#
# def get_current_time()->str:
#     #获取当前的年月日时分秒
#     return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#
# # ==========================================
# # 2. 手工编写工具说明书 (JSON Schema)
# # ==========================================
# tools_schema = [
#     {
#         "type": "function",
#         "function": {
#             "name": "calculate",
#             "description": "当用户需要数学计算时调用此函数。",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "num1": {"type": "number", "description": "第一个数字"},
#                     "num2": {"type": "number", "description": "第二个数字"},
#                     "operator": {"type": "string", "description": "运算符，只能是 +, -, *, /"}
#                 },
#                 "required": ["num1", "num2", "operator"]
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "get_weather",
#             "description": "查询指定城市的天气情况。",
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "city": {"type": "string", "description": "城市名称"}
#                 },
#                 "required": ["city"]
#             }
#         }
#     },
#     {
#         "type":"function",
#         "function":{
#             "name":"get_current_time",
#             "description": "获取当前系统的日期和时间 ",
#             "parameters":{
#                 "type":"object",
#                 "properties":{}#这个工具不需要任何参数，所以留空括号
#             }
#
#         }
#
#
#
#     }
#
# ]
#
# # ==========================================
# # 3. 核心循环：手动实现 Agent Loop
# # ==========================================
# # 建立记忆库，注意这里是原生字典，不是 LangChain 对象
# messages = [{"role": "user", "content": "现在几点了？顺便帮我查一下上海的天气。"}]
#
# max_turns = 5  # 验收 4：设置最大执行次数，防止死循环
# turn = 0
#
# while turn < max_turns:  # 验收 2：自己实现循环
#     turn += 1
#     print(f"\n--- 第 {turn} 轮循环开始 ---")
#
#     # 发起请求 (原生 HTTP)
#     response = client.chat.completions.create(
#         model="deepseek-chat",
#         messages=messages,
#         tools=tools_schema
#     )
#
#     msg = response.choices[0].message
#
#     # 把 AI 的回复存进历史 (注意：原生库返回的是对象，要用 model_dump() 转成字典才能存)
#     messages.append(msg.model_dump())
#
#     # 验收 1：不用 LangChain 的终止条件判断
#     if not msg.tool_calls:
#         print(f"\n🤖 最终回答：{msg.content}")
#         break  # 刹车，退出循环！
#
#     print(f"🤖 大模型要求调用 {len(msg.tool_calls)} 个工具！")
#
#     # 验收 3：遍历并执行多个工具
#     for tool_call in msg.tool_calls:
#         tool_name = tool_call.function.name
#         # 原生返回的是 JSON 字符串，必须手动用 json.loads 解析
#         tool_args = json.loads(tool_call.function.arguments)
#
#         print(f"📦 准备执行工具：{tool_name}，参数：{tool_args}")
#
#         result = ""
#         # 验收 5：异常处理
#         try:
#             if tool_name == "calculate":
#                 result = calculate(**tool_args)
#             elif tool_name == "get_weather":
#                 result = get_weather(**tool_args)
#             elif tool_name == "get_current_time":
#                 result = get_current_time()
#             else:
#                 result = "找不到该工具"
#         except Exception as e:
#             # 🔥 关键：工具报错了，不能直接崩，要把错误信息当成结果交还给大模型
#             result = f"工具执行失败，错误原因：{str(e)}"
#             print(f"❌ 工具报错：{result}")
#
#         # 把工具结果打包成原生字典，塞回历史
#         messages.append({
#             "role": "tool",
#             "tool_call_id": tool_call.id,  # 极其关键：原生的 id 在这里
#             "name": tool_name,
#             "content": result
#         })
#
# else:
#     print("\n⚠️ 达到最大循环次数，Agent 强制终止！")
def send_email(to: str, subject: str, body: str, cc: None|str = None) -> str:
    pass

tool_schema= [{
    "type" :"function",
    "function": {
    "name": "send_email",
    "description": "当给指定人员发送电子邮件，当用户明确要求发送邮件，汇报工作或通知某人时候使用",
    "parameters":{
        "type": "object",
        "properties":{
            "to":{
                "type":"string",
                "description":"收件人的邮箱，例如 'boss@company.com'"
            },
            "subject":{
                "type": "string",
                "description" : " 邮件的主题"
            },
            "body":{
                "type": "string",
                "description" : " 邮件的内容"
            },
            "cc": {
                "type":"string",
                "description" :" 邮件的书写人"
            }
        },
        "required": ["to","subject","body"]
    }
  }
}
]



