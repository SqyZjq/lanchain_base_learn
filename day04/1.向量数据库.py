from langchain_chroma import Chroma  
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings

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

# 3. 使用 HuggingFace 提供的开源嵌入模型
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-zh-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# 4. 构建向量数据库
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,  
    persist_directory="./chroma_store"  # 持久化目录
)

# 5. 相似度检索
query = "判断Redis节点是否正常？"
results = vectorstore.similarity_search(query, k=3)
for i, doc in enumerate(results, 1):
    print(f"\n结果 {i}:")
    print(doc.page_content + "...")
    print(f"元数据: {doc.metadata}")
    print("------------------------------------------------")

# 6. 转换为检索器（Retriever）
retriever = vectorstore.as_retriever(
    search_type="similarity",  # 相似度搜索
    search_kwargs={"k": 3}      # 返回 Top-3 结果
)

# 使用检索器
retrieved_docs = retriever.invoke(query)
print(f"\n检索到 {len(retrieved_docs)} 个相关文档")