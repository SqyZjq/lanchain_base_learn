# test_case_generator.py
"""
测试用例生成助手
功能：根据功能描述自动生成测试用例
"""
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
from datetime import datetime
from typing import List, Dict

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


def batch_generate_test_cases(feature_descriptions: List[str], show_progress: bool = True) -> List[Dict[str, str]]:
    """
    批量生成多个功能的测试用例
    
    Args:
        feature_descriptions: 功能描述列表
        show_progress: 是否显示进度信息
    
    Returns:
        包含功能描述和生成测试用例的字典列表
    """
    results = []
    total = len(feature_descriptions)
    
    for index, feature in enumerate(feature_descriptions, 1):
        if show_progress:
            print(f"[{index}/{total}] 正在生成：{feature[:50]}...")
        
        try:
            test_cases = generate_test_cases(feature)
            results.append({
                "feature": feature,
                "test_cases": test_cases
            })
            
            if show_progress:
                print(f"✅ [{index}/{total}] 生成完成\n")
        except Exception as e:
            print(f"❌ [{index}/{total}] 生成失败：{e}\n")
            results.append({
                "feature": feature,
                "test_cases": f"生成失败：{e}"
            })
    
    return results


def save_test_cases_to_markdown(results: List[Dict[str, str]], output_dir: str = "test_cases", filename: str = None):
    """
    将生成的测试用例保存为 Markdown 文件
    
    Args:
        results: 批量生成的结果列表
        output_dir: 输出目录，默认为 "test_cases"
        filename: 输出文件名，如果为 None 则使用时间戳生成
    """
    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📁 创建输出目录：{output_dir}")
    
    # 生成文件名
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_cases_{timestamp}.md"
    
    filepath = os.path.join(output_dir, filename)
    
    # 构建 Markdown 内容
    markdown_content = f"""# 测试用例文档

> 生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
> 功能数量：{len(results)}

---

"""
    
    for index, result in enumerate(results, 1):
        feature = result["feature"]
        test_cases = result["test_cases"]
        
        markdown_content += f"""## {index}. {feature}

{test_cases}

---

"""
    
    # 写入文件
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown_content)
        print(f"✅ 测试用例已保存到：{filepath}")
        return filepath
    except Exception as e:
        print(f"❌ 保存文件失败：{e}")
        return None

# 主程序
if __name__ == "__main__":
    print("=" * 50)
    print("测试用例生成助手")
    print("=" * 50)
    
    # ========== 基础功能：单个功能生成 ==========
    print("\n【基础功能】单个功能测试用例生成")
    print("-" * 50)
    
    feature = "用户登录功能：支持用户名/密码登录，登录失败3次后锁定账户"
    print(f"\n功能描述：{feature}\n")
    print("生成的测试用例：\n")
    
    test_cases = generate_test_cases(feature)
    print(test_cases)
    
    # ========== 进阶功能：批量生成 ==========
    print("\n\n" + "=" * 50)
    print("【进阶功能】批量生成测试用例")
    print("-" * 50)
    
    features = [
        "用户登录功能：支持用户名/密码登录，登录失败3次后锁定账户",
        "商品搜索功能：支持关键词搜索，支持按价格、销量排序",
        "购物车功能：添加商品、修改数量、删除商品、清空购物车"
    ]
    
    print(f"\n批量生成 {len(features)} 个功能的测试用例...\n")
    batch_results = batch_generate_test_cases(features, show_progress=True)
    
    # ========== 挑战功能：保存为 Markdown ==========
    print("\n" + "=" * 50)
    print("【挑战功能】保存测试用例为 Markdown 文件")
    print("-" * 50)
    
    saved_file = save_test_cases_to_markdown(batch_results, output_dir="test_cases")
    
    if saved_file:
        print(f"\n📄 文件大小：{os.path.getsize(saved_file)} 字节")
        print(f"📂 文件路径：{os.path.abspath(saved_file)}")