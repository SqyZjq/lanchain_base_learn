from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 通过init_chat_model函数初始化DeepSeek模型 
model = init_chat_model("deepseek-chat",model_provider="deepseek")

# 1、定义提示词模板  ~ 类似于测试用例模板
# 写法一：用元组的方式定义提示词模板
# prompt_template = ChatPromptTemplate.from_messages([
#     # 这里的system和user是消息的角色定义
#     ("system", "你是一名资深的测试工程师。"),
#     ("user", "请为{user_name}设计{test_feature}功能的测试用例，要求包含{test_scenario}测试用例。")
# ])

# 写法二：用消息对象的方式定义提示词模板
# 注意：如果消息内容包含模板变量，需要使用元组方式或 HumanMessagePromptTemplate
# 方式1：使用元组（推荐，变量会自动替换）
prompt_template = ChatPromptTemplate.from_messages([
    ("system", "你是一名资深的测试工程师。"),
    ("human", "请为{user_name}设计{test_feature}功能的测试用例，要求包含{test_scenario}测试用例。")
])

# 方式2：使用 HumanMessagePromptTemplate（如果必须使用消息对象）
# from langchain_core.prompts import HumanMessagePromptTemplate, SystemMessagePromptTemplate
# prompt_template = ChatPromptTemplate.from_messages([
#     SystemMessagePromptTemplate.from_template("你是一名资深的测试工程师。"),
#     HumanMessagePromptTemplate.from_template("请为{user_name}设计{test_feature}功能的测试用例，要求包含{test_scenario}测试用例。")
# ])

# 2、通过提示词模板得到具体的消息内容（传递变量值）
messages = prompt_template.format_messages(
    user_name="李四",
    test_feature="用户登录",
    test_scenario="正常场景和异常场景以及安全测试场景"
)

# from_template 创建单条消息（只需要填写用户输入的内容）
# 创建单条消息模板
# messages = ChatPromptTemplate.from_template(
#     "请为{feature}功能设计{count}个测试用例，要求包含正常场景和异常场景。"
# )

# # 格式化消息
# messages = prompt_template.format_messages(
#     feature="用户登录",
#     count=3
# )

# 3、调用大模型进行对话
response = model.invoke(messages)

# 获取大模型的响应内容
print(response.content)