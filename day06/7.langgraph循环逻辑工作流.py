from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class TestCaseOptimizationState(TypedDict):
    requirement: str
    test_cases: list
    coverage: float
    iteration: int
    max_iterations: int
    is_sufficient: bool

def generate_test_cases(state: TestCaseOptimizationState) -> TestCaseOptimizationState:
    """生成测试用例"""
    print(f"✍️  生成测试用例（第 {state['iteration']} 次）...")
    # 模拟：每次迭代增加用例数量
    state["test_cases"] = [f"TC_{i:03d}" for i in range(1, state["iteration"] * 3 + 1)]
    return state

def evaluate_coverage(state: TestCaseOptimizationState) -> TestCaseOptimizationState:
    """评估覆盖率"""
    print(f"📊 评估覆盖率...")
    # 模拟：覆盖率随迭代次数增加
    state["coverage"] = min(0.5 + state["iteration"] * 0.15, 1.0)
    state["is_sufficient"] = state["coverage"] >= 0.8
    return state

def improve_test_cases(state: TestCaseOptimizationState) -> TestCaseOptimizationState:
    """改进测试用例"""
    print(f"🔧 改进测试用例...")
    state["iteration"] += 1
    return state

def should_continue(state: TestCaseOptimizationState) -> str:
    """判断是否继续"""
    if state["is_sufficient"]:
        print(f"✨ 覆盖率已达标: {state['coverage']:.1%}")
        return "end"
    elif state["iteration"] >= state["max_iterations"]:
        print(f"⚠️  达到最大迭代次数，当前覆盖率: {state['coverage']:.1%}")
        return "end"
    else:
        print(f"🔄 覆盖率不足，继续优化（当前: {state['coverage']:.1%}）")
        return "continue"

# 构建工作流
workflow = StateGraph(TestCaseOptimizationState)
workflow.add_node("generate", generate_test_cases)
workflow.add_node("evaluate", evaluate_coverage)
workflow.add_node("improve", improve_test_cases)

workflow.set_entry_point("generate")
workflow.add_edge("generate", "evaluate")
workflow.add_conditional_edges(
    "evaluate",
    should_continue,
    {
        "continue": "improve",
        "end": END
    }
)
workflow.add_edge("improve", "generate")

app = workflow.compile()

# 打印工作流图
print("\n" + "="*70)
print("📊 工作流图结构")
print("="*70)
graph = app.get_graph()
print(graph.draw_mermaid())
print("\n" + "="*70)

result = app.invoke({
    "requirement": "用户登录功能",
    "test_cases": [],
    "coverage": 0.0,
    "iteration": 1,
    "max_iterations": 5,
    "is_sufficient": False
})

print(f"\n最终测试用例数: {len(result['test_cases'])}")
print(f"最终覆盖率: {result['coverage']:.1%}")
print(f"总迭代次数: {result['iteration']}")