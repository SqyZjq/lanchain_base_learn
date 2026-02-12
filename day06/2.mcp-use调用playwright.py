import asyncio
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from mcp_use import MCPAgent, MCPClient

async def main():
    # 加载环境变量
    load_dotenv()

    # 创建 Playwright MCP 服务器的配置字典
    config = {
        "mcpServers": {
            "playwright": {
                "command": "npx",
                "args": ["@playwright/mcp@latest"],
            }
        }
    }

    # 从配置创建 MCPClient
    client = MCPClient.from_dict(config)

    # 创建 LLM（使用 DeepSeek 模型）
    model = init_chat_model(model="deepseek-chat", model_provider="deepseek")

    # 使用客户端创建代理
    agent = MCPAgent(llm=model, client=client, max_steps=30)

    prompt = """请帮我完成以下自动化测试任务：
1. 打开谷歌首页 https://www.google.com
2. 在搜索框中输入'柠檬班'并点击搜索按钮
3. 等待搜索结果加载完成后，告诉我搜索结果的第一条标题是什么

请按顺序执行以上步骤，并在最后告诉我第一条搜索结果的标题。"""

    # 运行查询
    result = await agent.run(prompt)
    print("result:", result)

if __name__ =="__main__":
    asyncio.run(main())