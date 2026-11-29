import os
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage,SystemMessage
from langchain_core.tools import tool

load_dotenv()

llm=ChatOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com/v1",
    model="deepseek-flash",
    temperature=0.5
)

@tool
def calculate(num1: float,num2: float,operator: str) ->str:
    """ 当用户询问数学计算调用此函数"""
    try:
        if operator == "+":
            return num1 + num2
        elif operator == "-":
            return num1 - num2
        elif operator == "*":
            return num1 * num2
        elif operator == "/":
            if num2 == 0:
                return "被除数不能为0"
            else:
                return num1 / num2
        else:
            return "不支持的运算符"
    except Exception as e:
        return f"计算发生错误：{str(e)}"

llm_with_tools=llm.bind_tools([calculate])

messages=[
    SystemMessage(content="你是一个教了20年数学的高中数学老师")
]
print("\n你好！如果不需要请按quit")
while True:
    user_input=input("你 :")
    if user_input=="quit":
        print("欢迎下次使用！")
        break
    messages.append(HumanMessage(content=user_input))

    response=llm_with_tools.invoke(messages)
    messages.append(response)

    #检查AI是否调用tool
    if response.tool_calls:
        print(f"\n[系统提示] 🤖 大模型决定调用工具！")

    #遍历模型发来的工具调用请求
        for tool_call in response.tool_calls:
        #提取json的参数
            tool_name=tool_call["name"]
            tool_args=tool_call["args"]

            print(f"[系统提示] 📦 收到模型传来的 JSON 参数：{tool_args}")

            if tool_name =="calculate":
                result=calculate.invoke(tool_args)

                tool_message=ToolMessage(
                content=result,
                tool_call_id=tool_call["id"]
                )
                messages.append(tool_message)
                # 带着工具的结果，进行第二次调用，让模型总结输出
                print("\n[系统提示] 🚀 将工具结果返回给模型，等待最终生成...")
                final_response=llm_with_tools.invoke(messages)
                print(f"\n🤖 AI 最终回答：{final_response.content}")
                messages.append(final_response)
    else:
        # 如果模型不需要工具，直接输出
        print(f"\n🤖 AI 最终回答：{response.content}")


