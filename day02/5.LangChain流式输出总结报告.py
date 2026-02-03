from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")

def generate_test_report(test_results):
    """实时生成测试报告"""
    prompt = f"""请根据以下测试结果生成测试报告：

{test_results}

要求：
1. 总结测试执行情况
2. 列出失败的测试用例
3. 分析失败原因
4. 给出改进建议
"""
    
    print("正在生成测试报告...\n")
    print("=" * 50)
    
    full_message = None
    for chunk in model.stream(prompt):
        print(chunk.content, end="", flush=True)
        full_message = full_message + chunk if full_message else chunk
    
    print("\n" + "=" * 50)
    return full_message.content

# 使用示例
test_results = """
测试用例总数：50
通过：45
失败：5
失败用例：test_login_001, test_register_003, ...
"""

report = generate_test_report(test_results)