# test_case_generator.py
"""
测试用例生成助手
功能：根据功能描述自动生成测试用例
"""
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

def generate_test_cases(feature_description: str):
    """根据功能描述生成测试用例"""
    
    prompt = f"""你是一名资深的测试工程师，请根据以下功能描述生成测试用例。

            功能描述：
            {feature_description}

            要求：
            1. 生成3-5个测试用例
            2. 每个测试用例包含：测试点、测试步骤、预期结果
            3. 使用 Markdown 格式输出
            4. 考虑正常场景和异常场景
            """
    
    response = model.invoke(prompt)
    return response.content

# 主程序
if __name__ == "__main__":
    print("=" * 50)
    print("测试用例生成助手")
    print("=" * 50)
    
    # 示例：登录功能
    feature = "用户登录功能：支持用户名/密码登录，登录失败3次后锁定账户"
    
    print(f"\n功能描述：{feature}\n")
    print("生成的测试用例：\n")
    
    test_cases = generate_test_cases(feature)
    print(test_cases)

from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain.messages import HumanMessage, SystemMessage

# 加载环境变量
load_dotenv()

# 通过init_chat_model函数初始化DeepSeek模型 
model = init_chat_model("deepseek-chat",model_provider="deepseek")

# 通过定义消息message列表来调用大模型
messages = [
    SystemMessage(content="你叫小智，是一名助人为乐的助手。"),
    HumanMessage(content="你好，好久不见，请介绍下你自己。"),
]
# 调用大模型进行对话
response = model.invoke(messages)
# 获取大模型的响应内容
print(response.content)
# 获取此次对话消耗的token量（输入token、输出token、总共的token）
print(f"输入token: {response.usage_metadata['input_tokens']}")
print(f"输出token: {response.usage_metadata['output_tokens']}")
print(f"总共的token: {response.usage_metadata['total_tokens']}")    