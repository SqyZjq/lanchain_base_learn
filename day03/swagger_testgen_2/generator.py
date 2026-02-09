"""
AI 驱动的测试代码生成模块
使用 LangChain 调用大模型生成 Pytest 测试代码
"""
import json
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化模型（使用统一接口）
model = init_chat_model("deepseek-chat", model_provider="deepseek")


def generate_test_code(endpoint_info: Dict[str, Any], base_url: str = "http://localhost:8080") -> str:
    """
    根据接口信息生成 Pytest 测试代码
    
    Args:
        endpoint_info: 包含接口信息的字典，包含：
            - path: 接口路径
            - method: HTTP 方法
            - summary: 接口描述
            - parameters: 请求参数列表
            - requestBody: 请求体
            - responses: 响应定义
        base_url: API 基础 URL，默认为 http://localhost:8080
    
    Returns:
        str: 生成的测试代码字符串
    """
    # 创建 Prompt 模板
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", """你是一名资深接口测试工程师，擅长使用 Pytest 编写自动化测试脚本。

你的职责：
- 根据接口信息生成完整的测试用例
- 考虑正常场景、异常场景、边界值测试
- 确保测试用例可执行、可维护
- 使用 requests 库发送 HTTP 请求
- 包含基本断言（状态码、响应体结构验证）
- 使用函数式测试组织
- 代码要完整、可运行
- 添加必要的注释说明"""),
        
        ("user", """请根据以下 API 接口信息，使用 Pytest 格式生成一个自动化测试脚本：

接口路径: {path}
HTTP 方法: {method}
功能描述: {summary}
接口描述: {description}
请求参数: {parameters}
请求体: {request_body}
响应定义: {responses}
基础URL: {base_url}

要求：
1. 使用 requests 库发送 HTTP 请求
2. 包含基本断言（状态码、响应体结构等）
3. 使用函数式测试组织（def test_xxx()）
4. 代码要完整、可运行
5. 添加必要的注释说明
6. 考虑正常场景和异常场景
7. 使用 pytest.mark.parametrize 如果适合
8. 包含必要的导入语句（import requests, pytest 等）

请直接输出完整的 Python 测试代码，不要包含任何解释文字或 markdown 代码块标记。""")
    ])
    
    # 格式化消息（准备输入数据）
    messages = prompt_template.format_messages(
        path=endpoint_info.get("path", ""),
        method=endpoint_info.get("method", "GET"),
        summary=endpoint_info.get("summary", "无描述"),
        description=endpoint_info.get("description", "无详细描述"),
        parameters=json.dumps(
            endpoint_info.get("parameters", []), 
            ensure_ascii=False, 
            indent=2
        ),
        request_body=json.dumps(
            endpoint_info.get("requestBody", {}), 
            ensure_ascii=False, 
            indent=2
        ),
        responses=json.dumps(
            endpoint_info.get("responses", {}), 
            ensure_ascii=False, 
            indent=2
        ),
        base_url=base_url
    )
    
    # 调用模型生成代码
    response = model.invoke(messages)
    
    # 提取响应内容
    code = response.content
    
    # 清理代码（移除可能的 markdown 代码块标记）
    code = code.strip()
    if code.startswith("```python"):
        code = code[9:]
    elif code.startswith("```"):
        code = code[3:]
    if code.endswith("```"):
        code = code[:-3]
    code = code.strip()
    
    return code


def generate_test_code_batch(
    endpoints: list[Dict[str, Any]], 
    base_url: str = "http://localhost:8080"
) -> Dict[str, str]:
    """
    批量生成测试代码
    
    Args:
        endpoints: 接口信息列表
        base_url: API 基础 URL
    
    Returns:
        dict: 接口路径到测试代码的映射
    """
    results = {}
    for endpoint in endpoints:
        key = f"{endpoint['method']} {endpoint['path']}"
        try:
            code = generate_test_code(endpoint, base_url)
            results[key] = code
        except Exception as e:
            results[key] = f"# 生成失败: {str(e)}"
    
    return results
