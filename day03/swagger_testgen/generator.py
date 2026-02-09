from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import json

load_dotenv()

# 使用统一接口初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")


def generate_test_code(endpoint_info: dict):
    """
    根据接口信息生成Pytest测试代码
    
    Args:
        endpoint_info: 包含接口信息的字典，包含 path, method, summary, parameters, requestBody 等字段
    
    Returns:
        str: 生成的测试代码字符串
    """
    # 1. 创建 Prompt 模板
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "你是一个资深接口测试工程师，擅长使用 Pytest 编写自动化测试脚本。"),
        ("user", """请根据以下 API 接口信息，使用 Pytest 格式生成一个自动化测试脚本：

路径: {path}
方法: {method}
功能描述: {summary}
参数: {parameters}
请求体: {request_body}

要求：
- 使用 requests 发送请求
- 包含基本断言（状态码、响应体结构等）
- 使用函数方式组织测试
- 代码要完整、可运行
- 添加必要的注释

请直接输出完整的 Python 测试代码，不要包含任何解释文字。""")
    ])
    
    # 2. 格式化消息（准备输入数据）
    messages = prompt_template.format_messages(
        path=endpoint_info.get("path", ""),
        method=endpoint_info.get("method", "GET"),
        summary=endpoint_info.get("summary", ""),
        parameters=json.dumps(endpoint_info.get("parameters", []), ensure_ascii=False, indent=2),
        request_body=json.dumps(endpoint_info.get("requestBody", {}), ensure_ascii=False, indent=2)
    )
    
    # 3. 调用模型
    response = model.invoke(messages)
    
    # 4. 提取响应内容
    return response.content