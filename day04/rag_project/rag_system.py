# rag_system.py
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os

load_dotenv()

# ========== 索引阶段（Indexing）- 只需运行一次 ==========
def build_knowledge_base(pdf_path: str, persist_dir: str = "./chroma_store"):
    """构建知识库：加载文档 ➝ 切分 ➝ 向量化 ➝ 存储"""
    
    print("=" * 60)
    print("开始构建知识库...")
    print("=" * 60)
    
    # 1. 加载 PDF 文档
    print("\n步骤1: 加载文档...")
    loader = PyMuPDFLoader(pdf_path)
    docs = loader.load()
    print(f"✅ 加载完成，共 {len(docs)} 页")
    
    # 2. 文本分块
    print("\n步骤2: 切分文档...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,        
        chunk_overlap=200,      
        separators=["\n\n", "\n", "。", "！", "？", " ", ""],  
        length_function=len,   
        add_start_index=True
    )
    chunks = text_splitter.split_documents(docs)
    print(f"✅ 切分完成，共 {len(chunks)} 个块")
    
    # 3. 嵌入模型
    print("\n步骤3: 初始化嵌入模型...")
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-small-zh-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    print("✅ 嵌入模型初始化完成")
    
    # 4. 构建向量数据库
    print("\n步骤4: 构建向量数据库...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    print(f"✅ 向量数据库构建完成，保存到 {persist_dir}")
    
    return vectorstore

# ========== 检索和生成阶段（Retrieval & Generation）==========
def init_rag_system(persist_dir: str = "./chroma_store"):
    """初始化 RAG 系统：加载向量库 ➝ 创建检索器 ➝ 初始化模型"""
    
    # 1. 加载嵌入模型
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-small-zh-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    
    # 2. 加载向量数据库
    # 注意：加载已有向量库时使用 embedding_function，创建新库时使用 embedding
    vectorstore = Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings  # 加载已有向量库时使用 embedding_function
    )
    
    # 3. 创建检索器
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}  # 返回 Top-3 相关文档
    )
    
    # 4. 初始化 LLM
    model = init_chat_model("deepseek-chat", model_provider="deepseek")
    
    # 5. 创建 Prompt 模板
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
    
    return retriever, model, prompt_template

# 6. 格式化文档函数
def format_docs(docs):
    """将检索到的文档列表拼接成字符串"""
    return "\n\n".join([
        f"【文档片段 {i+1}】\n{doc.page_content}\n来源: {doc.metadata.get('source', '未知')}"
        for i, doc in enumerate(docs)
    ])

# 7. RAG 查询函数
def query_rag(question: str, retriever, model, prompt_template):
    """RAG 查询函数：检索 ➝ 格式化 ➝ 调用模型 ➝ 返回答案"""
    
    # 步骤1：检索相关文档
    docs = retriever.invoke(question)
    print(f"\n📚 检索到 {len(docs)} 个相关文档片段")
    
    # 步骤2：格式化上下文
    context = format_docs(docs)
    
    # 步骤3：格式化消息
    messages = prompt_template.format_messages(
        question=question,
        context=context
    )
    
    # 步骤4：流式调用模型
    print("\n💡 回答: ", end="", flush=True)
    full_message = None
    for chunk in model.stream(messages):
        print(chunk.content, end="", flush=True)
        # 累加 chunk 形成完整消息
        full_message = full_message + chunk if full_message else chunk
    
    # 步骤5：返回答案
    print()  # 最后换行
    return full_message.content if full_message else ""

# ========== 主程序 ==========
if __name__ == "__main__":
    # 首次运行：构建知识库（只需运行一次）
    # build_knowledge_base("docs/example.pdf")
    
    # 后续使用：初始化 RAG 系统
    retriever, model, prompt_template = init_rag_system()
    
    # 测试查询
    print("\n" + "=" * 60)
    print("RAG 知识库问答系统")
    print("=" * 60)
    
    questions = [
        "redis设计理念是什么？",
        "redis相关技术",
    ]
    
    for question in questions:
        print(f"\n❓ 问题: {question}")
        answer = query_rag(question, retriever, model, prompt_template)
        print(f"💡 回答: {answer}")
        print("-" * 60)