"""
实战项目：测试用例生成工作流（LangChain 1.0 + LangGraph）

功能：
- 智能需求分析
- 自动生成测试用例
- 质量评估
- 人工审核
- 迭代优化
"""

import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from typing import TypedDict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import json
import sqlite3

load_dotenv()

# ==================== 数据模型 ====================

class TestCase(BaseModel):
    """测试用例"""
    test_case_id: str = Field(description="测试用例ID，例如 TC_Login_001")
    title: str = Field(description="测试用例标题")
    priority: str = Field(description="优先级，例如 High, Medium, Low")
    preconditions: str = Field(description="前置条件")
    steps: List[str] = Field(description="测试步骤列表")
    expected_result: str = Field(description="预期结果")

class RequirementAnalysis(BaseModel):
    """需求分析结果"""
    requirement_summary: str = Field(description="需求摘要")
    key_features: List[str] = Field(description="关键功能点")
    test_scenarios: List[str] = Field(description="测试场景")
    priority_areas: List[str] = Field(description="重点测试区域")

class QualityScore(BaseModel):
    """质量评分"""
    coverage: float = Field(description="覆盖率 0-1", ge=0, le=1)
    completeness: int = Field(description="完整性 1-10", ge=1, le=10)
    clarity: int = Field(description="清晰度 1-10", ge=1, le=10)
    overall: int = Field(description="总分 1-10", ge=1, le=10)
    feedback: str = Field(description="改进建议")

class TestCaseList(BaseModel):
    """测试用例列表包装模型"""
    test_cases: List[TestCase] = Field(description="测试用例列表")

# ==================== 状态定义 ====================

class TestCaseGenerationState(TypedDict):
    requirement: str                          # 需求描述
    analysis: Optional[RequirementAnalysis]   # 需求分析结果
    test_cases: List[TestCase]                # 生成的测试用例
    quality_score: Optional[QualityScore]     # 质量评分
    revision_count: int                       # 修订次数
    approved: bool                            # 是否批准
    human_feedback: str                       # 人工反馈
    output_file: str                          # 输出文件路径

# ==================== 工作流节点 ====================

def create_model():
    """创建模型"""
    # 检查 API Key 是否存在
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError(
            "未找到 DEEPSEEK_API_KEY 环境变量。\n"
            "请执行以下步骤：\n"
            "1. 在项目根目录创建 .env 文件\n"
            "2. 在 .env 文件中添加：DEEPSEEK_API_KEY=your_api_key_here\n"
            "3. 访问 https://platform.deepseek.com/ 获取 API Key"
        )
    
    return init_chat_model(
        "deepseek-chat",
        model_provider="deepseek"
    )

def analyze_requirement(state: TestCaseGenerationState) -> TestCaseGenerationState:
    """分析需求"""
    print(f"\n📋 分析需求: {state['requirement']}")

    model = create_model()
    structured_model = model.with_structured_output(RequirementAnalysis)

    prompt = f"""请分析以下测试需求：

需求描述：{state['requirement']}

请提供：
1. 需求摘要（2-3句话）
2. 关键功能点（3-5个）
3. 测试场景（3-5个）
4. 重点测试区域（2-3个）

确保分析全面、准确。
"""

    try:
        analysis = structured_model.invoke(prompt)
        
        # 检查结果是否为 None
        if analysis is None:
            raise ValueError("模型返回 None，无法分析需求")
        
        state["analysis"] = analysis
        print(f"✅ 需求分析完成")
        print(f"   关键功能点: {len(analysis.key_features)} 个")
        print(f"   测试场景: {len(analysis.test_scenarios)} 个")
        
    except Exception as e:
        print(f"❌ 需求分析时发生错误: {e}")
        raise  # 重新抛出异常，因为需求分析是核心功能，失败应该停止流程

    return state

