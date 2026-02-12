from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import asyncio

load_dotenv()


async def main():
    # 1、创建 MCP 连接
    connection = StdioConnection(command="npx", args=["@playwright/mcp@latest"])
    connection["transport"] = "stdio"

    # 2、加载工具
    client = MultiServerMCPClient(connections={"playwright": connection})
    tools = await client.get_tools(server_name="playwright")
    print(f"已加载 {len(tools)} 个工具：{[t.name for t in tools]}")

    # 3、初始化模型
    model = init_chat_model("deepseek-chat", model_provider="deepseek")

    # 4、创建 Agent
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt="你是一个专业的自动化测试工程师助手，可以使用playwright mcp工具进行自动化测试。",
    )

    prompt = """请帮我完成以下自动化测试任务：
1. 打开百度首页 https://www.baidu.com
2. 在搜索框中输入'柠檬班'并点击搜索按钮
3. 等待搜索结果加载完成后，告诉我搜索结果的第一条标题是什么

请按顺序执行以上步骤，并在最后告诉我第一条搜索结果的标题。"""

    # 一次性发送完整任务，Agent 会自动规划并执行所有步骤
    result = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
    print(f"\nAgent 回复：\n{result['messages'][-1].content}")

    # 关闭客户端
    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
