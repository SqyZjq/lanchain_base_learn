import os
from pathlib import Path
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch 
from dotenv import load_dotenv

# 无论从哪个目录运行，都确保加载到项目根目录的 .env
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)


def _read_env_value(env_path: Path, key: str):
    """简单兜底解析 .env，避免某些环境下 load_dotenv 未生效。"""
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    except FileNotFoundError:
        return None
    except Exception:
        # 兜底：例如权限/编码等异常
        return None
    return None


def _env_has_key(env_path: Path, key: str) -> bool:
    try:
        text = env_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return False
    return f"{key}=" in text

# 初始化模型
model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 设置 Tavily API Key（从环境变量读取，或直接设置）
# 注册地址：https://tavily.com/

tavily_api_key = os.getenv("TAVILY_API_KEY")
if not tavily_api_key:
    tavily_api_key = _read_env_value(ENV_PATH, "TAVILY_API_KEY")

if not tavily_api_key:
    # 仅在缺 key 时打印诊断信息（不泄露密钥）
    print(f"[debug] __file__={Path(__file__).resolve()}")
    print(f"[debug] PROJECT_ROOT={PROJECT_ROOT}")
    print(f"[debug] ENV_PATH={ENV_PATH} exists={ENV_PATH.exists()} has_TAVILY={_env_has_key(ENV_PATH, 'TAVILY_API_KEY')}")
    print(f"[debug] os.getenv('TAVILY_API_KEY')={repr(os.getenv('TAVILY_API_KEY'))}")
    raise RuntimeError(
        "未找到 TAVILY_API_KEY。请在项目根目录 .env 中配置，或在环境变量中导出后再运行。"
    )

os.environ["TAVILY_API_KEY"] = tavily_api_key

# 创建搜索工具
search_tool = TavilySearch(
    tavily_api_key=tavily_api_key,
    max_results=3,  # 返回最多3个搜索结果
    search_depth="advanced"  # 搜索深度：basic 或 advanced
)

# 创建 Agent
agent = create_agent(
    model=model,
    tools=[search_tool],
    system_prompt="你是一个有用的助手，可以帮助用户搜索最新信息。"
)

# 执行
result = agent.invoke({
    "messages": [{"role": "user", "content": "2025年诺贝尔物理学奖得主是谁？"}]
})

print(result["messages"][-1].content)