def generate_test_cases(state: TestCaseGenerationState) -> TestCaseGenerationState:
    """生成测试用例"""
    print(f"\n✍️  生成测试用例...")

    model = create_model()
    # 使用包装模型，因为 with_structured_output 需要 Pydantic 模型，不能直接使用 List
    structured_model = model.with_structured_output(TestCaseList)
    analysis = state["analysis"]

    prompt = f"""请根据以下需求分析生成详细的测试用例：

需求摘要：{analysis.requirement_summary}

关键功能点：
{chr(10).join([f'- {feature}' for feature in analysis.key_features])}

测试场景：
{chr(10).join([f'- {scenario}' for scenario in analysis.test_scenarios])}

要求：
1. 为每个测试场景生成至少 2-3 个测试用例
2. 测试用例要包含：ID、标题、优先级、前置条件、测试步骤、预期结果
3. 优先级要合理分配（High/Medium/Low）
4. 测试步骤要详细、可执行
5. 预期结果要明确、可验证

请生成测试用例列表。
"""

    try:
        result = structured_model.invoke(prompt)
        
        # 检查结果是否为 None
        if result is None:
            raise ValueError("模型返回 None，无法生成测试用例")
        
        # 从包装模型中提取测试用例列表
        test_cases = result.test_cases
        
        # 检查测试用例列表是否为空
        if not test_cases:
            raise ValueError("生成的测试用例列表为空")
        
        state["test_cases"] = test_cases
        print(f"✅ 测试用例生成完成（共 {len(test_cases)} 个）")
        
    except Exception as e:
        print(f"❌ 生成测试用例时发生错误: {e}")
        raise  # 重新抛出异常，因为生成测试用例是核心功能，失败应该停止流程

    return state

def evaluate_quality(state: TestCaseGenerationState) -> TestCaseGenerationState:
    """评估测试用例质量"""
    print(f"\n📊 评估测试用例质量...")

    model = create_model()
    structured_model = model.with_structured_output(QualityScore)

    test_cases_str = "\n\n".join([
        f"用例 {i+1}: {tc.title} (优先级: {tc.priority})"
        for i, tc in enumerate(state["test_cases"])
    ])

    prompt = f"""请评估以下测试用例的质量：

需求：{state['requirement']}

生成的测试用例：
{test_cases_str}

评估维度：
1. 覆盖率（0-1）：是否覆盖了所有关键功能点和测试场景
2. 完整性（1-10）：测试用例是否完整，包含必要信息
3. 清晰度（1-10）：测试步骤和预期结果是否清晰
4. 总分（1-10）：综合评分

请提供具体的改进建议。
"""

    try:
        score = structured_model.invoke(prompt)
        
        # 检查结果是否为 None
        if score is None:
            raise ValueError("模型返回 None，无法评估质量")
        
        state["quality_score"] = score
        print(f"✅ 质量评估完成")
        print(f"   总分: {score.overall}/10")
        print(f"   覆盖率: {score.coverage:.1%}")
        print(f"   完整性: {score.completeness}/10")
        print(f"   清晰度: {score.clarity}/10")
        
    except Exception as e:
        print(f"❌ 质量评估时发生错误: {e}")
        raise  # 重新抛出异常，因为质量评估是核心功能，失败应该停止流程

    return state

