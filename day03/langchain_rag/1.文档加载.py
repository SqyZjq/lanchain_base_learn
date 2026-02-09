from langchain_community.document_loaders import (
    PyMuPDFLoader,      # PDF
    Docx2txtLoader,     # Word
    TextLoader,         # 纯文本
    UnstructuredMarkdownLoader,  # Markdown
    DirectoryLoader     # 批量加载
)

# 加载 PDF
# pdf_loader = PyMuPDFLoader("docs/example.pdf")
# pdf_docs = pdf_loader.load()

# print(f"加载了 {len(pdf_docs)} 页 PDF")
# print(f"第一页内容预览: {pdf_docs[0].page_content}...")

# 加载 Word
# docx_loader = Docx2txtLoader("docs/example.docx")
# docx_docs = docx_loader.load()
# print(f"加载了 {len(docx_docs)} 个 Word 文档")
# print(f"文档内容预览: {docx_docs[0].page_content[:100]}...")

# 加载文本文件
# txt_loader = TextLoader("docs/example.txt", encoding="utf-8")
# txt_docs = txt_loader.load()
# print(f"加载了 {len(txt_docs)} 个文本文档")
# print(f"文档内容预览: {txt_docs[0].page_content[:100]}...")

# # 加载 Markdown 文件
# # UnstructuredMarkdownLoader 是专门用于 Markdown 文件的加载器
# # 注意：需要安装依赖：pip install unstructured markdown
# md_loader = UnstructuredMarkdownLoader("docs/example.md")
# md_docs = md_loader.load()
# print(f"加载了 {len(md_docs)} 个 Markdown 文档")
# print(f"文档内容预览: {md_docs[0].page_content[:100]}...")

# 批量加载PDF文件
# directory_loader = DirectoryLoader("docs", glob="*.pdf", loader_cls=PyMuPDFLoader)
# docs = directory_loader.load()
# print(f"批量加载了 {len(docs)} 页 PDF")
# print(f"文档1内容预览: {docs[0].page_content[:100]}...")

# 批量加载Word文件
directory_loader = DirectoryLoader("docs", glob="*.docx", loader_cls=Docx2txtLoader)
docs = directory_loader.load()
print(f"批量加载了 {len(docs)} 个 Word 文档")
print(f"文档1内容预览: {docs[0].page_content[:100]}...")