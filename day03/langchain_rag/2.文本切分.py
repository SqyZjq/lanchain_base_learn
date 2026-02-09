from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader

# 1. 加载文本文档
loader = TextLoader("docs/example.txt",encoding="utf-8")
docs = loader.load()

# 2. 使用 RecursiveCharacterTextSplitter 进行分块
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,        # 每个块的最大字符数（推荐 500-1000）
    chunk_overlap=100,      # 相邻块之间的重叠字符数（推荐 10-20%）
    separators=["\n\n", "\n", "。", "！", "？", " ", ""],  # 分隔符优先级
    length_function=len,    # 使用字符数,避免中文分词问题
    add_start_index=True    # 保留每个块在原文中的起始索引
)

# 3. 切分文档
chunks = text_splitter.split_documents(docs)
print(f"文档被分割成 {len(chunks)} 个块")

# 4. 查看切分结果
for i, chunk in enumerate(chunks[:3]):  # 只显示前3个块
    print(f"\n块 {i+1}:")
    print(f"内容长度: {len(chunk.page_content)} 字符")
    print(f"内容预览: {chunk.page_content}")
    print(f"元数据: {chunk.metadata}")
    print("------------------------------------------")