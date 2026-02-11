"""
使用 Playwright MCP 服务进行浏览器自动化
示例：打开百度并搜索"柠檬班"
"""
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import asyncio

load_dotenv()

async def main():
    print("=" * 80)
    print("Playwright MCP - 百度搜索示例")
    print("=" * 80)
    
    # 1、创建 Playwright MCP 连接
    print("\n[步骤 1] 连接 Playwright MCP 服务器...")
    connection = StdioConnection(
        command="npx",
        args=["@playwright/mcp@latest"]
    )
    connection["transport"] = "stdio"
    print("✓ Playwright MCP 服务器连接已配置")
    
    # 2、加载 Playwright 工具
    print("\n[步骤 2] 加载 Playwright 工具...")
    client = MultiServerMCPClient(connections={"playwright": connection})
    tools = await client.get_tools(server_name="playwright")
    
    if not tools:
        print("⚠ 警告：未加载到任何工具，请确保已安装 Playwright")
        print("提示：首次运行需要安装 Playwright 浏览器，可能需要一些时间")
        return
    
    print(f"✓ 成功加载 {len(tools)} 个 Playwright 工具")
    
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
        system_prompt="""你是一个专业的浏览器自动化助手，可以使用 Playwright 工具进行：
        - 网页导航和浏览
        - 页面截图和内容提取
        - 表单填写和按钮点击
        - 元素查找和交互
        
        请根据用户的需求，使用合适的 Playwright 工具完成任务。
        在执行操作时，请确保等待页面加载完成后再进行下一步操作。"""
    )
    print("✓ Agent 创建成功")
    
    # 5、执行任务：打开百度并搜索"柠檬班"
    print("\n" + "=" * 80)
    print("开始执行任务：打开百度并搜索'柠檬班'")
    print("=" * 80)
    
    query = """请帮我完成以下任务：
    1. 打开百度网站 https://www.baidu.com
    2. 在搜索框中输入"柠檬班"
    3. 点击搜索按钮或按回车键
    4. 等待搜索结果页面加载完成
    5. 提取前5条搜索结果的标题和链接
    6. 截图保存搜索结果页面
    7. 最后用 JSON 格式返回提取的搜索结果信息"""
    
    print("\n任务描述：")
    print("-" * 80)
    print(query)
    print("-" * 80)
    
    try:
        result = await agent.ainvoke({
            "messages": [{"role": "user", "content": query}]
        })
        
        print("\n" + "=" * 80)
        print("执行结果：")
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
