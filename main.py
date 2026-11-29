# # import os
# # from langchain_core.messages import SystemMessage, HumanMessage,AIMessage
# # from dotenv import load_dotenv
# # from langchain_openai import ChatOpenAI
# #
# # #读取api
# # load_dotenv()
# #
# # #初始化大模型
# # llm=ChatOpenAI(
# #     api_key=os.getenv("DEEPSEEK_API_KEY"),
# #     base_url="https://api.deepseek.com/v1",
# #     model="deepseek-flash",
# #     temperature=0.5
# # )
# # #初始化记忆列表
# # messages =[
# #     SystemMessage(content="你是一个女性程序员，说话很暧昧")
# # ]
# #
# # print("你的聊天机器人已经上线，按quit退出")
# #
# # #开启命令死循环
# # while(True):
# #     user_input=input("\n👨‍💻 你: ")
# #
# #     #退出机制
# #     if user_input.lower()=="quit":
# #         print("拜拜")
# #         break
# #     #把你说的话装进记忆列表
# #     messages.append(HumanMessage(content=user_input))
# #
# #     #发送请求
# #     response=llm.invoke(messages)
# #
# #
# #     print(f"\n🤖 AI: {response.content}")
# #
# #     #把AI的回答装进记忆列表，防止下轮聊天，AI忘记自己说了什么
# #     messages.append(AIMessage(content=response.content))
#
#
# import os
# import json
# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
# from langchain_core.messages import HumanMessage, ToolMessage
# from langchain_core.tools import tool
#
# # 加载环境变量
# load_dotenv()
#
#
# # ==========================================
# # 🛠️ 步骤 4的前半段：【工具注册】
# # 我们定义一个普通的 Python 函数，用 @tool 注册它
# # 注意：函数内部的文档字符串（Docstring）和类型提示，就是给 AI 看的！
# # ==========================================
# @tool
# def get_weather(city: str) -> str:
#     """查询指定城市的天气情况。"""
#     print(f"\n[系统提示] 🔧 正在真正执行本地 Python 函数：查询 {city} 的天气...")
#     # 真实场景这里会调用天气 API，这里为了演示，我们直接返回假数据
#     if city == "北京":
#         return "晴，25摄氏度"
#     return "多云，20摄氏度"
#
#
# # 初始化大模型
# llm = ChatOpenAI(
#     api_key=os.getenv("DEEPSEEK_API_KEY"),
#     base_url="https://api.deepseek.com/v1",
#     model="deepseek-chat"
# )
#
# # ==========================================
# # 🛠️ 步骤 2：【Tool Schema（工具参数描述）】
# # 我们调用 .bind_tools()，LangChain 会把刚才的 get_weather 翻译成一段
# # 结构化的 JSON Schema（说明书），偷偷塞给大模型。
# # ==========================================
# llm_with_tools = llm.bind_tools([get_weather])
#
# # 开始对话
# messages = [HumanMessage(content="北京今天天气怎么样？")]
#
# print("👨‍💻 用户提问：北京今天天气怎么样？")
#
# # ==========================================
# # 🛠️ 步骤 1 & 3：【Tool Calling & JSON 参数】
# # 第一次调用模型。模型看到说明书，发现需要查天气。
# # 此时模型不会直接回答，而是返回一个 tool_calls 指令。
# # ==========================================
# response = llm_with_tools.invoke(messages)
#
# # 把 AI 的这次回复（包含调用指令）加入记忆
# messages.append(response)
#
# # 检查 AI 是否要求调用工具
# if response.tool_calls:
#     print(f"\n[系统提示] 🤖 大模型决定调用工具！")
#
#     # 遍历模型发来的工具调用请求
#     for tool_call in response.tool_calls:
#         # 提取 JSON 参数
#         tool_name = tool_call["name"]
#         tool_args = tool_call["args"]  # 这就是【JSON 参数】，例如 {"city": "北京"}
#
#         print(f"[系统提示] 📦 收到模型传来的 JSON 参数：{tool_args}")
#
#         # ==========================================
#         # 🛠️ 步骤 4的后半段：【工具执行】
#         # 你自己的代码接单，根据名字找到真正的函数，把参数塞进去运行
#         # ==========================================
#         if tool_name == "get_weather":
#             # 执行本地函数
#             result = get_weather.invoke(tool_args)
#
#             # ==========================================
#             # 🛠️ 步骤 5：【结果返回给模型】
#             # 把执行结果包装成 ToolMessage，塞回 messages 列表
#             # 必须带上 tool_call_id，让模型知道这是哪次请求的结果
#             # ==========================================
#             tool_message = ToolMessage(
#                 content=result,
#                 tool_call_id=tool_call["id"]
#             )
#             messages.append(tool_message)
#
#     # 带着工具的结果，进行第二次调用，让模型总结输出
#     print("\n[系统提示] 🚀 将工具结果返回给模型，等待最终生成...")
#     final_response = llm_with_tools.invoke(messages)
#     print(f"\n🤖 AI 最终回答：{final_response.content}")
# else:
#     # 如果模型不需要工具，直接输出
#     print(f"\n🤖 AI 最终回答：{response.content}")