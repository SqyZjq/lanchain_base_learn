from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model("deepseek-chat", model_provider="deepseek")

# 1. 定义结构化模型
class Movie(BaseModel):
    """电影详细信息"""
    title: str = Field(..., description="电影标题")
    year: int = Field(..., description="上映年份")
    director: str = Field(..., description="导演姓名")
    rating: float = Field(..., description="评分（满分10分）")

# 2. 初始化模型并绑定结构
# 使用 include_raw=True 同时获取解析结果和原始消息
model_with_structure = model.with_structured_output(Movie, include_raw=True)

# 3. 调用
response = model_with_structure.invoke("请提供电影《盗梦空间》的详细信息")

print(response)