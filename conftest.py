import pytest


def _playwright_browser_ready():
    """检查 Playwright 浏览器二进制是否可用；不可用则返回 (False, err_str)。"""
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        # 没装 playwright 包本身：交给 pytest 正常报错（这里不兜底）
        return True, ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            browser.close()
        return True, ""
    except Exception as e:
        return False, str(e)


def pytest_collection_modifyitems(config, items):
    """
    解决“playwright 浏览器未安装导致所有用例 EEEE”的问题：
    - 不在 sessionstart 阶段抛 skip（那会导致 INTERNALERROR）
    - 在收集到用例后统一标记 skip，输出会是 SKIPPED
    """
    ok, err = _playwright_browser_ready()
    if ok:
        return

    reason = (
        "Playwright 浏览器未安装或不可用，已跳过本次测试。\n"
        "请先在当前虚拟环境中执行：\n"
        "  python -m playwright install\n"
        "或只装 chromium：\n"
        "  python -m playwright install chromium\n"
        f"\n原始错误：{err}"
    )
    skip_marker = pytest.mark.skip(reason=reason)
    for item in items:
        # 仅跳过依赖 pytest-playwright 的用例（通常会使用 page/context/browser 等 fixture）
        fixturenames = getattr(item, "fixturenames", ()) or ()
        if any(name in fixturenames for name in ("page", "context", "browser", "browser_name")):
            item.add_marker(skip_marker)
