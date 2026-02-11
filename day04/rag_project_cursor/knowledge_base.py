# knowledge_base.py
"""
知识库管理模块
支持多格式文档加载、切分、向量化存储和增量更新
"""
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyMuPDFLoader,
    UnstructuredMarkdownLoader,
    Docx2txtLoader,
    TextLoader
)
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from typing import List, Optional
import os
from pathlib import Path


class KnowledgeBase:
    """知识库管理类"""
    
    def __init__(self, persist_dir: str = "./chroma_store"):
        """
        初始化知识库
        
        Args:
            persist_dir: 向量数据库持久化目录
        """
        self.persist_dir = persist_dir
        self.embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-small-zh-v1.5",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
        
        # 初始化文本切分器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,        # 块大小
            chunk_overlap=100,     # 重叠大小
            separators=["\n\n", "\n", "。", "！", "？", " ", ""],
            length_function=len,
            add_start_index=True
        )
        
        # 加载或创建向量数据库
        self._init_vectorstore()
    
    def _init_vectorstore(self):
        """初始化向量数据库"""
        if os.path.exists(self.persist_dir) and os.listdir(self.persist_dir):
            # 加载已有向量库
            self.vectorstore = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings
            )
        else:
            # 创建新向量库
            self.vectorstore = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings
            )
    
    def _get_loader(self, file_path: str):
        """
        根据文件扩展名自动选择加载器
        
        Args:
            file_path: 文件路径
            
        Returns:
            文档加载器实例
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return PyMuPDFLoader(file_path)
        elif file_ext in ['.md', '.markdown']:
            return UnstructuredMarkdownLoader(file_path)
        elif file_ext in ['.doc', '.docx']:
            return Docx2txtLoader(file_path)
        elif file_ext in ['.txt']:
            return TextLoader(file_path, encoding='utf-8')
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}。支持格式: PDF, Markdown, Word, TXT")
    
    def add_document(self, file_path: str) -> dict:
        """
        添加单个文档到知识库（增量更新）
        
        Args:
            file_path: 文档路径
            
        Returns:
            处理结果字典，包含状态、文档数量等信息
        """
        try:
            # 1. 加载文档
            loader = self._get_loader(file_path)
            docs = loader.load()
            
            # 2. 文本切分
            chunks = self.text_splitter.split_documents(docs)
            
            # 3. 添加到向量数据库（增量更新）
            # 注意：在 LangChain V1.0+ 中，使用 persist_directory 时数据会自动持久化
            self.vectorstore.add_documents(chunks)
            
            return {
                "status": "success",
                "file_path": file_path,
                "pages": len(docs),
                "chunks": len(chunks),
                "message": f"✅ 成功添加文档: {Path(file_path).name}"
            }
        except Exception as e:
            return {
                "status": "error",
                "file_path": file_path,
                "message": f"❌ 添加文档失败: {str(e)}"
            }
    
    def add_documents(self, file_paths: List[str]) -> List[dict]:
        """
        批量添加文档到知识库
        
        Args:
            file_paths: 文档路径列表
            
        Returns:
            处理结果列表
        """
        results = []
        for file_path in file_paths:
            result = self.add_document(file_path)
            results.append(result)
        return results
    
    def get_retriever(self, search_type: str = "similarity", k: int = 3):
        """
        获取检索器
        
        Args:
            search_type: 检索类型，默认 "similarity"
            k: 返回的文档数量，默认 3
            
        Returns:
            检索器实例
        """
        return self.vectorstore.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k}
        )
    
    def get_vectorstore(self):
        """获取向量数据库实例"""
        return self.vectorstore
    
    def get_stats(self) -> dict:
        """
        获取知识库统计信息
        
        Returns:
            统计信息字典
        """
        try:
            # 获取所有文档的元数据
            collection = self.vectorstore._collection
            if collection:
                count = collection.count()
                return {
                    "total_chunks": count,
                    "persist_dir": self.persist_dir,
                    "status": "ready"
                }
            else:
                return {
                    "total_chunks": 0,
                    "persist_dir": self.persist_dir,
                    "status": "empty"
                }
        except Exception as e:
            return {
                "total_chunks": 0,
                "persist_dir": self.persist_dir,
                "status": "error",
                "error": str(e)
            }


if __name__ == "__main__":
    # 测试代码
    kb = KnowledgeBase()
    
    # 测试添加文档
    test_file = "../docs/example.pdf"
    if os.path.exists(test_file):
        result = kb.add_document(test_file)
        print(result)
    
    # 获取统计信息
    stats = kb.get_stats()
    print(f"\n知识库统计: {stats}")
