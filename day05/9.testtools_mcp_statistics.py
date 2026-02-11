"""
使用 TestTools MCP 服务统计测试用例详情信息
通过 langchain-mcp-adapters 连接 MCP 服务器并调用工具
"""
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()

async def main():
    print("=" * 80)
    print("TestTools MCP - 测试用例统计示例")
    print("=" * 80)
    
    # 1、创建 TestTools MCP 连接
    print("\n[步骤 1] 连接 TestTools MCP 服务器...")
    python_path = r"D:\software\miniconda3\envs\langchain-learn\python.exe"
    connection = StdioConnection(
        command=python_path,
        args=["day05/8.test_mcp_server.py"]
    )
    connection["transport"] = "stdio"
    print(f"✓ TestTools MCP 服务器连接已配置: {python_path}")
    
    # 2、加载工具
    print("\n[步骤 2] 加载 TestTools...")
    client = MultiServerMCPClient(connections={"test_tools": connection})
    tools = await client.get_tools(server_name="test_tools")
    
    if not tools:
        print("⚠ 警告：未加载到任何工具")
        return
    
    print(f"✓ 成功加载 {len(tools)} 个工具：")
    for i, tool in enumerate(tools, 1):
        desc = tool.description[:60] + "..." if tool.description and len(tool.description) > 60 else (tool.description or "无描述")
        print(f"  {i}. {tool.name}: {desc}")
    
    # 3、初始化模型
    print("\n[步骤 3] 初始化模型...")
    try:
        model = init_chat_model("deepseek-chat", model_provider="deepseek")
        print("✓ 模型初始化成功")
    except Exception as e:
        print(f"✗ 模型初始化失败: {e}")
        print("提示：请确保在 .env 文件中配置了 DEEPSEEK_API_KEY")
        return
    
    # 4、创建 Agent
    print("\n[步骤 4] 创建 Agent...")
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt="""你是一个专业的测试工程师助手，可以使用测试工具：
        - get_test_statistics: 获取测试统计信息（总数、通过数、失败数、通过率）
        - list_test_cases: 列出所有测试用例或按状态筛选
        - get_test_case: 查询指定测试用例的详细信息
        
        请根据用户的需求，使用合适的工具完成任务。"""
    )
    print("✓ Agent 创建成功")
    
    # 5、执行任务：统计测试用例详情信息
    print("\n" + "=" * 80)
    print("开始统计测试用例详情信息")
    print("=" * 80)
    
    query = """请帮我统计测试用例的详细信息，包括：
    1. 总体测试统计（总数、通过数、失败数、通过率）
    2. 所有测试用例的列表（包括每个用例的 ID、名称、状态、耗时）
    3. 失败用例的详细信息
    4. 每个用例的详细情况
    
    请用结构化的方式呈现结果，最好使用 JSON 格式。"""
    
    print("\n任务描述：")
    print("-" * 80)
    print(query)
    print("-" * 80)
    print("\nAgent 将自动调用以下工具：")
    print("  → get_test_statistics() - 获取统计信息")
    print("  → list_test_cases() - 获取所有用例")
    print("  → list_test_cases(status='failed') - 获取失败用例")
    print("  → get_test_case() - 获取每个用例详情")
    print("-" * 80)
    
    try:
        result = await agent.ainvoke({
            "messages": [{"role": "user", "content": query}]
        })
        
        print("\n" + "=" * 80)
        print("统计结果：")
        print("=" * 80)
        print(result['messages'][-1].content)
        
    except Exception as e:
        print(f"\n✗ 执行失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("任务完成")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
