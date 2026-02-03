from pydantic import BaseModel, Field
from typing import List
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import json

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")

class TestStep(BaseModel):
    """测试步骤"""
    step_number: int = Field(..., description="步骤序号")
    action: str = Field(..., description="操作描述")
    step_expected: str = Field(..., description="测试步骤期望值")  

class TestCase(BaseModel):
    """测试用例标准定义"""
    case_id: str = Field(..., description="唯一的测试用例编号")
    title: str = Field(..., description="测试标题")
    priority: str = Field(..., description="优先级")
    steps: List[TestStep] = Field(..., description="有序的操作步骤列表")
    expected: str = Field(..., description="预期结果")

class TestCaseList(BaseModel):
    """测试用例列表"""
    test_cases: List[TestCase] = Field(..., description="测试用例列表")

# 添加结构化输出
model_with_structure = model.with_structured_output(TestCaseList)

# 生成测试用例
response = model_with_structure.invoke(
    "请为'用户登录功能'生成三个测试用例，包含正常登录场景和异常登录场景"
)

# 使用生成的测试用例
test_cases = response.test_cases

# 将列表中的每个 Pydantic 对象转换为字典，然后格式化为 JSON
test_cases_dict = [test_case.model_dump() for test_case in test_cases]
print(json.dumps(test_cases_dict, indent=2, ensure_ascii=False))

# 再转换为markdown