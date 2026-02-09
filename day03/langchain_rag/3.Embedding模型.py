from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings

# 设置HuggingFace的镜像地址，解决国内访问不了huggingface平台的问题
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

# 1. 加载 PDF 文档
loader = PyMuPDFLoader("docs/example.pdf")
docs = loader.load()

# 2. 使用 RecursiveCharacterTextSplitter 进行分块
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,        
    chunk_overlap=200,      
    separators=["\n\n", "\n", "。", "！", "？", " ", ""],  
    length_function=len,   
    add_start_index=True
)
chunks = text_splitter.split_documents(docs)

# 方式一：使用 OpenAI 嵌入模型（需要设置 OPENAI_API_KEY）
# embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-small"  # V1.0 推荐使用 text-embedding-3-small 或 text-embedding-3-large
# )

# 方式二：使用 HuggingFace 提供的开源嵌入模型（推荐中文场景）
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-zh-v1.5",
    model_kwargs={"device": "cpu"},  # 若有 GPU，改为 "cuda"
    encode_kwargs={"normalize_embeddings": True}  # 推荐开启归一化以便余弦相似度计算
)

# 测试向量化
test_vector = embeddings.embed_query("测试文本")
print(f"向量维度: {len(test_vector)}")
print(f"向量前5个值: {test_vector[:5]}")