from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 通过init_chat_model函数初始化DeepSeek模型 
model = init_chat_model("deepseek-chat",model_provider="deepseek")

# 调用大模型进行对话
response = model.invoke("你好，我是谁")
# 获取大模型的响应内容
print(response.content)