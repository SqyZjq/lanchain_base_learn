from pydantic import BaseModel, Field
from typing import List, Literal
from langchain.chat_models import init_chat_model
import json
from dotenv import load_dotenv

load_dotenv()

# 1. 定义结构化模型
class TestCase(BaseModel):
    """测试用例标准定义"""
    case_id: str = Field(..., description="唯一的测试用例编号")
    title: str = Field(..., description="测试标题")
    priority: str = Field(..., description="优先级")
    steps: List[str] = Field(..., description="有序的操作步骤列表")
    expected: str = Field(..., description="预期结果")
    
class TestCaseList(BaseModel):
    """测试用例列表包装类"""
    test_cases: List[TestCase] = Field(..., description="测试用例列表")

# 2. 初始化模型并绑定结构
model = init_chat_model("deepseek-chat", model_provider="deepseek")
model_with_structure = model.with_structured_output(TestCaseList)

# 3. 调用
response = model_with_structure.invoke("为搜索框功能生成三个 P0 级别的异常测试用例")

# response 是 TestCaseList 对象，需要访问 test_cases 属性获取列表
test_cases = response.test_cases

print(test_cases)
# 将列表中的每个 Pydantic 对象转换为字典，然后格式化为 JSON
# 这里需要注意：多条用例数据转换为json的时候需要使用以下的方法
test_cases_dict = [test_case.model_dump() for test_case in test_cases]
print(json.dumps(test_cases_dict, indent=2, ensure_ascii=False))