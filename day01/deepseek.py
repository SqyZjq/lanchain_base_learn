from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

# 使用统一接口初始化模型（V1.0 推荐方式）
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 调用模型
response = model.invoke("请用一句话介绍 Python 编程语言")

# 输出结果
print(response.content)