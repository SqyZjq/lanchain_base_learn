# app.py
"""
企业级知识库问答系统 - Streamlit Web 界面
"""
import streamlit as st
import os
from pathlib import Path
from typing import List, Dict
import tempfile
from knowledge_base import KnowledgeBase
from rag_service import RAGService
from dotenv import load_dotenv

load_dotenv()

# 页面配置
st.set_page_config(
    page_title="企业级知识库问答系统",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化 session state
if "knowledge_base" not in st.session_state:
    st.session_state.knowledge_base = None
if "rag_service" not in st.session_state:
    st.session_state.rag_service = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []


def init_system():
    """初始化知识库和 RAG 服务"""
    if st.session_state.knowledge_base is None:
        with st.spinner("正在初始化知识库..."):
            try:
                kb = KnowledgeBase(persist_dir="./chroma_store")
                retriever = kb.get_retriever(k=3)
                rag = RAGService(retriever)
                
                st.session_state.knowledge_base = kb
                st.session_state.rag_service = rag
                st.success("✅ 系统初始化成功！")
            except Exception as e:
                st.error(f"❌ 初始化失败: {str(e)}")


def save_uploaded_files(uploaded_files: List) -> List[str]:
    """
    保存上传的文件到临时目录
    
    Args:
        uploaded_files: Streamlit 上传的文件列表
        
    Returns:
        保存后的文件路径列表
    """
    saved_paths = []
    temp_dir = tempfile.mkdtemp()
    
    for uploaded_file in uploaded_files:
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        saved_paths.append(file_path)
    
    return saved_paths


def main():
    """主函数"""
    # 标题
    st.title("📚 企业级知识库问答系统")
    st.markdown("---")
    
    # 侧边栏
    with st.sidebar:
        st.header("⚙️ 系统设置")
        
        # 初始化按钮
        if st.button("🔄 初始化系统", use_container_width=True):
            init_system()
        
        st.markdown("---")
        
        # 知识库管理
        st.subheader("📁 知识库管理")
        
        # 文档上传
        uploaded_files = st.file_uploader(
            "上传文档",
            type=["pdf", "md", "docx", "txt"],
            accept_multiple_files=True,
            help="支持 PDF、Markdown、Word、TXT 格式"
        )
        
        if st.button("📤 添加到知识库", use_container_width=True, disabled=st.session_state.knowledge_base is None):
            if uploaded_files:
                if st.session_state.knowledge_base:
                    with st.spinner("正在处理文档..."):
                        # 保存上传的文件
                        saved_paths = save_uploaded_files(uploaded_files)
                        
                        # 添加到知识库
                        results = st.session_state.knowledge_base.add_documents(saved_paths)
                        
                        # 显示结果
                        for result in results:
                            if result["status"] == "success":
                                st.success(result["message"])
                                st.session_state.uploaded_files.append({
                                    "name": Path(result["file_path"]).name,
                                    "status": "success"
                                })
                            else:
                                st.error(result["message"])
                else:
                    st.warning("请先初始化系统！")
            else:
                st.warning("请先选择要上传的文件！")
        
        st.markdown("---")
        
        # 知识库统计
        st.subheader("📊 知识库统计")
        if st.session_state.knowledge_base:
            stats = st.session_state.knowledge_base.get_stats()
            st.metric("文档块数量", stats.get("total_chunks", 0))
            st.info(f"状态: {stats.get('status', 'unknown')}")
        else:
            st.info("系统未初始化")
        
        st.markdown("---")
        
        # 清空对话历史
        if st.button("🗑️ 清空对话历史", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    
    # 主内容区
    # 初始化系统（如果未初始化）
    if st.session_state.knowledge_base is None:
        st.info("👈 请在左侧栏点击「初始化系统」按钮开始使用")
        init_system()
        return
    
    # 对话界面
    st.subheader("💬 智能问答")
    
    # 显示对话历史
    for i, chat in enumerate(st.session_state.chat_history):
        with st.chat_message("user"):
            st.write(chat["question"])
        
        with st.chat_message("assistant"):
            st.write(chat["answer"])
            
            # 显示来源信息
            if chat.get("sources"):
                with st.expander("📎 答案来源", expanded=False):
                    for source in chat["sources"]:
                        st.markdown(f"""
                        **文档片段 {source['index']}**
                        - 📄 文档: `{source['source']}`
                        - 📑 页码: {source['page']}
                        - 📝 预览: {source['content_preview']}
                        """)
        
        st.markdown("---")
    
    # 用户输入
    user_question = st.chat_input("请输入您的问题...")
    
    if user_question:
        # 显示用户问题
        with st.chat_message("user"):
            st.write(user_question)
        
        # 生成回答（流式输出）
        with st.chat_message("assistant"):
            answer_placeholder = st.empty()
            sources_placeholder = st.empty()
            
            answer_text = ""
            sources = []
            
            # 流式输出
            for chunk_data in st.session_state.rag_service.query_stream(user_question):
                if chunk_data["type"] == "content":
                    answer_text += chunk_data["content"]
                    answer_placeholder.write(answer_text)
                elif chunk_data["type"] == "done":
                    sources = chunk_data["sources"]
                    
                    # 显示来源信息
                    if sources:
                        with sources_placeholder.expander("📎 答案来源", expanded=False):
                            for source in sources:
                                st.markdown(f"""
                                **文档片段 {source['index']}**
                                - 📄 文档: `{source['source']}`
                                - 📑 页码: {source['page']}
                                - 📝 预览: {source['content_preview']}
                                """)
            
            # 添加到对话历史
            st.session_state.chat_history.append({
                "question": user_question,
                "answer": answer_text,
                "sources": sources
            })


if __name__ == "__main__":
    main()
