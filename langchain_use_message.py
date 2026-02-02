from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 第一轮对话
messages = [
    SystemMessage("你是一名资深的测试工程师，擅长设计测试用例。"),
    HumanMessage("请为'用户登录功能'设计3个测试用例。")
]

response1 = model.invoke(messages)
print(f"AI: {response1.content}\n")

# 第二轮对话（添加第一轮的回复到历史中）
messages.append(AIMessage(response1.content))  # 添加 AI 的回复
messages.append(HumanMessage("请再增加2个异常场景的测试用例。"))  # 添加新的用户问题

response2 = model.invoke(messages)
print(f"AI: {response2.content}")
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage

# 加载环境变量
load_dotenv()

# 通过init_chat_model函数初始化DeepSeek模型 
model = init_chat_model("deepseek-chat",model_provider="deepseek")

# 通过定义消息message列表来调用大模型
messages = [
    SystemMessage(content="你叫小智，是一名助人为乐的助手。"),
    HumanMessage(content="你好，好久不见，请介绍下你自己。"),
]
# 调用大模型进行对话
response = model.invoke(messages)
# 获取大模型的响应内容
print(response.content)
# 获取此次对话消耗的token量（输入token、输出token、总共的token）
print(f"输入token: {response.usage_metadata['input_tokens']}")
print(f"输出token: {response.usage_metadata['output_tokens']}")
print(f"总共的token: {response.usage_metadata['total_tokens']}")    