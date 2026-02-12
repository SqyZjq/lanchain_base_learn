from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal

class BugState(TypedDict):
    bug_description: str
    severity: str
    category: str
    handler: str
    result: str

def classify_bug(state: BugState) -> BugState:
    """分类缺陷"""
    desc = state["bug_description"].lower()
    if "崩溃" in desc or "无法启动" in desc:
        state["severity"] = "critical"
    elif "功能异常" in desc:
        state["severity"] = "high"
    else:
        state["severity"] = "medium"
    return state

def handle_critical(state: BugState) -> BugState:
    """处理严重缺陷"""
    print("🚨 严重缺陷，立即处理...")
    state["handler"] = "高级工程师"
    state["result"] = "已分配给高级工程师紧急处理"
    return state

def handle_high(state: BugState) -> BugState:
    """处理高优先级缺陷"""
    print("⚠️  高优先级缺陷，优先处理...")
    state["handler"] = "测试工程师"
    state["result"] = "已分配给测试工程师处理"
    return state

def handle_medium(state: BugState) -> BugState:
    """处理中优先级缺陷"""
    print("📋 中优先级缺陷，正常处理...")
    state["handler"] = "初级工程师"
    state["result"] = "已分配给初级工程师处理"
    return state

def route_by_severity(state: BugState) -> Literal["critical", "high", "medium"]:
    """根据严重程度路由"""
    return state["severity"]

# 构建工作流
workflow = StateGraph(BugState)
workflow.add_node("classify", classify_bug)
workflow.add_node("critical", handle_critical)
workflow.add_node("high", handle_high)
workflow.add_node("medium", handle_medium)

workflow.set_entry_point("classify")
workflow.add_conditional_edges(
    "classify",
    route_by_severity,
    {
        "critical": "critical",
        "high": "high",
        "medium": "medium"
    }
)

workflow.add_edge("critical", END)
workflow.add_edge("high", END)
workflow.add_edge("medium", END)

app = workflow.compile()

# 打印工作流图
print("\n" + "="*70)
print("📊 工作流图结构")
print("="*70)
graph = app.get_graph()
print(graph.draw_mermaid())
print("\n" + "="*70)

# 测试
bugs = [
    "应用启动时崩溃",
    "登录功能异常，无法登录",
    "界面显示有轻微错位"
]

for bug in bugs:
    result = app.invoke({"bug_description": bug, "severity": "", "category": "", "handler": "", "result": ""})
    print(f"缺陷: {bug}")
    print(f"处理结果: {result['result']}\n")