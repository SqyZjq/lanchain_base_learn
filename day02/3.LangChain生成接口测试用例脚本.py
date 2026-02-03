from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 定义 Prompt 模板
prompt_template = ChatPromptTemplate.from_messages([
    ("system", """你是一名资深接口测试工程师，擅长使用 Pytest 编写自动化测试脚本。

你的职责：
- 根据接口信息生成完整的测试用例
- 考虑正常场景、异常场景、边界值测试
- 确保测试用例可执行、可维护"""),
    
    ("user", """请根据以下接口信息生成测试用例：

接口路径：{path}
请求方法：{method}
功能描述：{summary}
请求参数：{parameters}
请求体：{request_body}

要求：
1. 生成至少 3 个测试用例（正常、异常、边界值）
2. 使用 Pytest 格式
3. 包含断言（状态码、响应体结构）
4. 代码要完整、可运行
5. 添加必要的注释

请直接输出完整的 Python 测试代码。""")
])

def generate_test_cases(api_info: dict):
    """根据接口信息生成测试用例"""
    
    # 格式化消息
    messages = prompt_template.format_messages(
        path=api_info.get("path", ""),
        method=api_info.get("method", "GET"),
        summary=api_info.get("summary", ""),
        parameters=json.dumps(api_info.get("parameters", []), ensure_ascii=False, indent=2),
        request_body=json.dumps(api_info.get("requestBody", {}), ensure_ascii=False, indent=2)
    )
    
    # 调用模型
    response = model.invoke(messages)
    return response.content

# 使用示例 -- 升级：将这里的数据通过实际的接口数据代替（Swagger文档解析获取到）
api_info = {
    "path": "/api/user/login",
    "method": "POST",
    "summary": "用户登录接口",
    "parameters": [],
    "requestBody": {
        "username": "string",
        "password": "string"
    }
}

test_code = generate_test_cases(api_info)
print(test_code)