# rag_service.py
"""
RAG 问答服务模块
负责从知识库检索相关文档，并生成答案
"""
import os
import logging
from typing import Tuple, Union, Generator, List
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ========== 配置常量（从环境变量读取） ==========
# 向量数据库存储路径（与 knowledge_base.py 保持一致）
VECTORSTORE_PATH = os.getenv("VECTORSTORE_PATH", "vectorstore")

# Embedding 模型（与 knowledge_base.py 保持一致）
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5")

# Embedding 设备配置
EMBEDDING_DEVICE = os.getenv("EMBEDDING_DEVICE", "cpu")

# LLM 模型配置
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "deepseek")

# RAG 检索配置
DEFAULT_TOP_K = int(os.getenv("DEFAULT_TOP_K", "3"))

def _load_vectorstore():
    """加载向量数据库（内部函数）"""
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": EMBEDDING_DEVICE}  # 从环境变量读取设备配置
    )
    return Chroma(
        persist_directory=VECTORSTORE_PATH,
        embedding_function=embeddings
    )

# 在模块级别加载向量库，只需加载一次（延迟加载）
_vectorstore = None
# LLM 模型单例（避免重复初始化）
_model = None

def _get_vectorstore():
    """获取向量数据库实例（单例模式）"""
    global _vectorstore
    if _vectorstore is None:
        try:
            logger.info("正在加载向量数据库...")
            _vectorstore = _load_vectorstore()
            logger.info("向量数据库加载成功")
        except Exception as e:
            logger.error(f"加载向量数据库失败: {e}")
            raise
    return _vectorstore

def _get_model():
    """获取 LLM 模型实例（单例模式）"""
    global _model
    if _model is None:
        try:
            logger.info(f"正在初始化 LLM 模型: {LLM_MODEL} (provider: {LLM_PROVIDER})")
            _model = init_chat_model(LLM_MODEL, model_provider=LLM_PROVIDER)
            logger.info("LLM 模型初始化成功")
        except Exception as e:
            logger.error(f"初始化 LLM 模型失败: {e}")
            raise
    return _model

def _extract_sources(docs: List[Document]) -> List[str]:
    """
    从文档列表中提取来源信息
    
    Args:
        docs: Document 对象列表
    
    Returns:
        list: 去重后的来源列表
    """
    sources = []
    for doc in docs:
        meta = doc.metadata
        # 提取文档名称（只显示文件名，不显示完整路径）
        source_file = meta.get('source', '未知文档')
        if isinstance(source_file, str):
            # 只显示文件名
            source_file = os.path.basename(source_file)
        
        # 提取页码信息（PyMuPDFLoader 返回的页码是 0-based，需要 +1）
        page_info = ""
        if "page" in meta:
            page_num = meta['page']
            # 如果是数字类型，转换为 1-based（从 1 开始）
            if isinstance(page_num, (int, float)):
                page_info = f" (页码: {int(page_num) + 1})"
            else:
                page_info = f" (页码: {page_num})"
        elif "page_number" in meta:
            # 有些加载器使用 page_number 字段
            page_num = meta['page_number']
            if isinstance(page_num, (int, float)):
                page_info = f" (页码: {int(page_num) + 1})"
            else:
                page_info = f" (页码: {page_num})"
        
        src = f"{source_file}{page_info}"
        sources.append(src)
    
    # 去重但保持顺序
    seen = set()
    unique_sources = []
    for src in sources:
        if src not in seen:
            seen.add(src)
            unique_sources.append(src)
    
    return unique_sources

def _format_context(docs: List[Document]) -> str:
    """
    将检索到的文档列表格式化为上下文字符串
    
    Args:
        docs: Document 对象列表
    
    Returns:
        str: 格式化后的上下文字符串
    """
    context_parts = []
    for i, doc in enumerate(docs):
        meta = doc.metadata
        source = meta.get('source', '未知')
        # 只显示文件名
        if isinstance(source, str):
            source = os.path.basename(source)
        
        # 添加页码信息
        page_info = ""
        if "page" in meta:
            page_num = meta['page']
            if isinstance(page_num, (int, float)):
                page_info = f" (页码: {int(page_num) + 1})"
            else:
                page_info = f" (页码: {page_num})"
        elif "page_number" in meta:
            page_num = meta['page_number']
            if isinstance(page_num, (int, float)):
                page_info = f" (页码: {int(page_num) + 1})"
            else:
                page_info = f" (页码: {page_num})"
        
        context_parts.append(
            f"【文档片段 {i+1}】\n{doc.page_content}\n来源: {source}{page_info}"
        )
    
    return "\n\n".join(context_parts)

