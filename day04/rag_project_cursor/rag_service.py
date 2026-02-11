# rag_service.py
"""
RAG 问答服务模块
实现语义检索、上下文构建、AI生成答案、来源追溯和流式输出
"""
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from langchain_core.documents import Document
from typing import List, Dict, Iterator, Tuple
from dotenv import load_dotenv
import os

load_dotenv()


class RAGService:
    """RAG 问答服务类"""
    
    def __init__(self, retriever, model_name: str = "deepseek-chat", model_provider: str = "deepseek"):
        """
        初始化 RAG 服务
        
        Args:
            retriever: 检索器实例
            model_name: 模型名称
            model_provider: 模型提供商
        """
        self.retriever = retriever
        
        # 初始化 LLM
        self.model = init_chat_model(model_name, model_provider=model_provider)
        
        # 创建 Prompt 模板
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", "你是一个专业的中文技术问答助手，善于结合知识库内容回答用户问题。"),
            ("user", """请根据以下知识库内容回答用户问题。

# 用户问题
{question}

# 相关知识库内容
{context}

请基于上面的知识库内容准确、简洁地用中文回答用户的问题。
- 如果内容涉及操作，请分点说明；
- 如果找不到相关信息，请直接回复："未找到知识库内容"；
- 不要编造知识，不要凭空猜测。
- 在回答末尾，请标注答案来源的文档名称。""")
        ])
    
    def format_docs(self, docs: List[Document]) -> Tuple[str, List[Dict]]:
        """
        格式化检索到的文档
        
        Args:
            docs: 文档列表
            
        Returns:
            (格式化后的上下文字符串, 来源信息列表)
        """
        context_parts = []
        sources = []
        
        for i, doc in enumerate(docs):
            # 提取文档信息
            source = doc.metadata.get('source', '未知')
            page = doc.metadata.get('page', '未知')
            start_index = doc.metadata.get('start_index', 0)
            
            # 格式化文档片段
            context_parts.append(
                f"【文档片段 {i+1}】\n{doc.page_content}"
            )
            
            # 保存来源信息
            sources.append({
                "index": i + 1,
                "source": os.path.basename(source) if source != '未知' else source,
                "full_path": source,
                "page": page,
                "start_index": start_index,
                "content_preview": doc.page_content[:100] + "..." if len(doc.page_content) > 100 else doc.page_content
            })
        
        context = "\n\n".join(context_parts)
        return context, sources
    
    def query(self, question: str) -> Dict:
        """
        查询知识库（非流式）
        
        Args:
            question: 用户问题
            
        Returns:
            包含答案和来源信息的字典
        """
        # 1. 检索相关文档
        docs = self.retriever.invoke(question)
        
        # 2. 格式化上下文和来源
        context, sources = self.format_docs(docs)
        
        # 3. 格式化消息
        messages = self.prompt_template.format_messages(
            question=question,
            context=context
        )
        
        # 4. 调用模型
        response = self.model.invoke(messages)
        
        return {
            "answer": response.content,
            "sources": sources,
            "retrieved_count": len(docs)
        }
    
    def query_stream(self, question: str) -> Iterator[Dict]:
        """
        流式查询知识库
        
        Args:
            question: 用户问题
            
        Yields:
            包含流式内容和状态的字典
        """
        # 1. 检索相关文档
        docs = self.retriever.invoke(question)
        
        # 2. 格式化上下文和来源
        context, sources = self.format_docs(docs)
        
        # 3. 格式化消息
        messages = self.prompt_template.format_messages(
            question=question,
            context=context
        )
        
        # 4. 流式调用模型
        full_message = None
        for chunk in self.model.stream(messages):
            if chunk.content:
                # 累加 chunk 形成完整消息
                full_message = full_message + chunk if full_message else chunk
                
                # 返回流式内容
                yield {
                    "type": "content",
                    "content": chunk.content,
                    "done": False
                }
        
        # 5. 返回最终结果和来源信息
        yield {
            "type": "done",
            "answer": full_message.content if full_message else "",
            "sources": sources,
            "retrieved_count": len(docs),
            "done": True
        }
    
    def query_with_sources(self, question: str, stream: bool = False) -> Dict:
        """
        查询知识库并返回答案和来源（统一接口）
        
        Args:
            question: 用户问题
            stream: 是否使用流式输出
            
        Returns:
            包含答案和来源信息的字典
        """
        if stream:
            # 流式查询
            result = {
                "answer": "",
                "sources": [],
                "retrieved_count": 0
            }
            
            for chunk_data in self.query_stream(question):
                if chunk_data["type"] == "content":
                    result["answer"] += chunk_data["content"]
                elif chunk_data["type"] == "done":
                    result["sources"] = chunk_data["sources"]
                    result["retrieved_count"] = chunk_data["retrieved_count"]
            
            return result
        else:
            # 非流式查询
            return self.query(question)


if __name__ == "__main__":
    # 测试代码
    from knowledge_base import KnowledgeBase
    
    # 初始化知识库
    kb = KnowledgeBase()
    retriever = kb.get_retriever(k=3)
    
    # 初始化 RAG 服务
    rag = RAGService(retriever)
    
    # 测试查询
    question = "redis设计理念是什么？"
    print(f"问题: {question}\n")
    
    # 非流式查询
    result = rag.query(question)
    print(f"回答: {result['answer']}\n")
    print(f"来源: {result['sources']}\n")
    
    # 流式查询
    print("流式输出:")
    for chunk_data in rag.query_stream(question):
        if chunk_data["type"] == "content":
            print(chunk_data["content"], end="", flush=True)
        elif chunk_data["type"] == "done":
            print(f"\n\n来源: {chunk_data['sources']}")