def human_review_node(state: TestCaseGenerationState) -> TestCaseGenerationState:
    """人工审核"""
    print(f"\n" + "="*70)
    print("👤 人工审核")
    print("="*70)

    print(f"\n需求: {state['requirement']}")
    print(f"质量评分: {state['quality_score'].overall}/10")
    print(f"测试用例数: {len(state['test_cases'])}")
    
    print(f"\n测试用例预览:")
    for i, tc in enumerate(state["test_cases"][:3], 1):
        print(f"\n{i}. {tc.test_case_id}: {tc.title}")
        print(f"   优先级: {tc.priority}")
        print(f"   步骤数: {len(tc.steps)}")
    
    if len(state["test_cases"]) > 3:
        print(f"\n... 还有 {len(state['test_cases']) - 3} 个测试用例")

    print(f"\n自动评估建议:")
    print(state['quality_score'].feedback)

    print(f"\n请审核:")
    print("1. 批准（输入 'y'）")
    print("2. 需要修订（输入 'n'）")
    print("3. 自动批准（输入 'auto'）")

    choice = input("\n您的决定: ").strip().lower()

    if choice == 'y' or choice == 'auto':
        state["approved"] = True
        state["human_feedback"] = ""
        print("✅ 已批准")
    else:
        state["approved"] = False
        state["human_feedback"] = input("\n请提供修改意见: ")
        print(f"📝 反馈已记录")

    return state

def revise_test_cases(state: TestCaseGenerationState) -> TestCaseGenerationState:
    """修订测试用例"""
    print(f"\n🔧 根据反馈修订测试用例...")
    print(f"   反馈: {state['human_feedback']}")

    model = create_model()
    # 使用包装模型
    structured_model = model.with_structured_output(TestCaseList)

    existing_cases = "\n\n".join([
        f"{tc.test_case_id}: {tc.title}"
        for tc in state["test_cases"]
    ])

    prompt = f"""请根据以下反馈修订测试用例：

原始需求：{state['requirement']}

现有测试用例：
{existing_cases}

修改意见：
{state['human_feedback']}

要求：
1. 针对性改进现有测试用例
2. 如有必要，添加新的测试用例
3. 确保所有测试用例符合要求
4. 必须返回完整的测试用例列表，包含所有字段（test_case_id, title, priority, preconditions, steps, expected_result）

修订后的测试用例列表：
"""

    try:
        result = structured_model.invoke(prompt)
        
        # 检查结果是否为 None
        if result is None:
            print("⚠️  警告：模型返回 None，保留原有测试用例")
            state["revision_count"] += 1
            return state
        
        # 从包装模型中提取测试用例列表
        revised_cases = result.test_cases
        
        # 检查测试用例列表是否为空
        if not revised_cases:
            print("⚠️  警告：修订后的测试用例列表为空，保留原有测试用例")
            state["revision_count"] += 1
            return state
        
        state["test_cases"] = revised_cases
        state["revision_count"] += 1

        print(f"✅ 修订完成（第 {state['revision_count']} 次）")
        print(f"   当前测试用例数: {len(revised_cases)}")
        
    except Exception as e:
        print(f"❌ 修订过程中发生错误: {e}")
        print("⚠️  保留原有测试用例，继续执行")
        state["revision_count"] += 1
        # 保留原有测试用例，不进行修改

    return state

def save_test_cases(state: TestCaseGenerationState) -> TestCaseGenerationState:
    """保存测试用例"""
    print(f"\n💾 保存测试用例...")

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"test_cases_{timestamp}.json"
    state["output_file"] = filename

    # 转换为字典格式
    test_cases_dict = [tc.model_dump() for tc in state["test_cases"]]

    # 保存测试用例
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(test_cases_dict, f, ensure_ascii=False, indent=2)

    # 保存元数据
    metadata = {
        "requirement": state["requirement"],
        "test_case_count": len(state["test_cases"]),
        "quality_score": state["quality_score"].model_dump() if state["quality_score"] else None,
        "revision_count": state["revision_count"],
        "approved": state["approved"],
        "generated_at": datetime.now().isoformat()
    }

    meta_filename = filename.replace('.json', '_meta.json')
    with open(meta_filename, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"✅ 测试用例已保存")
    print(f"   文件: {filename}")
    print(f"   元数据: {meta_filename}")

    return state

# ==================== 路由函数 ====================

