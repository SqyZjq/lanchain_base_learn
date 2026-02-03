from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 流式输出
print("AI 回答：", end="", flush=True)
for chunk in model.stream("请讲一个笑话"):
    print(chunk.content, end="", flush=True)  
print()  # 最后换行

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")
# 流式输出并累加
full_message = None

for chunk in model.stream("请讲一个笑话"):
    print(chunk.content, end="", flush=True)
    # 累加 chunk 形成完整消息
    # 如果 full_message 已经有内容，就继续拼接；如果还没有内容，就直接用当前 chunk 作为初始值。
    full_message = full_message + chunk if full_message else chunk

print(f"\n\n完整消息: {full_message.content}")

# 可以添加到消息历史中，用于多轮对话
messages = [HumanMessage("请讲一个笑话"), full_message]