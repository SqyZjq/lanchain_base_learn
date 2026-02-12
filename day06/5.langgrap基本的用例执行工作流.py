from langgraph.graph import StateGraph, END
from typing import TypedDict

class TestCaseState(TypedDict):
    requirement: str           # 需求描述
    analysis: str             # 需求分析结果
    test_cases: list          # 生成的测试用例
    final_report: str         # 最终报告

def analyze_requirement(state: TestCaseState) -> TestCaseState:
    """分析需求"""
    print("📋 分析需求...")
    state["analysis"] = f"需求分析: {state['requirement']}"
    return state

def generate_test_cases(state: TestCaseState) -> TestCaseState:
    """生成测试用例"""
    print("✍️  生成测试用例...")
    state["test_cases"] = ["TC_001", "TC_002", "TC_003"]
    return state

def generate_report(state: TestCaseState) -> TestCaseState:
    """生成报告"""
    print("📊 生成报告...")
    state["final_report"] = f"测试用例报告: {len(state['test_cases'])} 个用例"
    return state

# 构建工作流
workflow = StateGraph(TestCaseState)
workflow.add_node("analyze", analyze_requirement)
workflow.add_node("generate", generate_test_cases)
workflow.add_node("report", generate_report)

workflow.set_entry_point("analyze")
workflow.add_edge("analyze", "generate")
workflow.add_edge("generate", "report")
workflow.add_edge("report", END)

app = workflow.compile()

# 打印工作流图
print("\n" + "="*70)
print("📊 工作流图结构")
print("="*70)
graph = app.get_graph()
print(graph.draw_mermaid())
print("\n" + "="*70)


result = app.invoke({"requirement": "用户登录功能"})
print(result["final_report"])