import asyncio
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from mcp_use import MCPAgent, MCPClient

async def main(target_url, description):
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

    prompt = f"""
你是一个 Playwright MCP 代理，请完成以下任务：

目标 URL: {target_url}
用户需求: {description}

最后请严格按照以下要求生成 Playwright Python 测试脚本：
1. 必须使用 `from playwright.sync_api import Page, expect`。
2. 使用 `pytest` 风格编写，测试函数定义为 `def test_xxx(page: Page):`，函数名需体现用户需求语义（例如 test_search_python）。
3. 只能使用 pytest fixture 提供的 `page`，禁止使用 `with sync_playwright()`。
4. 元素定位优先使用稳定选择器（`get_by_role`、`get_by_label`、`get_by_placeholder`、`get_by_test_id`）。
5. 测试脚本必须包含至少一个断言，使用 `expect(...)` 进行验证。
6. 测试脚本访问页面时必须使用相对路径，例如 `page.goto("/")`，从而支持 pytest.ini 或命令行传入的 base_url。
7. 脚本必须为完整可运行的 Python 代码，不允许包含注释、解释或未使用的 import。
8. 请直接输出 Python 代码，不要包含任何解释或说明文字。
"""

    # 运行查询
    result = await agent.run(prompt)
    print("result:", result)

if __name__ =="__main__":
    asyncio.run(main(target_url="http://mall.lemonban.com:3344", 
    description="登录异常场景测试,用账号lemon_auto 密码lemon123456"))