def check_quality(state: TestCaseGenerationState) -> str:
    """检查质量是否达标"""
    score = state["quality_score"].overall

    if score >= 8:
        print("🌟 质量优秀，进入审核")
        return "review"
    elif state["revision_count"] >= 2:
        print("⚠️  已达最大修订次数，进入审核")
        return "review"
    else:
        print("📝 质量需改进，自动修订")
        # 使用质量评估的反馈作为修订意见
        state["human_feedback"] = state["quality_score"].feedback
        return "revise"

def check_approval(state: TestCaseGenerationState) -> str:
    """检查是否批准"""
    return "save" if state["approved"] else "revise"

# ==================== 构建工作流 ====================

def create_test_case_workflow():
    """创建测试用例生成工作流"""

    workflow = StateGraph(TestCaseGenerationState)

    # 添加节点
    workflow.add_node("analyze", analyze_requirement)
    workflow.add_node("generate", generate_test_cases)
    workflow.add_node("evaluate", evaluate_quality)
    workflow.add_node("review", human_review_node)
    workflow.add_node("revise", revise_test_cases)
    workflow.add_node("save", save_test_cases)

    # 设置入口
    workflow.set_entry_point("analyze")

    # 添加边
    workflow.add_edge("analyze", "generate")
    workflow.add_edge("generate", "evaluate")

    # 质量检查的条件分支
    workflow.add_conditional_edges(
        "evaluate",
        check_quality,
        {
            "review": "review",
            "revise": "revise"
        }
    )

    # 人工审核的条件分支
    workflow.add_conditional_edges(
        "review",
        check_approval,
        {
            "save": "save",
            "revise": "revise"
        }
    )

    # 修订后重新评估
    workflow.add_edge("revise", "evaluate")

    # 保存后结束
    workflow.add_edge("save", END)

    return workflow  # 返回未编译的 workflow，在 main 中编译时传入 checkpointer

# ==================== 主程序 ====================

def main():
    """主程序"""
    print("="*70)
    print("📝 测试用例生成工作流（LangChain 1.0 + LangGraph）")
    print("="*70)

    # 创建工作流
    workflow = create_test_case_workflow()

    # 使用持久化（可选）
    conn = sqlite3.connect("test_case_workflow.db", check_same_thread=False)
    checkpointer = SqliteSaver(conn)
    checkpointer.setup()  # 初始化数据库表
    
    # 编译工作流并传入 checkpointer
    app = workflow.compile(checkpointer=checkpointer)

    # 打印工作流图
    print("\n" + "="*70)
    print("📊 工作流图结构")
    print("="*70)
    graph = app.get_graph()
    print(graph.draw_mermaid())
    print("\n" + "="*70)
    
    # 输入需求
    requirements = [
        "用户登录功能：支持用户名密码登录，包含记住密码、忘记密码功能",
        "购物车功能：支持添加商品、删除商品、修改数量、结算"
    ]

    for requirement in requirements:
        print(f"\n\n" + "="*70)
        print(f"🎯 开始生成测试用例: {requirement}")
        print("="*70)

        # 初始化状态
        initial_state = {
            "requirement": requirement,
            "analysis": None,
            "test_cases": [],
            "quality_score": None,
            "revision_count": 0,
            "approved": False,
            "human_feedback": "",
            "output_file": ""
        }

        # 执行工作流
        config = {"configurable": {"thread_id": f"req_{datetime.now().strftime('%Y%m%d_%H%M%S')}"}}
        result = app.invoke(initial_state, config)

        print(f"\n\n" + "="*70)
        print("✅ 测试用例生成完成！")
        print("="*70)
        print(f"需求: {result['requirement']}")
        print(f"测试用例数: {len(result['test_cases'])}")
        print(f"质量评分: {result['quality_score'].overall}/10")
        print(f"修订次数: {result['revision_count']}")
        print(f"状态: {'已保存' if result['approved'] else '待处理'}")
        print(f"输出文件: {result['output_file']}")

        input("\n按 Enter 继续下一个需求...")

if __name__ == "__main__":
    main()