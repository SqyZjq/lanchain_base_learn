# test_client.py
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import asyncio

load_dotenv()

async def main():
    # 1、创建 MCP 连接
    connection = StdioConnection(
        command=r"D:\software\miniconda3\envs\langchain-lemon\python.exe",
        args=["day05/8.test_mcp_server.py"]
    )
    connection["transport"] = "stdio"
    
    # 2、加载工具
    client = MultiServerMCPClient(connections={"TestTools": connection})
    tools = await client.get_tools(server_name="TestTools")
    print(f"已加载 {len(tools)} 个工具：{[t.name for t in tools]}")

        # 3、初始化模型
    model = init_chat_model("deepseek-chat", model_provider="deepseek")
    
    # 4、创建 Agent 并测试
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt="你是一个专业的测试工程师助手，可以使用测试工具查询测试用例、统计测试结果等。"
    )
    
    queries = [
        "查询测试用例 TC001 的详情",
        "统计一下测试通过率",
        "列出所有失败的测试用例"
    ]
    
    for query in queries:
        print(f"\n问题：{query}")
        result = await agent.ainvoke({"messages": [{"role": "user", "content": query}]})
        print(f"回答：{result['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())