from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os

# 加载 .env 中的环境变量
load_dotenv()

# 检查密钥是否加载成功（调试用）
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("❌ 未找到 DEEPSEEK_API_KEY，请检查 .env 文件")

print("✅ 正在初始化 DeepSeek 模型...")

# 使用 LangChain 1.0+ 的统一接口
model = init_chat_model(
    model="deepseek-chat",       # DeepSeek 官方模型名
    model_provider="deepseek"    # 必须指定 provider
)

# 调用模型
print("🤖 正在请求回答...")
response = model.invoke("你好！请用一句话介绍 DeepSeek 大模型。")

# 输出结果
print("\n💬 模型回复：")
print(response.content)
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