def query(question: str, top_k: int = None, stream: bool = False) -> Tuple[Union[str, Generator[str, None, None]], List[str]]:
    """
    查询知识库并生成答案（RAG 核心功能）
    
    功能流程：
    1. 从向量数据库检索相关文档
    2. 格式化文档为上下文
    3. 构建 Prompt 并调用大模型生成答案
    4. 返回答案和来源信息
    
    Args:
        question: 用户问题
        top_k: 检索文档数量（默认从环境变量读取，或使用 DEFAULT_TOP_K）
        stream: 是否流式输出（默认 False）
    
    Returns:
        tuple: (answer, sources)
            - answer: 生成的答案（str 或 generator）
            - sources: 来源文档列表
    
    Raises:
        ValueError: 输入问题为空或无效
        Exception: 检索或生成过程中的错误
    """
    # 输入验证
    if not question or not question.strip():
        raise ValueError("问题不能为空")
    
    question = question.strip()
    if len(question) > 2000:
        logger.warning(f"问题长度过长: {len(question)} 字符，将截断")
        question = question[:2000]
    
    logger.info(f"收到查询请求: {question[:50]}...")
    
    try:
        # 使用环境变量中的默认值或传入的参数
        if top_k is None:
            top_k = DEFAULT_TOP_K
        
        # 1. 获取向量数据库并创建检索器
        vectorstore = _get_vectorstore()
        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": top_k}
        )
        
        # 2. 检索相关文档
        logger.debug(f"检索相关文档，top_k={top_k}")
        docs = retriever.invoke(question)
        if not docs:
            logger.warning("未检索到相关文档")
            return "未找到知识库内容，请尝试其他问题。", []
        
        sources = _extract_sources(docs)
        logger.info(f"检索到 {len(docs)} 个相关文档片段")
        
        # 3. 格式化文档内容为上下文
        context = _format_context(docs)
        
        # 4. 创建 Prompt 模板（V1.0 推荐使用 from_messages）
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", "你是一个专业的中文技术问答助手，善于结合知识库内容回答用户问题。"),
            ("user", """请根据以下知识库内容回答用户问题。

# 用户问题
{question}

# 相关知识库内容
{context}

请基于上面的知识库内容准确、简洁地用中文回答用户的问题。
- 如果内容涉及操作，请分点说明；
- 如果找不到相关信息，请直接回复："未找到知识库内容"；
- 不要编造知识，不要凭空猜测。""")
        ])
        
        # 5. 格式化消息（V1.0 方式）
        messages = prompt_template.format_messages(
            question=question,
            context=context
        )
        
        # 6. 获取模型实例（单例模式，避免重复初始化）
        model = _get_model()
        
        # 7. 调用模型生成答案（V1.0 推荐方式：不使用 chain）
        if stream:
            # 流式输出
            def stream_generator():
                try:
                    for chunk in model.stream(messages):
                        # 安全地获取内容
                        if hasattr(chunk, 'content') and chunk.content:
                            yield chunk.content
                        elif isinstance(chunk, str):
                            yield chunk
                        # 忽略其他类型的 chunk（如工具调用等）
                except Exception as e:
                    logger.error(f"流式输出错误: {e}")
                    yield f"\n\n[错误: {str(e)}]"
            
            return stream_generator(), sources
        else:
            # 非流式输出
            try:
                response = model.invoke(messages)
                answer = response.content if hasattr(response, 'content') else str(response)
                logger.info("答案生成成功")
                return answer, sources
            except Exception as e:
                logger.error(f"生成答案失败: {e}")
                raise
    
    except ValueError as e:
        logger.error(f"输入验证错误: {e}")
        raise
    except Exception as e:
        logger.error(f"查询过程发生错误: {e}", exc_info=True)
        raise Exception(f"查询失败: {str(e)}") from e
