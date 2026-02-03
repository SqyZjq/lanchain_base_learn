from pydantic import BaseModel, Field
from typing import List, Literal
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

# 1. 定义结构化模型
class TestCase(BaseModel):
    """测试用例标准定义"""
    case_id: int = Field(..., description="唯一的测试用例编号")
    title: str = Field(..., description="测试标题")
    priority: str = Field(..., description="优先级")
    steps: List[str] = Field(..., description="有序的操作步骤列表")
    expected: str = Field(..., description="预期结果")

# 2. 初始化模型并绑定结构
model= init_chat_model("deepseek-chat", model_provider="deepseek")
model_with_structure = model.with_structured_output(TestCase)
prompt = "为搜索框功能生成个 P0 级别的异常测试用例"
# 3. 调用
result = model_with_structure.invoke(prompt)

# result 直接是一个 TestCase 对象，可以像访问属性一样调用
# print(f"ID: {result.case_id}")
# print(f"步骤数量: {len(result.steps)}")

# 可以转换为 JSON 或保存到数据库
import json
# indent=2 缩进2个空格
test_case_json = result.model_dump_json(indent=2)
# 思路：通过pymysql库连接mysql数据库将这些字段对应的保存到表中
print(test_case_json)