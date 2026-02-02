from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import os  # ← 确保这行存在！

# 加载 .env 文件
load_dotenv()

# 初始化百炼（通义千问）模型，通过 OpenAI 兼容接口
model = ChatOpenAI(
    model="qwen-plus",
    api_key=os.getenv("DASHSCOPE_API_KEY"),  # 从 .env 读取
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

# 调用模型
response = model.invoke("请简单介绍下你自己")
print(response.content)