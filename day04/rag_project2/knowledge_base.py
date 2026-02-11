# knowledge_base.py
"""
知识库管理模块
负责文档的加载、切分、向量化和存储到向量数据库
"""
import os
import logging
from typing import Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import (
    PyPDFLoader,
    PyMuPDFLoader,
    UnstructuredMarkdownLoader,
    Docx2txtLoader
)
from dotenv import load_dotenv

load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ========== 配置常量（从环境变量读取） ==========
# 文档保存路径
DOCS_PATH = os.getenv("DOCS_PATH", "docs")

# 向量数据库存储路径
VECTORSTORE_PATH = os.getenv("VECTORSTORE_PATH", "vectorstore")

# Embedding 模型配置
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5")

# Embedding 设备配置
EMBEDDING_DEVICE = os.getenv("EMBEDDING_DEVICE", "cpu")

# 文档切分配置
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "300"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))

# 支持的文档类型和对应的加载器
# PDF 优先使用 PyMuPDFLoader（更稳定），失败时回退到 PyPDFLoader
SUPPORTED_LOADERS = {
    ".pdf": PyMuPDFLoader,  # 改用 PyMuPDFLoader，更稳定
    ".md": UnstructuredMarkdownLoader,
    ".docx": Docx2txtLoader,  # 改用 Docx2txtLoader，更稳定
}

# Embedding 模型单例（避免重复初始化）
_embeddings: Optional[HuggingFaceEmbeddings] = None

def _get_embeddings() -> HuggingFaceEmbeddings:
    """获取 Embedding 模型实例（单例模式）"""
    global _embeddings
    if _embeddings is None:
        try:
            logger.info(f"正在初始化 Embedding 模型: {EMBEDDING_MODEL} (device: {EMBEDDING_DEVICE})")
            _embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={"device": EMBEDDING_DEVICE},
                encode_kwargs={"normalize_embeddings": True}  # 归一化，便于余弦相似度计算
            )
            logger.info("Embedding 模型初始化成功")
        except Exception as e:
            logger.error(f"初始化 Embedding 模型失败: {e}")
            raise
    return _embeddings

def ingest_document(doc_path: str) -> None:
    """
    将文档添加到知识库（向量数据库）
    
    功能流程：
    1. 根据文件类型选择合适的加载器
    2. 加载文档内容
    3. 切分文档为小块
    4. 向量化并存储到向量数据库
    
    Args:
        doc_path: 文档文件路径
    
    Raises:
        ValueError: 不支持的文档类型
        FileNotFoundError: 文档文件不存在
        Exception: 文档处理过程中的其他错误
    """
    logger.info(f"开始处理文档: {doc_path}")
    
    # 检查文件是否存在
    if not os.path.exists(doc_path):
        error_msg = f"文档文件不存在: {doc_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    try:
        # 1. 根据文件扩展名选择加载器
        ext = os.path.splitext(doc_path)[1].lower()
        loader_cls = SUPPORTED_LOADERS.get(ext)
        if not loader_cls:
            error_msg = f"不支持的文档类型: {ext}。支持的类型: {', '.join(SUPPORTED_LOADERS.keys())}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info(f"使用加载器: {loader_cls.__name__} 处理 {ext} 文件")
        
        # 2. 加载文档
        try:
            loader = loader_cls(doc_path)
            docs = loader.load()
            logger.info(f"文档加载成功，共 {len(docs)} 页")
        except Exception as e:
            logger.error(f"文档加载失败: {e}")
            raise Exception(f"文档加载失败: {str(e)}") from e
        
        # 3. 切分文档为小块（chunks）
        logger.info(f"切分文档，chunk_size={CHUNK_SIZE}, chunk_overlap={CHUNK_OVERLAP}")
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,      # 每个块的大小（从环境变量读取）
            chunk_overlap=CHUNK_OVERLAP,  # 块之间的重叠，保持上下文连贯性（从环境变量读取）
            separators=["\n\n", "\n", "。", "！", "？", " ", ""],  
            length_function=len,   
            add_start_index=True
        )
        split_docs = splitter.split_documents(docs)
        logger.info(f"文档切分完成，共 {len(split_docs)} 个文档块")
        
        # 4. 获取 Embedding 模型实例（单例模式，复用模型）
        embeddings = _get_embeddings()
        
        # 5. 加载或创建向量数据库
        try:
            if os.path.exists(VECTORSTORE_PATH):
                # 加载已有向量库并添加新文档（增量更新）
                logger.info("加载已有向量数据库，进行增量更新")
                vectorstore = Chroma(
                    persist_directory=VECTORSTORE_PATH,
                    embedding_function=embeddings
                )
                vectorstore.add_documents(split_docs)
                logger.info(f"成功添加 {len(split_docs)} 个文档块到向量数据库")
            else:
                # 创建新的向量数据库
                logger.info("创建新的向量数据库")
                vectorstore = Chroma.from_documents(
                    documents=split_docs,
                    embedding=embeddings,  # V1.0 使用 embedding 参数
                    persist_directory=VECTORSTORE_PATH
                )
                logger.info(f"向量数据库创建成功，包含 {len(split_docs)} 个文档块")
        except Exception as e:
            logger.error(f"向量数据库操作失败: {e}")
            raise Exception(f"向量数据库操作失败: {str(e)}") from e
        
        logger.info(f"文档处理完成: {doc_path}")
    
    except (ValueError, FileNotFoundError):
        # 重新抛出已知异常
        raise
    except Exception as e:
        logger.error(f"处理文档时发生未知错误: {e}", exc_info=True)
        raise Exception(f"处理文档失败: {str(e)}") from e
    
