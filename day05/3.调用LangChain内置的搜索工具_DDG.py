import os
from pathlib import Path
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_community.tools import DuckDuckGoSearchRun
from dotenv import load_dotenv

# 无论从哪个目录运行，都确保加载到项目根目录的 .env
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

# 初始化模型
# 确保 .env 中配置了 DEEPSEEK_API_KEY
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 创建搜索工具 (使用 DuckDuckGo，无需 API Key)
search_tool = DuckDuckGoSearchRun()

# 创建 Agent
agent = create_agent(
    model=model,
    tools=[search_tool],
    system_prompt="你是一个有用的助手，可以帮助用户搜索最新信息。"
)

# 执行
print("正在使用 DuckDuckGo 搜索...")
result = agent.invoke({
    "messages": [{"role": "user", "content": "2025年诺贝尔物理学奖得主是谁？"}]
})

print(result["messages"][-1].content)
