# test_mcp_server.py
from fastmcp import FastMCP
from typing import List, Dict, Optional

# 创建 FastMCP 实例
mcp = FastMCP("TestTools")

# 模拟测试数据
test_cases = [
    {"id": "TC001", "name": "用户登录测试", "status": "passed", "duration": 1.2},
    {"id": "TC002", "name": "商品搜索测试", "status": "failed", "duration": 2.5},
    {"id": "TC003", "name": "购物车添加测试", "status": "passed", "duration": 0.8},
]

# 定义工具：查询测试用例
@mcp.tool()
def get_test_case(test_id: str) -> Dict:
    """根据测试用例 ID 查询测试用例详情
    
    Args:
        test_id: 测试用例 ID，如 "TC001"
    
    Returns:
        测试用例详情，包含 ID、名称、状态、耗时等信息
    """
    for case in test_cases:
        if case["id"] == test_id:
            return case
    return {"error": f"未找到测试用例 {test_id}"}

# 定义工具：列出测试用例
@mcp.tool()
def list_test_cases(status: Optional[str] = None) -> List[Dict]:
    """列出所有测试用例，可按状态筛选
    
    Args:
        status: 可选，筛选状态（"passed" 或 "failed"）
    
    Returns:
        测试用例列表
    """
    if status:
        return [case for case in test_cases if case["status"] == status]
    return test_cases

# 定义工具：获取测试统计
@mcp.tool()
def get_test_statistics() -> Dict:
    """获取测试统计信息
    
    Returns:
        包含总用例数、通过数、失败数、通过率等统计信息
    """
    total = len(test_cases)
    passed = len([c for c in test_cases if c["status"] == "passed"])
    failed = total - passed
    pass_rate = (passed / total * 100) if total > 0 else 0
    
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": f"{pass_rate:.2f}%"
    }

if __name__ == "__main__":
    print("启动测试工具 MCP 服务器...")
    mcp.run(transport="stdio")