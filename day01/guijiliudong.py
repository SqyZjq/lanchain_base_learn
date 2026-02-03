# aly.py
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

load_dotenv()

model = ChatOpenAI(
    model="deepseek-ai/DeepSeek-V2.5",  # 或其他 SiliconFlow 支持的模型
    api_key=os.getenv("SILICONFLOW_API_KEY"),
    base_url="https://api.siliconflow.cn/v1"
)

response = model.invoke("你好，请介绍一下你自己。")
print(response.content)